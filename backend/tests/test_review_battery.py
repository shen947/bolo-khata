"""100 counter sentences found by a full review before the finale (12 Dec 2026).
The first 60 were written first and used to find bugs (47/60 before fixes); the last 40 were
written afterwards (35/40 before their fixes). Each row: text, intent, name, amount, type.
amount None on an entry means a settle-up ("poora / aadha") filled from the ledger."""
import pytest
from app.parser import parse, split_multi

E = "entry"
CASES = [
("Ramesh took 200 on credit", E,"Ramesh",200,"credit"),
("Ramesh bought groceries worth 350", E,"Ramesh",350,"credit"),
("Sunita paid 500", E,"Sunita",500,"payment"),
("Sunita gave me 500", E,"Sunita",500,"payment"),
("I gave Sunita 500", E,"Sunita",500,"credit"),
("Mohan returned 100", E,"Mohan",100,"payment"),
("add 150 to Pappu's account", E,"Pappu",150,"credit"),
("Pappu cleared his dues", E,"Pappu",None,"payment"),
("how much does Ramesh owe", "balance","Ramesh",None,None),
("what is Sunita's balance", "balance","Sunita",None,None),
("who owes me the most", "top",None,None,None),
("total pending", "total",None,None,None),
("undo the last entry", "undo",None,None,None),
("remind Ramesh", "remind","Ramesh",None,None),
("Ramesh ne 2 kilo chawal liya 120 rupaye", E,"Ramesh",120,"credit"),
("Ramesh ko 120 ka chawal diya", E,"Ramesh",120,"credit"),
("Ramesh ne GPay se 300 bheje", E,"Ramesh",300,"payment"),
("Ramesh ne PhonePe kiya 300", E,"Ramesh",300,"payment"),
("Ramesh ne 300 online diye", E,"Ramesh",300,"payment"),
("Ramesh ka 300 aa gaya", E,"Ramesh",300,"payment"),
("Ramesh se 300 mil gaye", E,"Ramesh",300,"payment"),
("Ramesh ke 300 aaye", E,"Ramesh",300,"payment"),
("Ramesh ka 300 likh do", E,"Ramesh",300,"credit"),
("Ramesh ke naam 300 likho", E,"Ramesh",300,"credit"),
("Ramesh ke khaate mein 300 chadha do", E,"Ramesh",300,"credit"),
("Ramesh ka hisaab 300 kam karo", E,"Ramesh",300,"payment"),
("Ramesh ne saara udhaar chuka diya", E,"Ramesh",None,"payment"),
("Ramesh ka poora paisa aa gaya", E,"Ramesh",None,"payment"),
("Ramesh ne 500 mein se 300 diye", E,"Ramesh",300,"payment"),
("Ramesh ko pachaas rupaye ka doodh diya", E,"Ramesh",50,"credit"),
("Ramesh ne sava sau jama kiye", E,"Ramesh",125,"payment"),
("Ramesh ne saadhe teen sau ka saman liya", E,"Ramesh",350,"credit"),
("Ramesh ne paune do sau diye", E,"Ramesh",175,"payment"),
("Ramesh ne 1.5 hazaar liye", E,"Ramesh",1500,"credit"),
("Ramesh ne ek hazaar do sau liye", E,"Ramesh",1200,"credit"),
("Ramesh ne 2k ka saman liya", E,"Ramesh",2000,"credit"),
("Ramesh ka kitna hua", "balance","Ramesh",None,None),
("Ramesh ka hisaab batao", "balance","Ramesh",None,None),
("Ramesh ko message bhejo", "remind","Ramesh",None,None),
("aaj kisse paise lene hain", "brief",None,None,None),
("सुनीता ने 500 रुपये दे दिए", E,"सुनीता",500,"payment"),
("सुनीता को 500 का सामान दिया", E,"सुनीता",500,"credit"),
("सुनीता का 50 कम कर दो", E,"सुनीता",50,"payment"),
("सुनीता का कितना बाकी है", "balance","सुनीता",None,None),
("कौन कौन का पैसा बाकी है", "dues",None,None,None),
("रमेशने 300 रुपये दिले", E,"रमेश",300,"payment"),
("रमेशला 300 चे सामान दिले", E,"रमेश",300,"credit"),
("रमेशचे किती बाकी आहे", "balance","रमेश",None,None),
("Ramesh 250 udhaar", E,"Ramesh",250,"credit"),
("Ramesh 250 jama", E,"Ramesh",250,"payment"),
("250 Ramesh", E,"Ramesh",250,"credit"),
("Ramesh bhaiya ka 100", E,"Ramesh",100,"credit"),
("Sharma uncle ne 400 diye", E,"Sharma",400,"payment"),
("Ramesh ne 300 diye kal", E,"Ramesh",300,"payment"),
("Ramesh ne aaj 300 diye", E,"Ramesh",300,"payment"),
("Ramesh will pay 300 tomorrow", "promise","Ramesh",None,None),
("Ramesh kal tak de dega", "promise","Ramesh",None,None),
("galat entry hai hatao", "undo",None,None,None),
("Ramesh ki entry delete karo", "undo",None,None,None),
("Gita ne 80 ka tel liya", E,"Gita",80,"credit"),
("Gita ko 80 ka tel de diya", E,"Gita",80,"credit"),
("Gita ka 80 aaya", E,"Gita",80,"payment"),
("Gita se 80 mila", E,"Gita",80,"payment"),
("Gita ne 80 lautaye", E,"Gita",80,"payment"),
("Gita ne 80 wapas kiye", E,"Gita",80,"payment"),
("Gita ne paytm kiya 80", E,"Gita",80,"payment"),
("Gita paid 80 by UPI", E,"Gita",80,"payment"),
("Gita took bread and milk for 65", E,"Gita",65,"credit"),
("put 65 on Gita's khata", E,"Gita",65,"credit"),
("Gita owes 65 more", E,"Gita",65,"credit"),
("got 65 from Gita", E,"Gita",65,"payment"),
("received 65 from Gita", E,"Gita",65,"payment"),
("Gita ka 20 ghata do", E,"Gita",20,"payment"),
("Gita ka 20 kam kardo", E,"Gita",20,"payment"),
("Gita ne kaam wale 20 liye", E,"Gita",20,"credit"),
("Gita ne aadha hisaab chuka diya", E,"Gita",None,"payment"),
("Gita ne pura udhaar clear kar diya", E,"Gita",None,"payment"),
("Gita ka kitna baki", "balance","Gita",None,None),
("Gita ka balance", "balance","Gita",None,None),
("kis kis ka paisa baki hai", "dues",None,None,None),
("sabse zyada udhaar kiska", "top",None,None,None),
("kul kitna baaki hai", "total",None,None,None),
("Gita ko yaad dila do", "remind","Gita",None,None),
("Gita parso degi", "promise","Gita",None,None),
("Gita ne 300 liye, parso degi", E,"Gita",300,"credit"),
("Gita ne kal 300 liye the", E,"Gita",300,"credit"),
("pichli entry galat hai", "undo",None,None,None),
("गीता ने 80 का तेल लिया", E,"गीता",80,"credit"),
("गीता का 80 आया", E,"गीता",80,"payment"),
("गीता से 80 मिले", E,"गीता",80,"payment"),
("गीता ने पूरा हिसाब चुका दिया", E,"गीता",None,"payment"),
("गीता का 20 कम कर दो", E,"गीता",20,"payment"),
("गीताने 80 रुपये भरले", E,"गीता",80,"payment"),
("गीताला 80 चे तेल दिले", E,"गीता",80,"credit"),
("Gita ne sadhe chaar sau ka saman liya", E,"Gita",450,"credit"),
("Gita ne dedh sau diye", E,"Gita",150,"payment"),
("Gita ne 2.5k liye", E,"Gita",2500,"credit"),
("Gita ne ₹1,250 diye", E,"Gita",1250,"payment"),
("Gita ne 1000 mein se 600 diye", E,"Gita",600,"payment"),
]


