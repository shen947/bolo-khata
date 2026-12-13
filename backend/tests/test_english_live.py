"""English as Chrome's en-IN recogniser writes it (13 Dec finale feedback)."""
from app.parser import parse

def P(t, ctx=None):
    return parse(t, ctx or {})

def test_contraction_promise_is_credit():
    p = P("Ramesh Patil took ₹250 worth of groceries, he'll pay tomorrow.")
    assert (p.intent, p.type, p.amount, p.promise_days) == ("entry", "credit", 250, 1)

def test_weekday_promise_is_credit():
    p = P("Ramesh Patil took ₹250, he will pay on Friday")
    assert p.type == "credit" and p.amount == 250 and 1 <= p.promise_days <= 7

def test_will_pay_later_is_not_a_payment():
    p = P("Ramesh Patil took 250, he will pay later")
    assert p.type == "credit" and p.amount == 250

def test_not_paid_is_credit():
    assert P("Ramesh hasn't paid, he took 400").type == "credit"
    assert P("Ramesh did not pay, took 400").type == "credit"

def test_number_after_not_is_ignored():
    p = P("Ramesh paid 100, not 200")
    assert (p.type, p.amount) == ("payment", 100)

def test_correction_on_open_card_keeps_customer():
    card = {"awaiting": "confirm", "name": "Ramesh Patil", "type": "credit"}
    for t in ("No, it was 300", "Make it 300", "no 300", "It's 300", "Change it to 300", "Actually 300"):
        p = P(t, card)
        assert (p.intent, p.name, p.amount, p.type) == ("entry", "Ramesh Patil", 300, "credit"), t

def test_plain_no_and_yes_on_card():
    card = {"awaiting": "confirm", "name": "Ramesh Patil", "type": "credit"}
    assert P("No", card).intent == "no"
    assert P("nahi", card).intent == "no"
    assert P("Yes", card).intent == "yes"

def test_filler_is_never_a_customer():
    for t in ("Make it 300", "No, it was 300"):
        assert P(t).name is None, t

def test_currency_forms():
    for t in ("Ramesh Patil took Rs. 250", "ramesh patil took rs 250 of groceries", "Ramesh Patil ₹250 credit",
              "Ramesh Patil took two fifty", "Ramesh Patil took two hundred fifty rupees"):
        p = P(t)
        assert (p.type, p.amount) == ("credit", 250), t
    assert P("Ramesh Patil took ₹1,250 of groceries").amount == 1250
