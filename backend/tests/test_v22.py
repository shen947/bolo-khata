"""v2.2: off-script sentences a stranger might say at the counter.

Found by throwing unscripted phrases at the parser before the finale:
- "Ramesh ka 50 kam kar do" was saved as 50 MORE credit (wrong direction, high confidence)
- "Ramesh ke 50 kaat do" cancelled the last entry instead of reducing Ramesh
- "kaun kaun ka paisa baaki hai" was not understood
- "Mohan ne poora hisaab clear kar diya" had no amount (now: his balance, tap to save)
- "Kal Ramesh ne 100 diye the" was dated today (now: yesterday)
"""
import os
import tempfile
from datetime import datetime, timedelta

import pytest

from app.parser import parse

os.environ["SEED_DEMO"] = "true"


@pytest.fixture()
def client():
    from fastapi.testclient import TestClient
    from app import db
    d = tempfile.mkdtemp()
    db.reset_for_tests(os.path.join(d, "t.db"))
    from app.main import app
    with TestClient(app) as c:
        yield c


# ---------------------------------------------------------------- parser
@pytest.mark.parametrize("text", [
    "Ramesh ka 50 kam kar do", "Ramesh ke 50 kaat do", "Ramesh ka 50 ghatao",
    "reduce Ramesh by 50", "Ramesh minus 50",
])
def test_reduce_is_a_payment(text):
    p = parse(text)
    assert p.intent == "entry" and p.name == "Ramesh" and p.amount == 50
    assert p.type == "payment" and not p.type_defaulted
    assert "type_reduce" in p.signals


def test_increase_is_credit():
    p = parse("Sunita ka 100 badha do")
    assert (p.name, p.amount, p.type, p.type_defaulted) == ("Sunita", 100, "credit", False)


def test_cut_word_still_undoes_without_an_amount():
    assert parse("pichli entry kaat do").intent == "undo"
    assert parse("cancel").intent == "undo"


@pytest.mark.parametrize("text", ["kaun kaun ka paisa baaki hai", "kis kis ka udhaar baaki hai",
                                  "who all owes money", "सबका बाकी कौन कौन"])
def test_who_owes(text):
    assert parse(text).intent == "dues"


def test_existing_questions_unchanged():
    assert parse("aaj kis kis ka udhaar hai").intent == "today"
    assert parse("sabse zyada kiska baaki hai").intent == "top"
    assert parse("Ramesh ka kitna baaki hai").intent == "balance"


@pytest.mark.parametrize("text,settle", [
    ("Mohan ne poora hisaab clear kar diya", "full"),
    ("Mohan ne sab chuka diya", "full"),
    ("Mohan paid in full", "full"),
    ("Mohan ne aadha chuka diya", "half"),
    ("Mohan paid half", "half"),
])
def test_settle_words(text, settle):
    p = parse(text)
    assert p.name == "Mohan" and p.amount is None and p.type == "payment" and p.settle == settle


def test_settle_never_on_credit():
    assert parse("Mohan ne poora saman liya").settle is None


@pytest.mark.parametrize("text,days", [
    ("Kal Ramesh ne 100 diye the", 1),
    ("Ramesh paid 300 yesterday", 1),
    ("parso Sunita ne 300 ka saman liya tha", 2),
])
def test_past_dates(text, days):
    assert parse(text).days_ago == days


def test_future_kal_is_still_a_promise():
    p = parse("Ramesh ne 250 liya kal dega")
    assert p.days_ago is None and p.promise_days == 1


# ---------------------------------------------------------------- API
def _ramesh(client):
    return next(c for c in client.get("/api/customers").json() if c["name"].startswith("Ramesh"))


def test_reduce_end_to_end(client):
    c = _ramesh(client)
    r = client.post("/api/interpret", json={"text": f"{c['name']} ka 50 kam kar do", "lang": "hi"}).json()
    assert r["kind"] == "confirm" and r["entry"]["type"] == "payment" and r["entry"]["amount"] == 50
    saved = client.post("/api/entries", json={"customer_id": c["id"], "amount": 50, "type": "payment"}).json()
    assert saved["customer"]["balance"] == c["balance"] - 50


def test_dues_lists_everyone_who_owes(client):
    r = client.post("/api/interpret", json={"text": "kaun kaun ka paisa baaki hai", "lang": "en"}).json()
    owing = [c for c in client.get("/api/customers").json() if c["balance"] > 0]
    assert r["kind"] == "brief" and len(r["list"]) == min(len(owing), 12)
    assert r["list"] == sorted(r["list"], key=lambda x: -x["balance"])
    assert f"{len(owing)} people owe" in r["say"]


def test_settle_full_uses_balance_and_needs_a_tap(client):
    c = _ramesh(client)
    assert c["balance"] > 0
    r = client.post("/api/interpret", json={"text": f"{c['name']} ne poora hisaab clear kar diya", "lang": "en"}).json()
    e = r["entry"]
    assert r["kind"] == "confirm" and e["amount"] == c["balance"] and e["type"] == "payment"
    assert e["needs_tap"] is True and e["inferred"] == "settle_full"
    assert "full balance" in r["say"]
    saved = client.post("/api/entries", json={"customer_id": c["id"], "amount": e["amount"], "type": "payment"}).json()
    assert saved["customer"]["balance"] == 0