@pytest.mark.parametrize("text,intent,name,amount,typ", CASES)
def test_counter_sentence(text, intent, name, amount, typ):
    p = parse(text)
    assert p.intent == intent, (text, p)
    if name:
        assert (p.name or "").split()[0] == name.split()[0], (text, p.name)
    assert p.amount == amount, (text, p.amount)
    if typ:
        assert p.type == typ, (text, p.type, p.signals)
    if intent == E and amount is None:
        assert p.settle in ("full", "half"), (text, p.settle)


def test_two_entries_in_one_breath():
    assert len(split_multi("Ramesh ne 250 liya aur Sunita ne 100 diye")) == 2


# ---------------------------------------------------------------- voice navigation (rubric: voice-first flow)
@pytest.mark.parametrize("text,target", [
    ("vasooli dikhao", "collect"), ("वसूली खोलो", "collect"), ("report kholo", "reports"),
    ("रिपोर्ट दिखाओ", "reports"), ("grahak dikhao", "customers"), ("open settings", "settings"),
    ("home pe jao", "home"), ("Ramesh ka khata kholo", "customer"), ("Sunita ka page kholo", "customer"),
])
def test_open_by_voice(text, target):
    p = parse(text)
    assert p.intent == "open" and p.target == target and p.amount is None, (text, p)


@pytest.mark.parametrize("text,intent", [
    ("Ramesh ka hisaab batao", "balance"), ("Ramesh ke khate me 300 add karo", E), ("Ramesh ne 250 liya", E),
])
def test_navigation_leaves_entries_alone(text, intent):
    assert parse(text).intent == intent
