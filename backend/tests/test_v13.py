"""v1.3: several entries in one breath, best-of-N speech alternatives, voice reminders,
the daily collection brief, money-age buckets, nickname learning, rename/merge, backup."""
import os
import sqlite3
import tempfile
from datetime import datetime, timedelta

import pytest

from app.parser import parse, split_multi


@pytest.fixture()
def client(monkeypatch):
    from fastapi.testclient import TestClient
    from app import db, security
    monkeypatch.setenv("SEED_DEMO", "false")
    db.reset_for_tests(os.path.join(tempfile.mkdtemp(), "v13.db"))
    security.LOCKOUT.__init__()
    security.API_LIMIT.hits.clear()
    security.STT_LIMIT.hits.clear()
    from app.main import app
    with TestClient(app) as c:
        yield c


def add(client, name, amount, type_="credit", **kw):
    known = {c["name"]: c["id"] for c in client.get("/api/customers").json()}
    who = {"customer_id": known[name]} if name in known else {"name": name}
    r = client.post("/api/entries", json={**who, "amount": amount, "type": type_, **kw})
    assert r.status_code == 200, r.text
    return r.json()


# ---------------------------------------------------------------- multi-entry
@pytest.mark.parametrize("text,n", [
    ("Ramesh ne 200 ka saman liya aur Sunita ne 500 jama kiye", 2),
    ("रमेश ने 200 का सामान लिया और सुनीता ने 500 जमा किए", 2),
    ("Ramesh took 200 on credit and Sunita paid 500", 2),
    ("Ramesh ne 100 liya, Mohan ne 50 liya, Sunita ne 300 diye", 3),
    ("रमेशने 200 चे सामान घेतले आणि सुनीताने 500 जमा केले", 2),
])
def test_split_multi(text, n):
    parts = split_multi(text)
    assert len(parts) == n
    for part in parts:
        p = parse(part)
        assert p.intent == "entry" and p.amount and p.name


@pytest.mark.parametrize("text", [
    "Ramesh ne 250 ka saman liya aur kal dega",      # the second half is a promise, not an entry
    "Ramesh aur Suresh ne 500 diye",                  # two names, one amount
    "Ramesh ne 2,500 ka saman liya",                  # a comma inside a number
    "Pappu ko 3 packet doodh aur bread diya 90 rupaye",
])
def test_not_multi(text):
    assert split_multi(text) == []


def test_multi_end_to_end(client):
    add(client, "Ramesh Patil", 100)
    r = client.post("/api/interpret", json={"text": "Ramesh ne 200 ka saman liya aur Sunita ne 500 jama kiye", "lang": "hi"}).json()
    assert r["kind"] == "multi"
    a, b = r["entries"]
    assert a["name"] == "Ramesh Patil" and a["amount"] == 200 and a["type"] == "credit" and not a["is_new"]
    assert b["name"] == "Sunita" and b["amount"] == 500 and b["type"] == "payment" and b["is_new"]
    saved = client.post("/api/entries/batch", json={"entries": r["entries"], "lang": "hi"}).json()
    assert len(saved["entries"]) == 2 and saved["say"]
    bal = {c["name"]: c["balance"] for c in client.get("/api/customers").json()}
    assert bal == {"Ramesh Patil": 300, "Sunita": -500}


def test_multi_with_ambiguous_name_falls_back_to_one_by_one(client):
    add(client, "Ramesh Patil", 100)
    add(client, "Ramesh Shinde", 100)
    r = client.post("/api/interpret", json={"text": "Ramesh ne 200 liya aur Sunita ne 500 diye", "lang": "en"}).json()
    assert r["kind"] == "sequence" and len(r["texts"]) == 2


def test_batch_limits(client):
    e = {"name": "A", "amount": 10, "type": "credit"}
    assert client.post("/api/entries/batch", json={"entries": [e] * 9}).status_code == 422
    assert client.post("/api/entries/batch", json={"entries": []}).status_code == 422


# ---------------------------------------------------------------- best of N alternatives
def test_alternatives_pick_the_complete_reading(client):
    add(client, "Ramesh Patil", 100)
    r = client.post("/api/interpret", json={
        "text": "rame shne do sau ka saman", "lang": "hi",
        "alternatives": ["rame shne do sau ka saman", "Ramesh ne do sau ka saman liya"]}).json()
    assert r["kind"] == "confirm" and r["entry"]["name"] == "Ramesh Patil" and r["entry"]["amount"] == 200
    assert r["heard"] == "Ramesh ne do sau ka saman liya"


def test_alternatives_keep_first_on_tie(client):
    r = client.post("/api/interpret", json={
        "text": "Mohan ne 300 liya", "lang": "hi", "alternatives": ["Mohan ne 300 liya", "Mohan ne 800 liya"]}).json()
    assert r["entry"]["amount"] == 300


def test_alternatives_are_bounded(client):
    r = client.post("/api/interpret", json={"text": "x", "alternatives": ["a"] * 6})
    assert r.status_code == 422


# ---------------------------------------------------------------- reminders by voice
@pytest.mark.parametrize("text", [
    "Ramesh ko yaad dilao", "Ramesh ko reminder bhejo", "remind Ramesh", "send a reminder to Ramesh",
    "रमेश को याद दिलाओ", "रमेशला आठवण करा", "Ramesh ko WhatsApp bhejo",
])
def test_remind_intent(text):
    p = parse(text)
    assert p.intent == "remind" and p.name and p.name.lower().startswith(("ramesh", "रमेश"))


