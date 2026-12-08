"""v2: UPI settings, shareable customer statements with a pay-by-UPI QR, the collection
queue with a reminder log, reports, running balances and reminder tone."""
import os
import tempfile
from datetime import date, datetime, timedelta
from urllib.parse import unquote

import pytest


@pytest.fixture()
def client(monkeypatch):
    from fastapi.testclient import TestClient
    from app import db, security
    monkeypatch.setenv("SEED_DEMO", "false")
    monkeypatch.delenv("PUBLIC_URL", raising=False)
    db.reset_for_tests(os.path.join(tempfile.mkdtemp(), "v2.db"))
    security.LOCKOUT.__init__()
    security.API_LIMIT.hits.clear()
    security.PAGE_LIMIT.hits.clear()
    from app.main import app
    with TestClient(app) as c:
        yield c


def add(client, name, amount, type_="credit", **kw):
    known = {c["name"]: c["id"] for c in client.get("/api/customers").json()}
    who = {"customer_id": known[name]} if name in known else {"name": name}
    r = client.post("/api/entries", json={**who, "amount": amount, "type": type_, **kw})
    assert r.status_code == 200, r.text
    return r.json()


def backdate(entry_id, days):
    from app import db
    db.get().execute("UPDATE entries SET created_at=? WHERE id=?",
                     ((datetime.now() - timedelta(days=days)).isoformat(sep=" "), entry_id))
    db.get().commit()


# ---------------------------------------------------------------- settings
def test_upi_and_tone_settings(client):
    r = client.patch("/api/settings", json={"upi_id": "singhstore@okicici", "reminder_tone": "firm"}).json()
    assert r["upi_id"] == "singhstore@okicici" and r["reminder_tone"] == "firm"
    assert client.patch("/api/settings", json={"upi_id": "not a vpa"}).status_code == 422
    assert client.patch("/api/settings", json={"reminder_tone": "angry"}).status_code == 422
    r = client.patch("/api/settings", json={"upi_id": ""}).json()          # empty clears it
    assert r["upi_id"] == ""


# ---------------------------------------------------------------- statement link
def test_statement_page_and_reminder_link(client):
    client.patch("/api/settings", json={"upi_id": "singhstore@okicici", "shop_name": "Singh Store"})
    c = add(client, "Ramesh Patil", 450, note="atta")["customer"]
    add(client, "Ramesh Patil", 100, "payment")
    d = client.get(f"/api/customers/{c['id']}").json()
    assert d["statement_url"].startswith("http://testserver/s/")
    assert d["statement_url"] in unquote(d["whatsapp_url"])               # the reminder carries the link
    page = client.get(d["statement_url"].replace("http://testserver", ""))
    assert page.status_code == 200 and page.headers["content-type"].startswith("text/html")
    html = page.text
    assert "Ramesh Patil" in html and "350" in html and "Singh Store" in html
    assert "upi://pay?pa=singhstore%40okicici" in html and "<svg" in html   # pay button + QR
    assert "atta" in html
    assert page.headers["x-robots-tag"] == "noindex, nofollow"
    assert "no-store" in page.headers["cache-control"]


def test_statement_without_upi_has_no_pay_button(client):
    c = add(client, "Mohan", 200)["customer"]
    url = client.get(f"/api/customers/{c['id']}").json()["statement_url"].replace("http://testserver", "")
    html = client.get(url).text
    assert "upi://" not in html and "Mohan" in html


def test_statement_token_is_stable_and_resettable(client):
    c = add(client, "Mohan", 200)["customer"]
    a = client.get(f"/api/customers/{c['id']}").json()["statement_url"]
    assert client.get(f"/api/customers/{c['id']}").json()["statement_url"] == a
    b = client.post(f"/api/customers/{c['id']}/share/reset", json={}).json()["statement_url"]
    assert a != b
    assert client.get(a.replace("http://testserver", "")).status_code == 404     # old link dead
    assert client.get(b.replace("http://testserver", "")).status_code == 200


def test_statement_404_and_no_pin_needed(client):
    assert client.get("/s/nope").status_code == 404
    assert client.get("/s/" + "x" * 300).status_code == 404
    c = add(client, "Mohan", 200)["customer"]
    url = client.get(f"/api/customers/{c['id']}").json()["statement_url"].replace("http://testserver", "")
    client.post("/api/auth/pin", json={"new": "1234"})
    client.cookies.clear()
    assert client.get("/api/customers").status_code == 401                # the ledger is locked
    assert client.get(url).status_code == 200                             # one customer's own page is not


def test_statement_escapes_names(client):
    c = add(client, "<script>x</script>", 10)["customer"]
    url = client.get(f"/api/customers/{c['id']}").json()["statement_url"].replace("http://testserver", "")
    html = client.get(url).text
    assert "<script>x" not in html and "&lt;script&gt;" in html


