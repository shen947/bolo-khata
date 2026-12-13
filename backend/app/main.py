import csv
import io
import logging
import os
import re
import urllib.parse
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta
from typing import List, Literal, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from . import db, llm, security, statement, stt
from .parser import parse, split_multi
from .replies import say, inr, when_label

VERSION = "2.2.2"
ENV_SHOP_NAME = os.getenv("SHOP_NAME", "Singh General Store")


LANGS = ("hi", "mr", "en")


def default_lang():
    """The shop's language: saved in Settings, else DEFAULT_LANG env, else Hindi."""
    v = db.get_setting("default_lang")
    if v in LANGS:
        return v
    env = os.getenv("DEFAULT_LANG", "hi")
    return env if env in LANGS else "hi"


def upi_id():
    """The shop's UPI ID: Settings first, else the UPI_ID env var (survives hosts that wipe the disk)."""
    v = db.get_setting("upi_id")
    if v:
        return v
    env = os.getenv("UPI_ID", "").strip()
    return env if UPI_RE.match(env) else None
FRONTEND = os.getenv("FRONTEND_DIR", os.path.join(os.path.dirname(__file__), "..", "..", "frontend"))
DOCS = os.getenv("ENABLE_API_DOCS", "false").lower() == "true"
log = logging.getLogger("bolo_khata")

Lang = Literal["hi", "mr", "en"]
# ASCII control chars + zero-width + bidi override/isolate chars (Trojan-Source style tricks).
# Written as escapes so the source file itself never contains them.
CONTROL = re.compile("[\\x00-\\x1f\\x7f\\u200b-\\u200f\\u202a-\\u202e\\u2066-\\u2069]")


def clean(s: Optional[str], max_len: int) -> Optional[str]:
    """Strip control / bidi-override characters, trim, and bound length."""
    if s is None:
        return None
    s = CONTROL.sub("", str(s)).strip()
    return s[:max_len] or None


@asynccontextmanager
async def lifespan(_app):
    db.get()
    yield


app = FastAPI(title="Bolo Khata", version=VERSION, lifespan=lifespan,
              docs_url="/docs" if DOCS else None, redoc_url=None,
              openapi_url="/openapi.json" if DOCS else None)
app.add_middleware(security.SecurityMiddleware)


@app.exception_handler(Exception)
async def _unhandled(request: Request, exc: Exception):
    log.exception("unhandled error on %s", request.url.path)
    return JSONResponse({"detail": "Something went wrong. Please try again."}, 500)


@app.exception_handler(RequestValidationError)
async def _invalid(request: Request, exc: RequestValidationError):
    # don't echo the submitted values back
    fields = sorted({".".join(str(p) for p in e.get("loc", [])[1:]) for e in exc.errors()})
    return JSONResponse({"detail": "Invalid input", "fields": fields}, 422)


# ---------------------------------------------------------------- models
class Context(BaseModel):
    awaiting: Optional[Literal["amount", "name", "confirm"]] = None
    name: Optional[str] = Field(None, max_length=60)
    amount: Optional[float] = Field(None, gt=0, le=10_000_000)
    type: Optional[Literal["credit", "payment"]] = None
    type_defaulted: Optional[bool] = False
    note: Optional[str] = Field(None, max_length=120)
    transcript: Optional[str] = Field(None, max_length=300)
    promise_date: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    days_ago: Optional[int] = Field(None, ge=0, le=7)
    settle: Optional[Literal["full", "half"]] = None
    model_config = {"extra": "ignore"}


class InterpretIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=300)
    lang: Lang = "hi"
    context: Optional[Context] = None
    # other readings the speech recogniser offered for the same audio (best first)
    alternatives: Optional[List[str]] = Field(None, max_length=5)

    @field_validator("alternatives")
    @classmethod
    def _alts(cls, v):
        if v is None:
            return v
        if any(not isinstance(x, str) or len(x) > 300 for x in v):
            raise ValueError("each alternative must be at most 300 characters")
        return v


class EntryIn(BaseModel):
    customer_id: Optional[int] = Field(None, gt=0)
    name: Optional[str] = Field(None, max_length=60)
    amount: float = Field(..., gt=0, le=10_000_000)
    type: Literal["credit", "payment"]
    note: Optional[str] = Field(None, max_length=120)
    transcript: Optional[str] = Field(None, max_length=300)
    lang: Lang = "hi"
    source: Literal["voice", "typed", "offline", "manual"] = "voice"
    promise_date: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    days_ago: Optional[int] = Field(None, ge=0, le=7)       # "kal ... diye the": dated yesterday

    @field_validator("promise_date")
    @classmethod
    def _promise(cls, v):
        return _check_promise(v)