def test_remind_end_to_end(client):
    c = add(client, "Ramesh Patil", 450)["customer"]
    client.patch(f"/api/customers/{c['id']}", json={"phone": "98200 12345"})
    r = client.post("/api/interpret", json={"text": "Ramesh ko yaad dilao", "lang": "hi"}).json()
    assert r["kind"] == "remind" and r["customer_id"] == c["id"]
    assert r["whatsapp_url"].startswith("https://wa.me/919820012345?text=") and "450" in r["say"]


def test_remind_nothing_due(client):
    add(client, "Sunita", 100)
    add(client, "Sunita", 100, "payment")
    r = client.post("/api/interpret", json={"text": "Sunita ko yaad dilao", "lang": "en"}).json()
    assert r["kind"] == "answer" and "nothing" in r["say"].lower()


# ---------------------------------------------------------------- daily collection brief
@pytest.mark.parametrize("text", [
    "aaj kisse paise lene hain", "kisko yaad dilana hai", "who should I remind today",
    "आज किससे पैसे लेने हैं", "आज कोणाकडून पैसे घ्यायचे आहेत", "aaj ka collection batao",
])
def test_brief_intent(text):
    assert parse(text).intent == "brief"


def test_today_is_still_today():
    assert parse("aaj kis kis ka udhaar hai").intent == "today"


def test_brief_end_to_end(client):
    from app import db
    old = add(client, "Mohan Lal", 900)["entry"]
    db.get().execute("UPDATE entries SET created_at=? WHERE id=?",
                     ((datetime.now() - timedelta(days=45)).isoformat(sep=" "), old["id"]))
    db.get().commit()
    c = add(client, "Ramesh", 300)["customer"]
    db.set_promise(c["id"], (datetime.now().date() - timedelta(days=1)).isoformat())
    r = client.post("/api/interpret", json={"text": "aaj kisse paise lene hain", "lang": "en"}).json()
    assert r["kind"] == "brief"
    names = [x["name"] for x in r["list"]]
    assert names[:2] == ["Ramesh", "Mohan Lal"]                 # broken promise first, then oldest money
    assert "Ramesh" in r["say"] and "Mohan" in r["say"]


def test_brief_when_nothing_due(client):
    r = client.post("/api/interpret", json={"text": "kisko yaad dilana hai", "lang": "hi"}).json()
    assert r["kind"] == "answer"


# ---------------------------------------------------------------- money age
def test_aging_uses_oldest_credit_first(client):
    from app import db
    e1 = add(client, "Anil", 500)["entry"]
    add(client, "Anil", 300)
    add(client, "Anil", 600, "payment")      # pays off the oldest 500 first, then 100 of the 300
    db.get().execute("UPDATE entries SET created_at=? WHERE id=?",
                     ((datetime.now() - timedelta(days=70)).isoformat(sep=" "), e1["id"]))
    db.get().commit()
    s = client.get("/api/summary").json()
    assert s["outstanding"] == 200
    assert s["aging"]["d0_7"] == 200 and s["aging"]["d61"] == 0


def test_aging_old_money(client):
    from app import db
    e1 = add(client, "Anil", 500)["entry"]
    db.get().execute("UPDATE entries SET created_at=? WHERE id=?",
                     ((datetime.now() - timedelta(days=40)).isoformat(sep=" "), e1["id"]))
    db.get().commit()
    s = client.get("/api/summary").json()
    assert s["aging"]["d31_60"] == 500 and s["aging"]["old_total"] == 500


# ---------------------------------------------------------------- nicknames, rename, merge
def test_alias_is_learned_and_used(client):
    c = add(client, "Ramesh Patil", 100)["customer"]
    assert client.post(f"/api/customers/{c['id']}/alias", json={"alias": "Pintu"}).status_code == 200
    r = client.post("/api/interpret", json={"text": "Pintu ne 50 ka saman liya", "lang": "hi"}).json()
    assert r["kind"] == "confirm" and r["entry"]["customer_id"] == c["id"] and not r["entry"]["is_new"]
    assert client.get(f"/api/customers/{c['id']}").json()["aliases"] == ["Pintu"]


def test_rename(client):
    c = add(client, "Ramsh", 100)["customer"]
    r = client.patch(f"/api/customers/{c['id']}", json={"name": "Ramesh Patil"}).json()
    assert r["name"] == "Ramesh Patil"
    r = client.post("/api/interpret", json={"text": "Ramesh ka kitna baaki hai", "lang": "en"}).json()
    assert r["customer"]["id"] == c["id"]


def test_merge(client):
    a = add(client, "Ramesh Patil", 300)["customer"]
    b = add(client, "Ramesh P", 200)["customer"]
    r = client.post(f"/api/customers/{b['id']}/merge", json={"into": a["id"]}).json()
    assert r["id"] == a["id"] and r["balance"] == 500
    assert client.get(f"/api/customers/{b['id']}").status_code == 404
    assert "Ramesh P" in client.get(f"/api/customers/{a['id']}").json()["aliases"]
    assert client.post(f"/api/customers/{a['id']}/merge", json={"into": a["id"]}).status_code == 400


# ---------------------------------------------------------------- backup
def test_backup_is_a_valid_sqlite_file(client):
    add(client, "Ramesh", 100)
    r = client.get("/api/backup")
    assert r.status_code == 200 and r.content[:16] == b"SQLite format 3\x00"
    assert "attachment" in r.headers["content-disposition"]
    path = os.path.join(tempfile.mkdtemp(), "b.db")
    open(path, "wb").write(r.content)
    con = sqlite3.connect(path)
    assert con.execute("SELECT COUNT(*) FROM entries").fetchone()[0] == 1
    assert con.execute("SELECT COUNT(*) FROM sessions").fetchone()[0] == 0     # no live session tokens leak
