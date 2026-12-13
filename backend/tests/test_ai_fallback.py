"""AI is a safety net, not the first reader.

The rules parser reads every sentence first. The optional AI (any OpenAI-compatible
endpoint, e.g. Gemini) is asked only when the rules could not read the sentence, and even
then the rules keep the final say on money direction, dates and settle-ups.
"""
import pytest

from app import main, llm
from app.parser import Parsed


@pytest.fixture
def ai(monkeypatch):
    calls = []

    def fake(text, context=None):
        calls.append(text)
        return fake.result

    fake.result = None
    monkeypatch.setattr(llm, "enabled", lambda: True)
    monkeypatch.setattr(llm, "parse_llm", fake)
    fake.calls = calls
    return fake


def test_rules_read_it_so_ai_is_not_called(ai):
    p = main._parse("Ramesh ne 250 ka saman liya", None)
    assert ai.calls == []
    assert p.source == "rules" and p.intent == "entry" and p.amount == 250 and p.type == "credit"


def test_reduce_sentence_never_reaches_ai(ai):
    p = main._parse("Ramesh ka 50 kam kar do", None)
    assert ai.calls == []
    assert p.type == "payment" and p.amount == 50


def test_settle_up_never_reaches_ai(ai):
    p = main._parse("Mohan ne poora hisaab clear kar diya", None)
    assert ai.calls == []
    assert p.settle == "full"


def test_navigation_and_questions_never_reach_ai(ai):
    for s in ["vasooli dikhao", "kaun kaun ka paisa baaki hai", "report kholo"]:
        main._parse(s, None)
    assert ai.calls == []


def test_ai_helps_only_when_rules_cannot_read(ai):
    ai.result = Parsed(intent="entry", name="Ramesh", amount=300, type="credit", confidence=0.8, source="llm")
    p = main._parse("xyzzy plugh frobnicate", None)
    assert ai.calls == ["xyzzy plugh frobnicate"]
    assert p.source == "llm" and "llm_checked" in p.signals


def test_ai_down_falls_back_to_rules(ai):
    ai.result = None                      # timeout, bad key, no network
    p = main._parse("xyzzy plugh frobnicate", None)
    assert ai.calls and p.source == "rules" and "llm_fallback" in p.signals


def test_rules_keep_direction_when_ai_is_asked(ai, monkeypatch):
    # rules found a clear payment but no amount; the AI claims credit: rules win on direction
    rules = Parsed(intent="entry", name="Mohan", amount=None, type="payment", type_defaulted=False,
                   transcript="t", signals=["type_payment"])
    monkeypatch.setattr(main, "parse", lambda text, ctx: rules)
    ai.result = Parsed(intent="entry", name="Mohan", amount=150, type="credit", confidence=0.9, source="llm")
    p = main._parse("Mohan ne paise diye", None)
    assert ai.calls
    assert p.type == "payment" and p.type_defaulted is False and p.amount == 150


def test_no_key_means_rules_only(monkeypatch):
    monkeypatch.setattr(llm, "enabled", lambda: False)
    p = main._parse("xyzzy plugh frobnicate", None)
    assert p.source == "rules" and "rules_only" in p.signals


def test_gemini_style_endpoint_end_to_end(monkeypatch):
    """A local stand-in for an OpenAI-compatible endpoint (as Gemini's is): checks the
    request we send and that a fenced JSON reply is read."""
    import json, threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    seen = {}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            seen["path"] = self.path
            seen["auth"] = self.headers.get("Authorization")
            seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            reply = {"choices": [{"message": {"content": '```json\n{"intent":"entry","name":"Gita","amount":65,"type":"payment","confidence":0.9}\n```'}}]}
            out = json.dumps(reply).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.handle_request, daemon=True).start()
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    monkeypatch.setenv("LLM_BASE_URL", f"http://127.0.0.1:{srv.server_port}/v1beta/openai")
    monkeypatch.setenv("LLM_MODEL", "gemini-3.5-flash-lite")
    monkeypatch.setenv("LLM_REASONING_EFFORT", "low")
    p = llm.parse_llm("Gita se 65 aaye")
    srv.server_close()
    assert seen["path"] == "/v1beta/openai/chat/completions"
    assert seen["auth"] == "Bearer test-key"
    assert seen["body"]["model"] == "gemini-3.5-flash-lite" and seen["body"]["reasoning_effort"] == "low"
    assert seen["body"]["response_format"] == {"type": "json_object"}
    assert p and p.intent == "entry" and p.name == "Gita" and p.amount == 65 and p.type == "payment"


def test_unreachable_ai_is_quick_and_safe(monkeypatch):
    import time
    monkeypatch.setenv("LLM_API_KEY", "k")
    monkeypatch.setenv("LLM_BASE_URL", "http://127.0.0.1:9/v1")   # nothing listens here
    t = time.time()
    assert llm.parse_llm("xyzzy") is None
    assert time.time() - t < 3


def test_ai_errors_are_logged_without_the_key(monkeypatch, caplog):
    import json, threading, logging
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            out = json.dumps({"error": {"message": "models/nope is not found; key secret-123 rejected"}}).encode()
            self.send_response(404); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.handle_request, daemon=True).start()
    monkeypatch.setenv("LLM_API_KEY", "secret-123")
    monkeypatch.setenv("LLM_BASE_URL", f"http://127.0.0.1:{srv.server_port}/v1")
    with caplog.at_level(logging.WARNING, logger="bolo.llm"):
        assert llm.parse_llm("xyzzy") is None
    srv.server_close()
    text = caplog.text
    assert "HTTP 404" in text and "not found" in text and "secret-123" not in text
