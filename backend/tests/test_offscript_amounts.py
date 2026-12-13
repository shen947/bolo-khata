"""Off-script amounts found while testing the AI safety net (13 Dec).

The rules read these sentences confidently but got the amount wrong, so the AI was never
asked. A wrong amount is the worst failure: it is read back as if it were right."""
import pytest

from app.parser import parse


@pytest.mark.parametrize("text,name,amount,typ", [
    # "do" as the helper verb ("likh do", "badha do") next to digits is not the number 2
    ("Imran bhai ko kal ka bill likh do, 780", "Imran Bhai", 780, "credit"),
    ("Raju ka udhaar badha do 90 se", "Raju", 90, "credit"),
    ("Sunita ke khaate mein daal do 450", "Sunita", 450, "credit"),
    # English "one fifty" / "two fifty" is how shops say 150 / 250
    ("add one fifty to Sunita", "Sunita", 150, "credit"),
    ("Ramesh paid two fifty", "Ramesh", 250, "payment"),
])
def test_offscript_amounts(text, name, amount, typ):
    p = parse(text, None)
    assert p.intent == "entry"
    assert p.name == name
    assert p.amount == amount
    assert p.type == typ


@pytest.mark.parametrize("text", [
    "Kavita aunty ne 2 packet maggi aur ek sabun liya",
    "Mohan ne do sabun aur teen biscuit liye",
])
def test_item_counts_are_not_the_amount(text):
    p = parse(text, None)
    assert p.intent == "entry"
    assert p.amount is None          # the app asks "kitne ka?" instead of saving Rs 1


@pytest.mark.parametrize("text,amount", [
    ("Ramesh ne paanch rupaye diye", 5),          # a small amount is fine with a currency word
    ("Ramesh ne do sau ka saman liya", 200),
    ("Ramesh ne ek sau bees ka saman liya", 120),
    ("Ramesh ne 2 rupaye ki toffee li", 2),
    ("Ramesh ne das ka saman liya", 10),
    ("Ramesh ne dedh sau ka saman liya", 150),
    ("Sunita ne ek hazaar diye", 1000),
])
def test_existing_amounts_still_read(text, amount):
    assert parse(text, None).amount == amount


def test_dont_remember_is_not_a_reminder():
    p = parse("Ramesh se paisa aaya, kitna yaad nahi", None)
    assert p.intent == "entry" and p.name == "Ramesh" and p.type == "payment" and p.amount is None


def test_remind_still_works():
    for s in ["Ramesh ko yaad dilao", "remind Ramesh", "Ramesh ko yaad dila do"]:
        assert parse(s, None).intent == "remind", s


@pytest.mark.parametrize("text,amount", [
    ("Sunita took four hundred and twenty", 420),
    ("Mohan paid two thousand and fifty rupees", 2050),
])
def test_and_inside_a_number(text, amount):
    assert parse(text, None).amount == amount
