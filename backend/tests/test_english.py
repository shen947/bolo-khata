"""English as a juror in Bengaluru would say it (13 Dec)."""
import pytest
from app.parser import parse


@pytest.mark.parametrize("text,name,amount,typ", [
    ("Sunita gave 150", "Sunita", 150, "payment"),
    ("Sunita gave me 150", "Sunita", 150, "payment"),
    ("I gave Mohan 400 worth of rice", "Mohan", 400, "credit"),
    ("Take 50 off Ramesh", "Ramesh", 50, "payment"),
    ("Put 80 on Sunita's tab", "Sunita", 80, "credit"),
    ("Ramesh took 250 on credit", "Ramesh", 250, "credit"),
    ("Mohan returned 100", "Mohan", 100, "payment"),
])
def test_english_entries(text, name, amount, typ):
    p = parse(text, None)
    assert (p.intent, p.name, p.amount, p.type) == ("entry", name, amount, typ)


def test_total_pending():
    p = parse("How much is pending in total", None)
    assert p.intent == "total" and p.name is None


def test_show_collections():
    p = parse("Show collections", None)
    assert p.intent == "open" and p.target == "collect"


def test_paid_everything_settles():
    p = parse("Sunita paid everything she owed", None)
    assert p.intent == "entry" and p.type == "payment" and p.settle == "full"