def _check_promise(v):
    """A promise must be a real date between today and a year ahead (or empty to clear it)."""
    if v in (None, ""):
        return None
    try:
        d = date.fromisoformat(v)
    except ValueError:
        raise ValueError("promise_date must be YYYY-MM-DD")
    if not (date.today() <= d <= date.today() + timedelta(days=366)):
        raise ValueError("promise_date must be within the next year")
    return d.isoformat()


PHONE_RE = re.compile(r"^\+?[0-9][0-9 \-]{6,18}$")


class CustomerIn(BaseModel):
    name: Optional[str] = Field(None, max_length=60)
    phone: Optional[str] = Field(None, max_length=20)
    promise_date: Optional[str] = Field(None, max_length=10)

    @field_validator("promise_date")
    @classmethod
    def _promise(cls, v):
        return _check_promise(v)

    @field_validator("phone")
    @classmethod
    def _phone(cls, v):
        if v in (None, ""):
            return v
        if not PHONE_RE.match(v.strip()):
            raise ValueError("phone must be 7-15 digits")
        return v.strip()


class BatchIn(BaseModel):
    entries: List[EntryIn] = Field(..., min_length=1, max_length=8)
    lang: Lang = "hi"


class AliasIn(BaseModel):
    alias: str = Field(..., min_length=1, max_length=60)


class MergeIn(BaseModel):
    into: int = Field(..., gt=0)


class ConfirmEntry(Context):
    is_new: bool = False


class ConfirmTextIn(BaseModel):
    entry: ConfirmEntry
    lang: Lang = "hi"
    model_config = {"extra": "ignore"}


class PinIn(BaseModel):
    pin: str = Field(..., pattern=r"^\d{4,8}$")


class PinChangeIn(BaseModel):
    current: Optional[str] = Field(None, pattern=r"^\d{4,8}$")
    new: Optional[str] = Field(None, pattern=r"^\d{4,8}$")  # None = remove PIN


UPI_RE = re.compile(r"^[A-Za-z0-9._-]{2,256}@[A-Za-z][A-Za-z0-9]{1,63}$")


class SettingsIn(BaseModel):
    shop_name: Optional[str] = Field(None, max_length=60)
    upi_id: Optional[str] = Field(None, max_length=100)
    reminder_tone: Optional[Literal["polite", "firm"]] = None
    default_lang: Optional[Literal["hi", "mr", "en"]] = None

    @field_validator("upi_id")
    @classmethod
    def _upi(cls, v):
        if v in (None, ""):
            return v
        v = v.strip()
        if not UPI_RE.match(v):
            raise ValueError("UPI ID looks like name@bank")
        return v


class RemindedIn(BaseModel):
    channel: Literal["whatsapp", "call", "in_person", "sms"] = "whatsapp"


def shop_name():
    return db.get_setting("shop_name") or ENV_SHOP_NAME


# ---------------------------------------------------------------- basics
@app.get("/api/health")
def health():
    return {"ok": True, "version": VERSION}


@app.get("/api/config")
def config():
    return {"shop_name": shop_name(), "llm": llm.enabled(), "stt": stt.enabled(), "demo": db.has_demo(),
            "default_lang": default_lang(), "version": VERSION}


@app.get("/api/summary")
def summary():
    return db.summary()


# ---------------------------------------------------------------- auth
@app.get("/api/auth/status")
def auth_status(request: Request):
    enabled = security.pin_enabled()
    ok = (not enabled) or security.session_valid(request.cookies.get(security.COOKIE))
    return {"pin_enabled": enabled, "unlocked": ok,
            "retry_after": security.LOCKOUT.blocked_for(security.client_ip(request))}


@app.post("/api/auth/login")
def login(body: PinIn, request: Request):
    ip = security.client_ip(request)
    wait = security.LOCKOUT.blocked_for(ip)
    if wait:
        return JSONResponse({"detail": "Too many wrong PINs", "retry_after": wait}, 429)
    stored = db.get_setting("pin_hash")
    if not stored:
        return {"ok": True}
    if not security.verify_pin(body.pin, stored):
        security.LOCKOUT.fail(ip)
        db.add_audit("login_failed", ip)
        return JSONResponse({"detail": "Wrong PIN", "retry_after": security.LOCKOUT.blocked_for(ip)}, 401)
    security.LOCKOUT.ok(ip)
    resp = JSONResponse({"ok": True})
    security.set_cookie(resp, security.new_session(), request)
    return resp


@app.post("/api/auth/logout")
def logout(request: Request):
    security.end_session(request.cookies.get(security.COOKIE))
    resp = JSONResponse({"ok": True})
    resp.delete_cookie(security.COOKIE, path="/")
    return resp