def test_settle_half(client):
    c = _ramesh(client)
    r = client.post("/api/interpret", json={"text": f"{c['name']} ne aadha chuka diya", "lang": "hi"}).json()
    assert r["entry"]["amount"] == round(c["balance"] / 2)


def test_settle_unknown_customer_asks_amount(client):
    r = client.post("/api/interpret", json={"text": "Zorawar ne poora hisaab clear kar diya", "lang": "hi"}).json()
    assert r["kind"] == "clarify" and r["awaiting"] == "amount"


def test_settle_with_nothing_due(client):
    client.post("/api/entries", json={"name": "Kavya", "amount": 10, "type": "payment"})
    r = client.post("/api/interpret", json={"text": "Kavya ne poora hisaab clear kar diya", "lang": "en"}).json()
    assert r["kind"] == "answer" and "owes nothing" in r["say"]


def test_yesterday_entry_is_backdated(client):
    c = _ramesh(client)
    r = client.post("/api/interpret", json={"text": f"Kal {c['name']} ne 100 diye the", "lang": "en"}).json()
    assert r["entry"]["days_ago"] == 1 and "Dated yesterday" in r["say"]
    saved = client.post("/api/entries", json={"customer_id": c["id"], "amount": 100, "type": "payment",
                                              "days_ago": 1}).json()
    when = datetime.fromisoformat(saved["entry"]["created_at"]).date()
    assert when == (datetime.now() - timedelta(days=1)).date()


def test_days_ago_is_bounded(client):
    r = client.post("/api/entries", json={"name": "X", "amount": 10, "type": "credit", "days_ago": 30})
    assert r.status_code == 422


def test_trace_explains_the_decision(client):
    r = client.post("/api/interpret", json={"text": "Mohan ne dhai sau ka saman liya", "lang": "hi"}).json()
    steps = {s["k"]: s for s in r["trace"]}
    assert steps["heard"]["v"] == "Mohan ne dhai sau ka saman liya"
    assert steps["engine"]["v"] == "rules"
    assert steps["amount"]["v"] == 250 and steps["amount"]["words"] is True
    assert steps["type"]["why"] == "type_credit_word"
    assert steps["match"]["v"] == "known" and steps["save"]["v"] == "auto"


def test_trace_on_alternatives_and_questions(client):
    r = client.post("/api/interpret", json={"text": "rame shne 250 liya", "lang": "hi",
                                            "alternatives": ["Ramesh ne 250 liya"]}).json()
    assert any(s["k"] == "alts" and s["v"] == 2 for s in r["trace"])
    q = client.post("/api/interpret", json={"text": "kaun kaun ka paisa baaki hai", "lang": "hi"}).json()
    assert any(s["k"] == "intent" and s["v"] == "dues" for s in q["trace"])


# ---------------------------------------------------------------- found in review (before merge)
@pytest.mark.parametrize("text,typ", [
    ("Ramesh ne kaam ke liye 200 liye", "credit"),     # "kaam" (work) is not "kam" (less)
    ("Sunita ne kam se kam 300 diye", "payment"),
    ("Ramesh ka 50 kam karo", "payment"),
])
def test_kam_needs_a_verb(text, typ):
    assert parse(text).type == typ


def test_entry_word_kaat_still_undoes():
    assert parse("Ramesh ki 250 wali entry kaat do").intent == "undo"


def test_half_of_an_odd_or_tiny_balance(client):
    from app import db
    c = db.create_customer("Odd Bal")
    db.add_entry(c["id"], 831, "credit")
    r = client.post("/api/interpret", json={"text": "Odd Bal ne aadha chuka diya", "lang": "en"}).json()
    assert r["entry"]["amount"] == 416                  # half-up, whole rupees, matches what is shown
    t = db.create_customer("Tiny Bal")
    db.add_entry(t["id"], 1, "credit")
    r = client.post("/api/interpret", json={"text": "Tiny Bal ne aadha chuka diya", "lang": "en"}).json()
    assert r["entry"]["amount"] == 0.5                  # never 0, which could not be saved
    saved = client.post("/api/entries", json={"customer_id": t["id"], "amount": 0.5, "type": "payment"})
    assert saved.status_code == 200


def test_open_screens_and_customer_by_voice(client):
    r = client.post("/api/interpret", json={"text": "vasooli dikhao", "lang": "hi"}).json()
    assert r["kind"] == "open" and r["route"] == "#/collect" and r["say"]
    c = _ramesh(client)
    r = client.post("/api/interpret", json={"text": f"{c['name']} ka khata kholo", "lang": "en"}).json()
    assert r["kind"] == "open" and r["route"] == f"#/c/{c['id']}" and "owes" in r["say"]
    r = client.post("/api/interpret", json={"text": "report kholo", "lang": "en"}).json()
    assert r["kind"] == "open" and r["route"] == "#/reports"
