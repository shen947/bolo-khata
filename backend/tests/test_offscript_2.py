"""Second off-script batch (13 Dec, before Round 1)."""
from app.parser import parse


def test_cut_is_a_correction():
    p = parse("Raju bhai ka 60 cut karo", None)
    assert p.intent == "entry" and p.amount == 60 and p.type == "payment"


def test_credit_with_a_promise_keeps_the_amount():
    p = parse("Anita didi ko 75 rupaye ki chocolate di, kal degi", None)
    assert p.intent == "entry" and p.name == "Anita Didi" and p.amount == 75 and p.type == "credit"
    assert p.promise_days == 1


def test_promise_only_still_works():
    p = parse("Ganesh kal 500 dega", None)
    assert p.intent == "promise" and p.promise_days == 1


def test_baaki_kal_is_a_promise_not_yesterday():
    p = parse("Ramesh ne 500 diye, baaki kal", None)
    assert p.intent == "entry" and p.amount == 500 and p.type == "payment"
    assert p.days_ago is None           # not dated yesterday (promise dates are kept on udhaar entries only)


def test_yesterday_still_dated():
    assert parse("Ramesh ne kal 300 diye the", None).days_ago == 1


def test_hisaab_ho_gaya_settles():
    p = parse("Sunita ka pura hisaab ho gaya", None)
    assert p.intent == "entry" and p.type == "payment" and p.settle == "full"


def test_date_is_not_money():
    p = parse("Sunita 15 tarikh ko degi", None)
    assert p.amount is None and p.name == "Sunita"


def test_names_do_not_swallow_words():
    assert parse("Mohan agle hafte dega", None).name == "Mohan"
    p = parse("give Mohan 90 on credit", None)
    assert p.name == "Mohan" and p.amount == 90 and p.type == "credit"
    assert parse("haan sahi hai", None).name is None