@app.post("/api/auth/pin")
def set_pin(body: PinChangeIn, request: Request):
    """Set, change or remove the PIN. Changing/removing needs the current PIN."""
    ip = security.client_ip(request)
    stored = db.get_setting("pin_hash")
    if stored:
        wait = security.LOCKOUT.blocked_for(ip)
        if wait:
            return JSONResponse({"detail": "Too many wrong PINs", "retry_after": wait}, 429)
        if not body.current or not security.verify_pin(body.current, stored):
            security.LOCKOUT.fail(ip)
            return JSONResponse({"detail": "Current PIN is wrong"}, 401)
        security.LOCKOUT.ok(ip)
    db.clear_sessions()  # log out every other device
    if body.new:
        db.set_setting("pin_hash", security.hash_pin(body.new))
        resp = JSONResponse({"ok": True, "pin_enabled": True})
        security.set_cookie(resp, security.new_session(), request)
        return resp
    db.set_setting("pin_hash", None)
    return {"ok": True, "pin_enabled": False}


# ---------------------------------------------------------------- settings / export
@app.get("/api/settings")
def get_settings():
    return {"shop_name": shop_name(), "pin_enabled": security.pin_enabled(),
            "store_transcripts": db.STORE_TRANSCRIPTS, "llm": llm.enabled(), "stt": stt.enabled(),
            "demo": db.has_demo(), "version": VERSION, "upi_id": upi_id() or "",
            "reminder_tone": db.get_setting("reminder_tone") or "polite", "default_lang": default_lang()}


@app.patch("/api/settings")
def patch_settings(body: SettingsIn):
    name = clean(body.shop_name, 60)
    if name:
        db.set_setting("shop_name", name)
    if body.upi_id is not None:
        db.set_setting("upi_id", body.upi_id or None)
    if body.reminder_tone:
        db.set_setting("reminder_tone", body.reminder_tone)
    if body.default_lang:
        db.set_setting("default_lang", body.default_lang)
    return get_settings()


