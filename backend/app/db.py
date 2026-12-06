import os
import tempfile
import random
import secrets
import sqlite3
import threading
from datetime import datetime, timedelta
from difflib import SequenceMatcher

from .lang import name_key

DB_PATH = os.getenv("DB_PATH", os.path.join(os.path.dirname(__file__), "..", "data", "khata.db"))
_lock = threading.RLock()
STORE_TRANSCRIPTS = os.getenv("STORE_TRANSCRIPTS", "true").lower() in ("1", "true", "yes")

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  key TEXT NOT NULL,
  phone TEXT,
  promise_date TEXT,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS entries (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  customer_id INTEGER NOT NULL REFERENCES customers(id),
  amount REAL NOT NULL,
  type TEXT NOT NULL CHECK (type IN ('credit','payment')),
  note TEXT,
  transcript TEXT,
  lang TEXT,
  source TEXT,
  status TEXT NOT NULL DEFAULT 'active',
  created_at TEXT NOT NULL,
  cancelled_at TEXT
);
CREATE TABLE IF NOT EXISTS audit (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  entry_id INTEGER,
  customer_id INTEGER,
  action TEXT NOT NULL,
  detail TEXT,
  at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,
  value TEXT
);
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY,
  expires_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS aliases (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  customer_id INTEGER NOT NULL REFERENCES customers(id),
  alias TEXT NOT NULL,
  key TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_aliases_customer ON aliases(customer_id);
CREATE TABLE IF NOT EXISTS reminders (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  customer_id INTEGER NOT NULL REFERENCES customers(id),
  channel TEXT NOT NULL,
  amount REAL,
  at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_reminders_customer ON reminders(customer_id);
CREATE INDEX IF NOT EXISTS idx_entries_customer ON entries(customer_id);
CREATE INDEX IF NOT EXISTS idx_entries_created ON entries(created_at);
"""


def now():
    return datetime.now().replace(microsecond=0).isoformat(sep=" ")


def connect():
    os.makedirs(os.path.dirname(os.path.abspath(DB_PATH)), exist_ok=True)
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("PRAGMA journal_mode = WAL")      # crash-safe, readers don't block the writer
    con.execute("PRAGMA busy_timeout = 5000")
    con.execute("PRAGMA secure_delete = ON")      # cancelled data is overwritten on disk
    return con


CON = None


def get():
    global CON
    if CON is None:
        with _lock:
            if CON is None:
                con = connect()
                con.executescript(SCHEMA)
                if "promise_date" not in {r["name"] for r in con.execute("PRAGMA table_info(customers)")}:
                    con.execute("ALTER TABLE customers ADD COLUMN promise_date TEXT")   # upgrade from v1.0/1.1
                if "share_token" not in {r["name"] for r in con.execute("PRAGMA table_info(customers)")}:
                    con.execute("ALTER TABLE customers ADD COLUMN share_token TEXT")    # upgrade from v1.x
                con.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_customers_token ON customers(share_token)")
                if os.getenv("SEED_DEMO", "true").lower() in ("1", "true", "yes"):
                    if con.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
                        seed(con)
                CON = con
    return CON


def reset_for_tests(path):
    global CON, DB_PATH
    DB_PATH = path
    CON = None


# ------------------------------------------------------------------ customers
# Plain SQL literals: nothing is assembled at runtime; user values only go through "?" params.
LIST_CUSTOMERS_SQL = """
SELECT c.id, c.name, c.phone, c.promise_date,
       COALESCE(SUM(CASE WHEN e.status='active' AND e.type='credit' THEN e.amount WHEN e.status='active' AND e.type='payment' THEN -e.amount ELSE 0 END),0) AS balance,
       MAX(CASE WHEN e.status='active' THEN e.created_at END) AS last_at
FROM customers c LEFT JOIN entries e ON e.customer_id=c.id
GROUP BY c.id ORDER BY balance DESC, c.name
"""
GET_CUSTOMER_SQL = """
SELECT c.id, c.name, c.phone, c.promise_date, c.created_at,
       COALESCE(SUM(CASE WHEN e.status='active' AND e.type='credit' THEN e.amount WHEN e.status='active' AND e.type='payment' THEN -e.amount ELSE 0 END),0) AS balance
FROM customers c LEFT JOIN entries e ON e.customer_id=c.id
WHERE c.id=? GROUP BY c.id
"""


def list_customers(q=None):
    con = get()
    rows = con.execute(
        LIST_CUSTOMERS_SQL).fetchall()
    out = [dict(r) for r in rows]
    if q:
        k = name_key(q)
        out = [r for r in out if k in name_key(r["name"]) or q.lower() in r["name"].lower()]
    return out


def get_customer(cid):
    con = get()
    r = con.execute(
        GET_CUSTOMER_SQL, (cid,)).fetchone()
    return dict(r) if r else None


def customer_entries(cid, limit=200):
    """Newest first, each with `running`: the balance right after that entry (cancelled ones change nothing)."""
    con = get()
    rows = [dict(r) for r in con.execute(
        "SELECT * FROM entries WHERE customer_id=? ORDER BY created_at, id", (cid,))]
    bal = 0.0
    for r in rows:
        if r["status"] == "active":
            bal += r["amount"] if r["type"] == "credit" else -r["amount"]
        r["running"] = round(bal, 2)
    return rows[::-1][:limit]


def create_customer(name, phone=None):
    con = get()
    with _lock:
        cur = con.execute("INSERT INTO customers(name, key, phone, created_at) VALUES (?,?,?,?)",
                          (name.strip(), name_key(name), phone, now()))
        con.execute("INSERT INTO audit(customer_id, action, detail, at) VALUES (?,?,?,?)",
                    (cur.lastrowid, "customer_created", name, now()))
        con.commit()
    return get_customer(cur.lastrowid)


def update_customer(cid, name=None, phone=None):
    con = get()
    with _lock:
        if name:
            con.execute("UPDATE customers SET name=?, key=? WHERE id=?", (name, name_key(name), cid))
        if phone is not None:
            con.execute("UPDATE customers SET phone=? WHERE id=?", (phone, cid))
        con.execute("INSERT INTO audit(customer_id, action, detail, at) VALUES (?,?,?,?)",
                    (cid, "customer_updated", f"name={name} phone={phone}", now()))
        con.commit()
    return get_customer(cid)


def aliases(cid):
    return [r["alias"] for r in get().execute("SELECT alias FROM aliases WHERE customer_id=? ORDER BY id", (cid,))]


def add_alias(cid, alias):
    """Teach the ledger a nickname ("Pintu" is Ramesh Patil). Idempotent."""
    con = get()
    key = name_key(alias)
    if not key:
        return aliases(cid)
    with _lock:
        c = con.execute("SELECT key FROM customers WHERE id=?", (cid,)).fetchone()
        dup = con.execute("SELECT 1 FROM aliases WHERE customer_id=? AND key=?", (cid, key)).fetchone()
        if c and c["key"] != key and not dup:
            con.execute("INSERT INTO aliases(customer_id, alias, key, created_at) VALUES (?,?,?,?)",
                        (cid, alias.strip(), key, now()))
            con.execute("INSERT INTO audit(customer_id, action, detail, at) VALUES (?,?,?,?)",
                        (cid, "alias_added", alias, now()))
            con.commit()
    return aliases(cid)


# ------------------------------------------------------------------ statements and reminders
def share_token(cid, reset=False):
    """The secret in a customer's statement link. Created on first use; reset makes the old link dead."""
    con = get()
    with _lock:
        row = con.execute("SELECT share_token FROM customers WHERE id=?", (cid,)).fetchone()
        if row is None:
            return None
        if row["share_token"] and not reset:
            return row["share_token"]
        tok = secrets.token_urlsafe(16)
        con.execute("UPDATE customers SET share_token=? WHERE id=?", (tok, cid))
        con.execute("INSERT INTO audit(customer_id, action, detail, at) VALUES (?,?,?,?)",
                    (cid, "statement_link_reset" if reset else "statement_link_created", None, now()))
        con.commit()
    return tok


def customer_by_token(tok):
    if not tok or len(tok) > 64:
        return None
    r = get().execute("SELECT id FROM customers WHERE share_token=?", (tok,)).fetchone()
    return get_customer(r["id"]) if r else None


def log_reminder(cid, channel, amount):
    con = get()
    with _lock:
        con.execute("INSERT INTO reminders(customer_id, channel, amount, at) VALUES (?,?,?,?)", (cid, channel, amount, now()))
        con.execute("INSERT INTO audit(customer_id, action, detail, at) VALUES (?,?,?,?)",
                    (cid, "reminder_sent", f"{channel} {amount}", now()))
        con.commit()


def reminder_stats():
    return {r["customer_id"]: (r["last"], r["n"]) for r in get().execute(
        "SELECT customer_id, MAX(at) AS last, COUNT(*) AS n FROM reminders GROUP BY customer_id")}


def collect_queue():
    """Everyone who owes money, most urgent first: broken promises, promises due today,
    money owed for 30+ days (oldest first), then the rest (largest first)."""
    today = datetime.now().date().isoformat()
    _, oldest = aging()
    stats = reminder_stats()
    rows = []
    for c in list_customers():
        if c["balance"] <= 0:
            continue
        age, p = oldest.get(c["id"], 0), c.get("promise_date")
        if p and p < today:
            reason, rank = "overdue", (0, p, 0)
        elif p == today:
            reason, rank = "today", (1, "", 0)
        elif age > 30:
            reason, rank = "old", (2, "", -age)
        else:
            reason, rank = "due", (3, "", -c["balance"])
        last, n = stats.get(c["id"], (None, 0))
        rows.append(({"customer_id": c["id"], "name": c["name"], "balance": c["balance"], "phone": c["phone"],
                      "promise_date": p, "days": age, "reason": reason, "last_reminded_at": last, "reminders": n}, rank))
    rows.sort(key=lambda x: x[1])
    return [r for r, _ in rows]


def reports(weeks=8):
    """Weekly credit given vs collected (Monday weeks, oldest first), the last 30 days, top dues."""
    today = datetime.now().date()
    start = today - timedelta(days=today.weekday()) - timedelta(weeks=weeks - 1)
    series = [{"week": (start + timedelta(weeks=i)).isoformat(), "given": 0.0, "collected": 0.0} for i in range(weeks)]
    cut30 = (today - timedelta(days=29)).isoformat()
    last30 = {"given": 0.0, "collected": 0.0}
    for r in get().execute("""SELECT type, amount, substr(created_at,1,10) AS d FROM entries
                              WHERE status='active' AND substr(created_at,1,10) >= ?""", (min(start.isoformat(), cut30),)):
        d = datetime.fromisoformat(r["d"]).date()
        key = "given" if r["type"] == "credit" else "collected"
        i = (d - start).days // 7
        if 0 <= i < weeks:
            series[i][key] += r["amount"]
        if r["d"] >= cut30:
            last30[key] += r["amount"]
    custs = list_customers()
    due = [c for c in custs if c["balance"] > 0]
    rate = round(100 * last30["collected"] / last30["given"]) if last30["given"] else None
    return {"weeks": [{k: (round(v, 2) if isinstance(v, float) else v) for k, v in w.items()} for w in series],
            "last30": {"given": round(last30["given"], 2), "collected": round(last30["collected"], 2), "rate": rate},
            "outstanding": round(sum(c["balance"] for c in due), 2), "customers_due": len(due),
            "customers_total": len(custs), "aging": aging()[0],
            "top": [{"customer_id": c["id"], "name": c["name"], "balance": c["balance"]} for c in due[:5]]}


def merge_customers(src, dst):
    """Move every entry of `src` onto `dst` (a duplicate made by a misheard name), keep
    the old name as a nickname, and remove `src`. Nothing is lost: the audit keeps the move."""
    con = get()
    with _lock:
        a, b = get_customer(src), get_customer(dst)
        n = con.execute("UPDATE entries SET customer_id=? WHERE customer_id=?", (dst, src)).rowcount
        con.execute("UPDATE aliases SET customer_id=? WHERE customer_id=?", (dst, src))
        con.execute("UPDATE reminders SET customer_id=? WHERE customer_id=?", (dst, src))
        con.execute("UPDATE audit SET customer_id=? WHERE customer_id=?", (dst, src))
        if not b["phone"] and a["phone"]:
            con.execute("UPDATE customers SET phone=? WHERE id=?", (a["phone"], dst))
        promises = [x for x in (a["promise_date"], b["promise_date"]) if x]
        con.execute("UPDATE customers SET promise_date=? WHERE id=?", (min(promises) if promises else None, dst))
        con.execute("DELETE FROM customers WHERE id=?", (src,))
        if name_key(a["name"]) != name_key(b["name"]):
            con.execute("INSERT INTO aliases(customer_id, alias, key, created_at) VALUES (?,?,?,?)",
                        (dst, a["name"], name_key(a["name"]), now()))
        con.execute("INSERT INTO audit(customer_id, action, detail, at) VALUES (?,?,?,?)",
                    (dst, "customers_merged", f"{a['name']} (#{src}) -> {b['name']} (#{dst}), {n} entries", now()))
        con.commit()
    return get_customer(dst)


def set_promise(cid, date_iso):
    """date_iso: 'YYYY-MM-DD' or None to clear."""
    con = get()
    with _lock:
        con.execute("UPDATE customers SET promise_date=? WHERE id=?", (date_iso, cid))
        con.execute("INSERT INTO audit(customer_id, action, detail, at) VALUES (?,?,?,?)",
                    (cid, "promise_set" if date_iso else "promise_cleared", date_iso, now()))
        con.commit()
    return get_customer(cid)


def _score(spoken_key, cust_key):
    if not spoken_key or not cust_key:
        return 0.0
    full = SequenceMatcher(None, spoken_key, cust_key).ratio()
    s_parts, c_parts = spoken_key.split(), cust_key.split()
    first = SequenceMatcher(None, s_parts[0], c_parts[0]).ratio()
    if len(s_parts) == 1:
        # "Ramesh" should match both "Ramesh" and "Ramesh Patil" strongly
        return max(full, first * (1.0 if len(c_parts) == 1 else 0.97))
    if len(c_parts) == 1:
        return max(full, first * 0.85)
    return full


def _alias_keys():
    out = {}
    for r in get().execute("SELECT customer_id, key FROM aliases"):
        out.setdefault(r["customer_id"], []).append(r["key"])
    return out


def match_customers(name):
    """Return (status, matches) where status is exact|ambiguous|new.
    A customer matches on their name or on any nickname the shop has taught it."""
    k = name_key(name)
    scored = []
    akeys = _alias_keys()
    for c in list_customers():
        s = max([_score(k, name_key(c["name"]))] + [_score(k, a) for a in akeys.get(c["id"], [])])
        if s >= 0.72:
            scored.append((s, c))
    scored.sort(key=lambda x: -x[0])
    if not scored or scored[0][0] < 0.8:
        return "new", [c for _, c in scored[:3]]
    best = scored[0][0]
    close = [c for s, c in scored if best - s <= 0.06]
    if len(close) == 1:
        return "exact", [scored[0][1]]
    return "ambiguous", close[:4]


# ------------------------------------------------------------------ entries
def add_entry(customer_id, amount, type_, note=None, transcript=None, lang=None, source="voice", created_at=None):
    con = get()
    with _lock:
        cur = con.execute(
            """INSERT INTO entries(customer_id, amount, type, note, transcript, lang, source, created_at)
               VALUES (?,?,?,?,?,?,?,?)""",
            (customer_id, round(float(amount), 2), type_, note, transcript if STORE_TRANSCRIPTS else None,
             lang, source, created_at or now()))
        con.execute("INSERT INTO audit(entry_id, customer_id, action, detail, at) VALUES (?,?,?,?,?)",
                    (cur.lastrowid, customer_id, "entry_created", f"{type_} {amount}", now()))
        con.commit()
    return get_entry(cur.lastrowid)


def get_entry(eid):
    r = get().execute(
        "SELECT e.*, c.name AS customer_name FROM entries e JOIN customers c ON c.id=e.customer_id WHERE e.id=?",
        (eid,)).fetchone()
    return dict(r) if r else None


def cancel_entry(eid, reason="voice undo"):
    con = get()
    with _lock:
        con.execute("UPDATE entries SET status='cancelled', cancelled_at=? WHERE id=? AND status='active'", (now(), eid))
        con.execute("INSERT INTO audit(entry_id, action, detail, at) VALUES (?,?,?,?)", (eid, "entry_cancelled", reason, now()))
        con.commit()
    return get_entry(eid)


def last_active_entry():
    r = get().execute("SELECT id FROM entries WHERE status='active' ORDER BY created_at DESC, id DESC LIMIT 1").fetchone()
    return get_entry(r["id"]) if r else None


def recent_entries(limit=8):
    return [dict(r) for r in get().execute(
        """SELECT e.*, c.name AS customer_name FROM entries e JOIN customers c ON c.id=e.customer_id
           ORDER BY e.created_at DESC, e.id DESC LIMIT ?""", (limit,))]


def summary():
    con = get()
    today = datetime.now().date().isoformat()
    t = con.execute(
        """SELECT COALESCE(SUM(CASE WHEN type='credit' THEN amount END),0) AS given,
                  COALESCE(SUM(CASE WHEN type='payment' THEN amount END),0) AS collected,
                  COUNT(*) AS n
           FROM entries WHERE status='active' AND substr(created_at,1,10)=?""", (today,)).fetchone()
    custs = list_customers()
    outstanding = sum(c["balance"] for c in custs if c["balance"] > 0)
    overdue_cut = (datetime.now() - timedelta(days=30)).isoformat(sep=" ")
    promises = []
    for c in custs:
        if c["balance"] > 0 and c.get("promise_date"):
            state = "overdue" if c["promise_date"] < today else "today" if c["promise_date"] == today else "upcoming"
            promises.append({"customer_id": c["id"], "name": c["name"], "balance": c["balance"],
                             "promise_date": c["promise_date"], "state": state})
    promises.sort(key=lambda x: (x["promise_date"], -x["balance"]))
    return {
        "promises": promises[:8],
        "promises_due": sum(1 for x in promises if x["state"] != "upcoming"),
        "today_given": t["given"], "today_collected": t["collected"], "today_count": t["n"],
        "outstanding": outstanding,
        "customers_due": sum(1 for c in custs if c["balance"] > 0),
        "customers_total": len(custs),
        "stale_due": sum(1 for c in custs if c["balance"] > 0 and (c["last_at"] or "") < overdue_cut),
        "aging": aging()[0],
        "recent": recent_entries(8),
    }


def aging(today=None):
    """How old is the money that is still owed? Payments clear a customer's oldest credit
    first (FIFO), so what is left is the most recent credit. Returns bucket totals and,
    per customer, the age in days of their oldest unpaid rupee."""
    today = today or datetime.now().date()
    left = {}                       # customer_id -> [[date, amount_left], ...] oldest first
    for r in get().execute("""SELECT customer_id, amount, type, substr(created_at,1,10) AS d FROM entries
                              WHERE status='active' ORDER BY created_at, id"""):
        q = left.setdefault(r["customer_id"], [])
        if r["type"] == "credit":
            q.append([r["d"], float(r["amount"])])
            continue
        pay = float(r["amount"])
        while pay > 0 and q:
            take = min(pay, q[0][1])
            q[0][1] -= take
            pay -= take
            if q[0][1] <= 0.005:
                q.pop(0)
    buckets = {"d0_7": 0.0, "d8_30": 0.0, "d31_60": 0.0, "d61": 0.0}
    oldest = {}
    for cid, q in left.items():
        for d, amt in q:
            age = (today - datetime.fromisoformat(d).date()).days
            oldest[cid] = max(oldest.get(cid, 0), age)
            key = "d0_7" if age <= 7 else "d8_30" if age <= 30 else "d31_60" if age <= 60 else "d61"
            buckets[key] += amt
    buckets = {k: round(v, 2) for k, v in buckets.items()}
    buckets["old_total"] = round(buckets["d31_60"] + buckets["d61"], 2)
    return buckets, oldest


def brief(limit=8):
    """Who to collect from today, most urgent first: broken promises, promises due today,
    then money owed for 30+ days (oldest first)."""
    today = datetime.now().date().isoformat()
    _, oldest = aging()
    rows = []
    for c in list_customers():
        if c["balance"] <= 0:
            continue
        age = oldest.get(c["id"], 0)
        p = c.get("promise_date")
        if p and p < today:
            reason, rank = "overdue", (0, p)
        elif p == today:
            reason, rank = "today", (1, "")
        elif age > 30:
            reason, rank = "old", (2, -age)
        else:
            continue
        rows.append(({"customer_id": c["id"], "name": c["name"], "balance": c["balance"], "reason": reason,
                      "promise_date": p, "days": age, "phone": c["phone"]}, rank))
    rows.sort(key=lambda x: (x[1][0], x[1][1], -x[0]["balance"]))
    return [r for r, _ in rows][:limit]


def today_credit_customers():
    today = datetime.now().date().isoformat()
    return [dict(r) for r in get().execute(
        """SELECT c.id, c.name, SUM(e.amount) AS amount FROM entries e JOIN customers c ON c.id=e.customer_id
           WHERE e.status='active' AND e.type='credit' AND substr(e.created_at,1,10)=?
           GROUP BY c.id ORDER BY amount DESC""", (today,))]


# ------------------------------------------------------------------ settings / sessions
def get_setting(key, default=None):
    with _lock:
        r = get().execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return r["value"] if r else default


def set_setting(key, value):
    con = get()
    with _lock:
        if value is None:
            con.execute("DELETE FROM settings WHERE key=?", (key,))
        else:
            con.execute("INSERT INTO settings(key, value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))
        con.execute("INSERT INTO audit(action, detail, at) VALUES (?,?,?)", ("setting_changed", key, now()))
        con.commit()


def add_session(token_hash, expires_at):
    con = get()
    with _lock:
        con.execute("DELETE FROM sessions WHERE expires_at < ?", (now(),))
        con.execute("INSERT INTO sessions(token_hash, expires_at) VALUES (?,?)", (token_hash, expires_at))
        con.commit()


def session_valid(token_hash, at):
    with _lock:
        r = get().execute("SELECT 1 FROM sessions WHERE token_hash=? AND expires_at > ?", (token_hash, at)).fetchone()
    return bool(r)


def delete_session(token_hash):
    con = get()
    with _lock:
        con.execute("DELETE FROM sessions WHERE token_hash=?", (token_hash,))
        con.commit()


def clear_sessions():
    con = get()
    with _lock:
        con.execute("DELETE FROM sessions")
        con.commit()


def export_rows():
    with _lock:
        return [dict(r) for r in get().execute(
            """SELECT e.id, e.created_at, c.name AS customer, c.phone, e.type, e.amount, e.note, e.status,
                      e.cancelled_at, e.lang, e.source
               FROM entries e JOIN customers c ON c.id=e.customer_id ORDER BY e.created_at, e.id""")]


def backup_bytes():
    """A consistent copy of the whole ledger as an SQLite file (safe while the app is running).
    Login sessions are dropped from the copy; the PIN stays hashed."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        dst = sqlite3.connect(path)
        with _lock:
            get().backup(dst)
        dst.execute("DELETE FROM sessions")
        dst.commit()
        dst.execute("PRAGMA journal_mode = DELETE")
        dst.execute("VACUUM")
        dst.close()
        with open(path, "rb") as f:
            data = f.read()
    finally:
        os.remove(path)
    add_audit("backup_downloaded", f"{len(data)} bytes")
    return data


def add_audit(action, detail=None):
    con = get()
    with _lock:
        con.execute("INSERT INTO audit(action, detail, at) VALUES (?,?,?)", (action, detail, now()))
        con.commit()


def audit_log(limit=100):
    return [dict(r) for r in get().execute("SELECT * FROM audit ORDER BY id DESC LIMIT ?", (limit,))]


# ------------------------------------------------------------------ demo seed
SEED_CUSTOMERS = [
    "Ramesh Patil", "Sunita Bhabhi", "Pappu Doodhwala", "Mohan Lal", "Anita Kulkarni",
    "Imran Bhai", "Lakshmi Amma", "Raju Auto", "Kavita Joshi", "Ganesh Shinde",
]
SEED_ITEMS = ["atta 5 kg", "doodh", "tel", "chawal", "sabun", "chini", "dal", "masala", "biscuit", None]


def has_demo():
    return get().execute("SELECT 1 FROM entries WHERE source='seed' LIMIT 1").fetchone() is not None


def clear_demo():
    """Remove the sample ledger so a real shop starts empty. Real entries are never touched."""
    con = get()
    with _lock:
        n = con.execute("DELETE FROM entries WHERE source='seed'").rowcount
        con.execute("DELETE FROM customers WHERE id NOT IN (SELECT DISTINCT customer_id FROM entries)")
        con.execute("INSERT INTO audit(action, detail, at) VALUES (?,?,?)", ("demo_cleared", f"{n} entries", now()))
        con.commit()
    return n


def seed(con):
    """Realistic demo ledger: entries between 9am and 9pm over the last ~7 weeks,
    payments never exceed what the customer owed at that time."""
    rnd = random.Random(7)
    now_ = datetime.now()
    for name in SEED_CUSTOMERS:
        cur = con.execute("INSERT INTO customers(name, key, phone, created_at) VALUES (?,?,?,?)",
                          (name, name_key(name), None, (now_ - timedelta(days=60)).isoformat(sep=" ")))
        cid = cur.lastrowid
        days = sorted(rnd.sample(range(1, 50), rnd.randint(4, 8)), reverse=True)
        bal = 0
        for d in days:
            ts = (now_ - timedelta(days=d)).replace(hour=rnd.randint(9, 20), minute=rnd.randint(0, 59), second=0, microsecond=0)
            if bal > 200 and rnd.random() < 0.4:
                t, amt = "payment", min(bal, rnd.choice([100, 200, 300, 500, bal]))
                note = None
            else:
                t, amt = "credit", rnd.choice([40, 60, 90, 120, 150, 180, 250, 300, 450])
                note = rnd.choice(SEED_ITEMS)
            bal += amt if t == "credit" else -amt
            con.execute(
                """INSERT INTO entries(customer_id, amount, type, note, transcript, lang, source, created_at)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (cid, amt, t, note, None, "hi", "seed", ts.isoformat(sep=" ")))
        # a few "kal dega" promises so the home screen has something to show on a fresh install
        offset = {"Ramesh Patil": -1, "Mohan Lal": 0, "Imran Bhai": 1, "Ganesh Shinde": 3}.get(name)
        if offset is not None and bal > 0:
            con.execute("UPDATE customers SET promise_date=? WHERE id=?",
                        ((now_.date() + timedelta(days=offset)).isoformat(), cid))
    con.commit()