def test_public_url_env(client, monkeypatch):
    monkeypatch.setenv("PUBLIC_URL", "https://khata.example.in/")
    c = add(client, "Mohan", 200)["customer"]
    assert client.get(f"/api/customers/{c['id']}").json()["statement_url"].startswith("https://khata.example.in/s/")


# ---------------------------------------------------------------- reminders
def test_firm_tone_changes_the_message(client):
    c = add(client, "Mohan", 200)["customer"]
    polite = client.get(f"/api/customers/{c['id']}?lang=en").json()["reminder_text"]
    client.patch("/api/settings", json={"reminder_tone": "firm"})
    firm = client.get(f"/api/customers/{c['id']}?lang=en").json()["reminder_text"]
    assert polite != firm and "200" in firm


def test_reminder_log_and_collect_queue(client):
    a = add(client, "Ramesh", 300)["customer"]
    old = add(client, "Mohan", 900)["entry"]
    backdate(old["id"], 45)
    add(client, "Sunita", 100)
    from app import db
    db.set_promise(a["id"], (date.today() - timedelta(days=2)).isoformat())
    q = client.get("/api/collect").json()
    names = [x["name"] for x in q["queue"]]
    assert names == ["Ramesh", "Mohan", "Sunita"]
    assert [x["reason"] for x in q["queue"]] == ["overdue", "old", "due"]
    assert q["total"] == 1300 and q["count"] == 3
    r = client.post(f"/api/customers/{a['id']}/reminded", json={"channel": "whatsapp"})
    assert r.status_code == 200
    q = client.get("/api/collect").json()
    ram = next(x for x in q["queue"] if x["name"] == "Ramesh")
    assert ram["last_reminded_at"] and ram["reminders"] == 1
    assert client.post(f"/api/customers/{a['id']}/reminded", json={"channel": "pigeon"}).status_code == 422


# ---------------------------------------------------------------- reports
def test_reports(client):
    e1 = add(client, "Ramesh", 1000)["entry"]
    backdate(e1["id"], 20)
    add(client, "Ramesh", 400, "payment")
    add(client, "Mohan", 500)
    r = client.get("/api/reports").json()
    assert len(r["weeks"]) == 8
    assert sum(w["given"] for w in r["weeks"]) == 1500 and sum(w["collected"] for w in r["weeks"]) == 400
    assert r["weeks"][-1]["collected"] == 400
    assert r["last30"] == {"given": 1500, "collected": 400, "rate": 27}
    assert r["outstanding"] == 1100 and r["customers_due"] == 2
    assert [x["name"] for x in r["top"]] == ["Ramesh", "Mohan"]
    assert set(r["aging"]) >= {"d0_7", "d8_30", "d31_60", "d61"}


# ---------------------------------------------------------------- running balance
def test_running_balance(client):
    c = add(client, "Ramesh", 500)["customer"]
    add(client, "Ramesh", 200, "payment")
    e3 = add(client, "Ramesh", 50)["entry"]
    client.post(f"/api/entries/{e3['id']}/cancel", json={})
    add(client, "Ramesh", 100)
    entries = client.get(f"/api/customers/{c['id']}").json()["entries"]       # newest first
    assert [e["running"] for e in entries] == [400, 300, 300, 500]


def test_https_links_when_cookie_secure(client, monkeypatch):
    monkeypatch.setenv("COOKIE_SECURE", "true")
    c = add(client, "Mohan", 200)["customer"]
    assert client.get(f"/api/customers/{c['id']}").json()["statement_url"].startswith("https://testserver/s/")


def test_upi_id_env_fallback(monkeypatch):
    from app import main
    old = main.db.get_setting("upi_id")
    main.db.set_setting("upi_id", None)
    try:
        monkeypatch.setenv("UPI_ID", "shop@okaxis")
        assert main.upi_id() == "shop@okaxis"
        monkeypatch.setenv("UPI_ID", "not a vpa")
        assert main.upi_id() is None
        main.db.set_setting("upi_id", "mine@okicici")
        assert main.upi_id() == "mine@okicici"
    finally:
        main.db.set_setting("upi_id", old)


def test_shop_default_language(monkeypatch):
    from fastapi.testclient import TestClient
    from app import main
    c = TestClient(main.app)
    old = main.db.get_setting("default_lang")
    main.db.set_setting("default_lang", None)
    try:
        monkeypatch.setenv("DEFAULT_LANG", "mr")
        assert c.get("/api/config").json()["default_lang"] == "mr"
        monkeypatch.setenv("DEFAULT_LANG", "xx")
        assert c.get("/api/config").json()["default_lang"] == "hi"
        r = c.patch("/api/settings", json={"default_lang": "en"})
        assert r.status_code == 200 and r.json()["default_lang"] == "en"
        assert c.get("/api/config").json()["default_lang"] == "en"
        assert c.patch("/api/settings", json={"default_lang": "fr"}).status_code == 422
    finally:
        main.db.set_setting("default_lang", old)