def _csv_safe(v):
    """Block spreadsheet formula injection (=, +, -, @, tab, CR) in exported cells."""
    if isinstance(v, str) and v[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + v
    return v


@app.get("/api/export.csv")
def export_csv():
    rows = db.export_rows()
    buf = io.StringIO()
    cols = ["id", "created_at", "customer", "phone", "type", "amount", "note", "status", "cancelled_at", "lang", "source"]
    w = csv.DictWriter(buf, fieldnames=cols)
    w.writeheader()
    for r in rows:
        w.writerow({k: _csv_safe(r.get(k)) for k in cols})
    db.add_audit("export_csv", f"{len(rows)} rows")
    return Response("﻿" + buf.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="bolo-khata-export.csv"'})


@app.get("/api/backup")
def backup():
    """The whole ledger as one SQLite file: keep it on a pen drive or in Google Drive."""
    data = db.backup_bytes()
    name = f"bolo-khata-backup-{date.today().isoformat()}.db"
    return Response(data, media_type="application/vnd.sqlite3",
                    headers={"Content-Disposition": f'attachment; filename="{name}"'})


@app.post("/api/demo/clear")
def clear_demo():
    """Remove the sample ledger so the shop starts empty. Real entries are never touched."""
    if not db.has_demo():
        return {"removed": 0}
    return {"removed": db.clear_demo()}


# ---------------------------------------------------------------- voice
@app.post("/api/transcribe")
async def transcribe(request: Request, lang: Lang = "hi"):
    """Fallback for browsers with no built-in speech recognition. Off unless STT_API_KEY is set."""
    if not stt.enabled():
        raise HTTPException(501, "Speech-to-text is not configured")
    ctype = request.headers.get("content-type", "")
    if not stt.ext_for(ctype):
        raise HTTPException(415, "Unsupported audio type")
    data = bytearray()
    async for chunk in request.stream():          # cap the real size, not just the declared one
        data += chunk
        if len(data) > stt.MAX_BYTES:
            raise HTTPException(413, "Audio too long")
    text = await run_in_threadpool(stt.transcribe, bytes(data), ctype, lang)
    return {"text": text or ""}


def _rules_need_help(rules):
    """The optional AI is a safety net: it is asked only when the rules could not read
    the sentence (no intent), or read an entry but found no amount and no settle-up."""
    if rules.intent == "unknown":
        return True
    return rules.intent == "entry" and rules.amount is None and not rules.settle


def _parse(text, context):
    rules = parse(text, context)
    if not llm.enabled():
        rules.signals.insert(0, "rules_only")
        return rules
    if not _rules_need_help(rules):                 # the rules read it: no AI call, no cost
        rules.signals.insert(0, "rules_first")
        return rules
    p = llm.parse_llm(text, context)
    if p is None or p.intent == "unknown":
        rules.signals.insert(0, "llm_fallback")
        return rules
    # dates, settle-ups and "kam kar do" come from the rules parser (deterministic, testable)
    p.promise_days, p.days_ago, p.settle = rules.promise_days, rules.days_ago, rules.settle
    p.signals = ["llm_checked"] + [x for x in rules.signals if x in ("type_reduce", "settle_full", "settle_half", "dated_past")]
    if p.intent == "entry" and rules.intent == "entry" and rules.type and not rules.type_defaulted:
        p.type, p.type_defaulted = rules.type, False      # the rules keep the say on money direction
    if "type_reduce" in rules.signals and p.intent == "entry":
        p.type, p.type_defaulted = "payment", False      # never add money the owner asked to take off
    if p.settle and p.intent == "entry" and rules.intent == "entry":
        p.amount, p.type = None, "payment"
    return p


def _reading_score(p):
    """How complete one reading of the audio is. Used only to choose between alternatives."""
    if p.intent == "unknown":
        return 0
    if p.intent != "entry":
        score = 6
        if p.name and db.match_customers(p.name)[0] == "exact":
            score += 2
        return score
    score = 1 + (2 if p.amount is not None else 0) + (2 if p.name else 0) + (0 if p.type_defaulted else 1)
    if p.name and db.match_customers(p.name)[0] == "exact":
        score += 2
    return score


def _best_reading(text, alternatives, ctx):
    """Chrome hears "Ramesh" as "rame shne" now and then. When it offers several readings,
    keep the first unless a later one is clearly more complete (a known name, an amount)."""
    cands = [text] + [a for a in (clean(x, 300) for x in (alternatives or [])) if a and a != text]
    if len(cands) == 1 or ctx.get("awaiting") == "confirm":
        return text
    best, best_score = text, _reading_score(parse(text, ctx))
    for alt in cands[1:4]:
        sc = _reading_score(parse(alt, ctx))
        if sc > best_score:
            best, best_score = alt, sc
    return best


def _resolve(p, ctx=None):
    """Turn a parsed entry into a pending entry (or a reason it needs a question)."""
    ctx = ctx or {}
    promise = None
    if p.promise_days is not None and (p.type or "credit") == "credit":
        promise = (date.today() + timedelta(days=p.promise_days)).isoformat()
    elif ctx.get("promise_date"):
        promise = _check_promise_quiet(ctx["promise_date"])
    pending = {"name": p.name, "amount": p.amount, "type": p.type or "credit",
               "type_defaulted": p.type_defaulted, "note": p.note, "transcript": clean(p.transcript, 300),
               "promise_date": promise if (p.type or "credit") == "credit" else None,
               "days_ago": p.days_ago or ctx.get("days_ago") or None}
    if p.amount is None or not p.name:
        return "incomplete", pending, []
    status, matches = db.match_customers(p.name)
    if status == "exact":
        c = matches[0]
        pending |= {"customer_id": c["id"], "name": c["name"], "is_new": False, "balance": c["balance"]}
    elif status == "new":
        pending |= {"customer_id": None, "is_new": True, "balance": 0, "similar": matches}
    return status, pending, matches


def _multi(text, lang):
    parts = split_multi(text)
    if not parts:
        return None
    entries = []
    for part in parts:
        p = _parse(part, {})
        p.name, p.note = clean(p.name, 60), clean(p.note, 120)
        status, pending, _ = _resolve(p)
        if status not in ("exact", "new"):
            return {"kind": "sequence", "texts": parts}       # ask about each one in turn
        entries.append(pending)
    lst = "; ".join(_short(e, lang) for e in entries)
    return {"kind": "multi", "entries": entries, "say": say("multi_confirm", lang, n=len(entries), list=lst)}


def _short(e, lang):
    word = {"credit": {"hi": "उधार", "mr": "उधार", "en": "credit"},
            "payment": {"hi": "जमा", "mr": "जमा", "en": "paid"}}[e["type"]][lang]
    return f"{e['name']} {inr(e['amount'])} {word}"


@app.post("/api/interpret")
def interpret(body: InterpretIn, request: Request):
    lang = body.lang
    ctx = body.context.model_dump() if body.context else {}
    text = clean(body.text, 300) or ""
    heard = _best_reading(text, body.alternatives, ctx)
    out = _interpret(heard, lang, ctx, request)
    if body.alternatives:
        out["heard"] = heard
    out["trace"] = _trace(out, heard, text, len(body.alternatives or []))
    return out


def _trace(out, heard, first, n_alts):
    """How the app understood one sentence, step by step: shown under the confirm card
    so the owner (or a judge) can see the logic, not just the result. Codes are
    translated in the app; values are data."""
    p = out.get("parsed") or {}
    sig = p.get("signals") or []
    steps = [{"k": "heard", "v": heard}]
    if n_alts:
        steps.append({"k": "alts", "v": n_alts + 1, "picked": heard != first})
    engine = ("llm" if "llm_checked" in sig else "fallback" if "llm_fallback" in sig else "rules")
    steps.append({"k": "engine", "v": engine})
    if p:
        steps.append({"k": "intent", "v": p.get("intent"), "conf": p.get("confidence")})
    e = out.get("entry") or out.get("pending") or {}
    if p.get("intent") == "entry":
        if p.get("name"):
            steps.append({"k": "name", "v": p["name"]})
        if e.get("amount") is not None:
            steps.append({"k": "amount", "v": e["amount"], "words": "amount_words" in sig,
                          "from": e.get("inferred")})
        why = next((x for x in sig if x.startswith("type_")), None)
        if why:
            steps.append({"k": "type", "v": e.get("type") or p.get("type"), "why": why})
        if e.get("days_ago"):
            steps.append({"k": "date", "v": e["days_ago"]})
        if e.get("promise_date"):
            steps.append({"k": "promise", "v": e["promise_date"]})
    kind = out.get("kind")
    if kind == "confirm":
        steps.append({"k": "match", "v": "new" if e.get("is_new") else "known", "bal": e.get("balance")})
        steps.append({"k": "save", "v": "tap" if e.get("needs_tap") else "auto"})
    elif kind == "choose":
        steps.append({"k": "match", "v": "ambiguous", "n": len(out.get("candidates") or [])})
    elif kind == "clarify":
        steps.append({"k": "ask", "v": out.get("awaiting")})
    return steps


def _interpret(text, lang, ctx, request=None):
    if not ctx:
        m = _multi(text, lang)
        if m:
            return {"parsed": None} | m
    p = _parse(text, ctx)
    p.name = clean(p.name, 60)
    p.note = clean(p.note, 120)
    if p.amount is not None and not (0 < float(p.amount) <= 10_000_000):
        p.amount = None
    base = {"parsed": p.dict()}

    if p.intent == "yes":
        return base | {"kind": "yes"}
    if p.intent == "no":
        return base | {"kind": "no", "say": say("cancelled", lang)}

    if p.intent == "undo":
        last = db.last_active_entry()
        if not last:
            return base | {"kind": "answer", "say": say("nothing_to_undo", lang)}
        db.cancel_entry(last["id"])
        return base | {"kind": "undone", "entry": last,
                       "say": say("undone", lang, name=last["customer_name"], amt=last["amount"])}

    if p.intent == "brief":
        rows = db.brief()
        if not rows:
            return base | {"kind": "answer", "say": say("brief_none", lang), "list": []}
        lst = ", ".join(f"{r['name']} {inr(r['balance'])}" for r in rows[:3])
        return base | {"kind": "brief", "list": rows,
                       "say": say("brief", lang, n=len(rows), amt=sum(r["balance"] for r in rows), list=lst)}

    if p.intent == "remind" and p.name:
        status, matches = db.match_customers(p.name)
        if status == "new":
            return base | {"kind": "answer", "say": say("not_found", lang, name=p.name)}
        if status == "ambiguous":
            return base | {"kind": "choose", "for": "balance", "candidates": matches,
                           "say": say("which", lang, name=p.name)}
        c = matches[0]
        if c["balance"] <= 0:
            return base | {"kind": "answer", "say": say("remind_nodue", lang, name=c["name"])}
        msg, wa, _ = reminder(c, lang, request)
        return base | {"kind": "remind", "customer_id": c["id"], "name": c["name"], "balance": c["balance"],
                       "phone": c["phone"], "reminder_text": msg, "whatsapp_url": wa,
                       "say": say("remind_ready", lang, name=c["name"], bal=c["balance"])}

    if p.intent == "today":
        rows = db.today_credit_customers()
        if not rows:
            return base | {"kind": "answer", "say": say("today_none", lang), "list": []}
        lst = ", ".join(f"{r['name']} {inr(r['amount'])}" for r in rows[:6])
        return base | {"kind": "answer", "list": rows,
                       "say": say("today", lang, n=len(rows), amt=sum(r["amount"] for r in rows), list=lst)}

    if p.intent == "open":
        if p.target == "customer" and p.name:
            status, matches = db.match_customers(p.name)
            if status == "new":
                return base | {"kind": "answer", "say": say("not_found", lang, name=p.name)}
            if status == "ambiguous":
                return base | {"kind": "choose", "for": "balance", "candidates": matches,
                               "say": say("which", lang, name=p.name)}
            c = matches[0]
            key = "balance" if c["balance"] > 0 else "balance_zero"
            return base | {"kind": "open", "route": f"#/c/{c['id']}", "customer": c,
                           "say": say(key, lang, name=c["name"], bal=c["balance"])}
        routes = {"collect": "#/collect", "customers": "#/customers", "reports": "#/reports",
                  "settings": "#/settings", "home": "#/"}
        if p.target in routes:
            return base | {"kind": "open", "route": routes[p.target], "say": say("open_" + p.target, lang)}

    if p.intent == "dues":
        rows = [c for c in db.list_customers() if c["balance"] > 0]
        rows.sort(key=lambda c: -c["balance"])
        if not rows:
            return base | {"kind": "answer", "say": say("dues_none", lang), "list": []}
        lst = ", ".join(f"{r['name']} {inr(r['balance'])}" for r in rows[:4])
        more = len(rows) - 4
        items = [{"customer_id": c["id"], "name": c["name"], "balance": c["balance"], "reason": "due"} for c in rows[:12]]
        return base | {"kind": "brief", "list": items,
                       "say": say("dues", lang, n=len(rows), amt=sum(r["balance"] for r in rows), list=lst)
                              + (say("dues_more", lang, n=more) if more > 0 else "")}

    if p.intent == "top":
        rows = [c for c in db.list_customers() if c["balance"] > 0][:5]
        lst = ", ".join(f"{r['name']} {inr(r['balance'])}" for r in rows)
        return base | {"kind": "answer", "list": rows, "say": say("top", lang, list=lst)}

    if p.intent == "total":
        s = db.summary()
        return base | {"kind": "answer", "say": say("total", lang, amt=s["outstanding"], n=s["customers_due"])}

    if p.intent == "balance" and p.name:
        status, matches = db.match_customers(p.name)
        if status == "new":
            return base | {"kind": "answer", "say": say("not_found", lang, name=p.name)}
        if status == "ambiguous":
            return base | {"kind": "choose", "for": "balance", "candidates": matches,
                           "say": say("which", lang, name=p.name)}
        c = matches[0]
        key = "balance" if c["balance"] > 0 else "balance_zero"
        return base | {"kind": "answer", "customer": c, "say": say(key, lang, name=c["name"], bal=c["balance"])}

    if p.intent == "promise" and p.name and p.promise_days is not None:
        status, matches = db.match_customers(p.name)
        if status == "new":
            return base | {"kind": "answer", "say": say("promise_unknown", lang, name=p.name)}
        if status == "ambiguous":
            return base | {"kind": "answer", "say": say("promise_which", lang, name=p.name)}
        c = matches[0]
        if c["balance"] <= 0:
            return base | {"kind": "answer", "say": say("promise_nodebt", lang, name=c["name"])}
        when = (date.today() + timedelta(days=p.promise_days)).isoformat()
        db.set_promise(c["id"], when)
        return base | {"kind": "promise", "customer_id": c["id"], "promise_date": when,
                       "say": say("promise_saved", lang, name=c["name"], when=when_label(when, lang))}

    if p.intent == "entry":
        if p.amount is None and p.settle and p.name:
            settled = _settle(p, lang)
            if settled:
                return base | settled
        status, pending, matches = _resolve(p, ctx)
        if p.amount is None:
            return base | {"kind": "clarify", "awaiting": "amount", "pending": pending,
                           "say": say("ask_amount", lang, name=p.name or "")}
        if not p.name:
            return base | {"kind": "clarify", "awaiting": "name", "pending": pending,
                           "say": say("ask_name", lang, amt=p.amount)}
        if status == "ambiguous":
            return base | {"kind": "choose", "for": "entry", "candidates": matches, "pending": pending,
                           "say": say("which", lang, name=p.name)}
        return base | {"kind": "confirm", "entry": pending, "say": confirm_text(pending, lang)}

    return base | {"kind": "unknown", "say": say("unknown", lang)}


def _settle(p, lang):
    """"Mohan ne poora hisaab clear kar diya": the amount is Mohan's balance (or half of it).
    Worked out from the ledger, then shown for a tap: an inferred amount never auto-saves."""
    status, matches = db.match_customers(p.name)
    if status != "exact":
        return None                                  # unknown or two Mohans: ask the amount as usual
    c = matches[0]
    if c["balance"] <= 0:
        return {"kind": "answer", "say": say("balance_zero", lang, name=c["name"])}
    bal = c["balance"]
    if p.settle == "full":
        amt = bal
    else:                                            # half, rounded half-up to whole rupees (never to 0)
        amt = int(bal / 2 + 0.5) if bal >= 2 else round(bal / 2, 2)
    p.amount = amt
    pending = {"customer_id": c["id"], "name": c["name"], "is_new": False, "balance": c["balance"],
               "amount": amt, "type": "payment", "type_defaulted": False, "note": p.note,
               "transcript": clean(p.transcript, 300), "promise_date": None, "days_ago": p.days_ago,
               "inferred": "settle_" + p.settle, "needs_tap": True}
    return {"kind": "confirm", "entry": pending, "say": confirm_text(pending, lang)}


def _check_promise_quiet(v):
    try:
        return _check_promise(v)
    except ValueError:
        return None


def confirm_text(e, lang):
    key = "confirm_credit" if e.get("type") == "credit" else "confirm_payment"
    parts = []
    if e.get("is_new"):
        parts.append(say("new_customer", lang, name=e.get("name") or ""))
    if e.get("inferred") in ("settle_full", "settle_half"):
        parts.append(say(e["inferred"], lang, name=e.get("name") or "", bal=e.get("balance") or 0))
    parts.append(say(key, lang, name=e.get("name") or "", amt=e.get("amount") or 0))
    if e.get("days_ago"):
        parts.append(say("dated_1" if e["days_ago"] == 1 else "dated_n", lang, n=e["days_ago"]))
    if e.get("promise_date") and e.get("type") == "credit":
        parts.append(say("promise_with", lang, when=when_label(e["promise_date"], lang)))
    if e.get("type_defaulted"):
        parts.append(say("defaulted", lang))
    return " ".join(parts)


@app.post("/api/confirm-text")
def confirm_text_api(body: ConfirmTextIn):
    e = body.entry.model_dump()
    e["name"] = clean(e.get("name"), 60)
    return {"say": confirm_text(e, body.lang)}


# ---------------------------------------------------------------- entries / customers
@app.post("/api/entries")
def create_entry(body: EntryIn):
    return _save_entry(body)


@app.post("/api/entries/batch")
def create_entries(body: BatchIn):
    """Several entries spoken in one sentence, confirmed once."""
    saved = [_save_entry(e) for e in body.entries]
    return {"entries": [x["entry"] for x in saved], "customers": [x["customer"] for x in saved],
            "say": say("saved_many", body.lang, n=len(saved))}


def _save_entry(body: EntryIn):
    cid = body.customer_id
    if cid is None:
        name = clean(body.name, 60)
        if not name:
            raise HTTPException(400, "name or customer_id required")
        cid = db.create_customer(name)["id"]
    elif not db.get_customer(cid):
        raise HTTPException(404, "customer not found")
    when = None
    if body.days_ago:
        when = (datetime.now() - timedelta(days=body.days_ago)).replace(microsecond=0).isoformat(sep=" ")
    e = db.add_entry(cid, body.amount, body.type, clean(body.note, 120), clean(body.transcript, 300),
                     body.lang, body.source, created_at=when)
    c = db.get_customer(cid)
    if body.type == "credit" and body.promise_date and c["balance"] > 0:
        c = db.set_promise(cid, body.promise_date)
    elif c["balance"] <= 0 and c.get("promise_date"):
        c = db.set_promise(cid, None)               # debt cleared: drop the promise
    lang = body.lang
    if c["balance"] > 0:
        msg = say("saved", lang, name=c["name"], bal=c["balance"])
    elif c["balance"] == 0:
        msg = say("saved_clear", lang, name=c["name"])
    else:
        msg = say("saved_advance", lang, name=c["name"], bal=-c["balance"])
    return {"entry": e, "customer": c, "say": msg}


@app.post("/api/entries/{eid}/cancel")
def cancel(eid: int):
    e = db.get_entry(eid)
    if not e:
        raise HTTPException(404, "entry not found")
    return {"entry": db.cancel_entry(eid, "manual undo")}


@app.get("/api/customers")
def customers(q: Optional[str] = None):
    rows = db.list_customers(clean(q, 60))
    oldest = db.aging()[1]
    for r in rows:
        r["days"] = oldest.get(r["id"], 0) if r["balance"] > 0 else 0
    return rows


@app.post("/api/customers")
def new_customer(body: CustomerIn):
    name = clean(body.name, 60)
    if not name:
        raise HTTPException(400, "name required")
    return db.create_customer(name, body.phone or None)


def _wa_phone(phone):
    if not phone:
        return ""
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) == 10:
        digits = "91" + digits
    return digits


def base_url(request: Optional[Request]):
    """Where customers reach this server. PUBLIC_URL wins; otherwise the request's own host."""
    env = os.getenv("PUBLIC_URL", "").strip().rstrip("/")
    if env:
        return env
    if request is None:
        return ""
    proto = request.url.scheme
    if os.getenv("COOKIE_SECURE", "").lower() == "true":
        proto = "https"                                # served over HTTPS behind the host's proxy
    elif os.getenv("TRUST_PROXY", "").lower() == "true":
        proto = request.headers.get("x-forwarded-proto", proto).split(",")[0].strip()
    return f"{proto}://{request.headers.get('host', request.url.netloc)}"


def statement_url(c, request):
    return f"{base_url(request)}/s/{db.share_token(c['id'])}"


def reminder(c, lang, request=None):
    """The WhatsApp reminder for one customer: (text, wa.me link, statement link)."""
    firm = (db.get_setting("reminder_tone") or "polite") == "firm"
    if c["balance"] > 0 and c.get("promise_date") and c["promise_date"] < date.today().isoformat():
        msg = say("reminder_overdue_firm" if firm else "reminder_overdue", lang, name=c["name"], shop=shop_name(),
                  bal=c["balance"], when=when_label(c["promise_date"], lang))
    else:
        msg = say("reminder_firm" if firm else "reminder", lang, name=c["name"], shop=shop_name(), bal=max(c["balance"], 0))
    url = statement_url(c, request) if request is not None else None
    if url and c["balance"] > 0:
        msg += "\n" + say("reminder_link" if upi_id() else "reminder_link_nopay", lang, url=url)
    return msg, f"https://wa.me/{_wa_phone(c['phone'])}?text={urllib.parse.quote(msg, safe='')}", url


@app.get("/api/customers/{cid}")
def customer(cid: int, request: Request, lang: Lang = "hi"):
    c = db.get_customer(cid)
    if not c:
        raise HTTPException(404, "customer not found")
    msg, wa, url = reminder(c, lang, request)
    days = db.aging()[1].get(cid, 0) if c["balance"] > 0 else 0
    last, n = db.reminder_stats().get(cid, (None, 0))
    return c | {"entries": db.customer_entries(cid), "reminder_text": msg, "whatsapp_url": wa, "statement_url": url,
                "aliases": db.aliases(cid), "oldest_due_days": days, "last_reminded_at": last, "reminders": n}


@app.post("/api/customers/{cid}/reminded")
def reminded(cid: int, body: RemindedIn):
    """The owner sent (or is about to send) a reminder: keep a record of it."""
    c = db.get_customer(cid)
    if not c:
        raise HTTPException(404, "customer not found")
    db.log_reminder(cid, body.channel, c["balance"])
    return {"ok": True}


@app.post("/api/customers/{cid}/share/reset")
def share_reset(cid: int, request: Request):
    """Make a new statement link; the old one stops working."""
    if not db.get_customer(cid):
        raise HTTPException(404, "customer not found")
    db.share_token(cid, reset=True)
    return {"statement_url": statement_url({"id": cid}, request)}


@app.get("/api/collect")
def collect(request: Request, lang: Lang = "hi"):
    q = db.collect_queue()
    for x in q:
        c = db.get_customer(x["customer_id"])
        x["reminder_text"], x["whatsapp_url"], _ = reminder(c, lang, request)
    return {"queue": q, "count": len(q), "total": round(sum(x["balance"] for x in q), 2)}


@app.get("/api/reports")
def reports():
    return db.reports()


@app.get("/s/{token}", include_in_schema=False)
def public_statement(token: str, lang: Optional[str] = None):
    """A customer's own statement, opened from the WhatsApp reminder. Read-only, no PIN,
    reachable only with the unguessable link; the owner can reset it any time."""
    c = db.customer_by_token(token)
    if not c:
        return HTMLResponse(statement.not_found(), 404, headers=statement.HEADERS)
    lang = lang if lang in LANGS else default_lang()
    html = statement.render(c, db.customer_entries(c["id"], 60), shop_name(), upi_id(), lang)
    return HTMLResponse(html, headers=statement.HEADERS)


@app.post("/api/customers/{cid}/alias")
def add_alias(cid: int, body: AliasIn):
    """Teach a nickname: the next time someone says "Pintu", it is Ramesh Patil."""
    if not db.get_customer(cid):
        raise HTTPException(404, "customer not found")
    alias = clean(body.alias, 60)
    if not alias:
        raise HTTPException(400, "alias required")
    return {"aliases": db.add_alias(cid, alias)}


@app.post("/api/customers/{cid}/merge")
def merge(cid: int, body: MergeIn):
    """Fold a duplicate customer (a misheard name) into the right one."""
    if cid == body.into:
        raise HTTPException(400, "cannot merge a customer into itself")
    if not db.get_customer(cid) or not db.get_customer(body.into):
        raise HTTPException(404, "customer not found")
    return db.merge_customers(cid, body.into)


@app.patch("/api/customers/{cid}")
def patch_customer(cid: int, body: CustomerIn):
    if not db.get_customer(cid):
        raise HTTPException(404, "customer not found")
    sent = body.model_fields_set
    if "promise_date" in sent:
        db.set_promise(cid, body.promise_date)
    if sent & {"name", "phone"}:
        return db.update_customer(cid, clean(body.name, 60), body.phone)
    return db.get_customer(cid)


@app.get("/api/audit")
def audit(limit: int = 100):
    return db.audit_log(max(1, min(limit, 500)))


# ---------------------------------------------------------------- frontend
if os.path.isdir(FRONTEND):
    app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

    @app.get("/sw.js", include_in_schema=False)
    def sw():
        return FileResponse(os.path.join(FRONTEND, "sw.js"), media_type="application/javascript",
                            headers={"Service-Worker-Allowed": "/"})

    @app.get("/manifest.webmanifest", include_in_schema=False)
    def manifest():
        return FileResponse(os.path.join(FRONTEND, "manifest.webmanifest"), media_type="application/manifest+json")

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(os.path.join(FRONTEND, "index.html"))
else:  # pragma: no cover
    @app.get("/", include_in_schema=False)
    def index_missing():
        return JSONResponse({"error": "frontend not found"}, 500)
