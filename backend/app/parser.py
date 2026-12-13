"""Rules-based parser for one spoken shop-counter sentence.

Works with no API key. Handles Hindi (Devanagari or romanised), Hinglish,
Marathi and English, e.g.
    "Ramesh ne 250 ka saman liya udhaar"
    "रमेश ने 250 का सामान लिया"
    "Sunita ne 500 jama kiye"
    "Pappu ko 3 packet doodh diya 90 rupaye"
    "Ramesh ka kitna baaki hai?"
    "aaj kis kis ka udhaar hai"
"""
import re
from dataclasses import dataclass, field, asdict
from typing import Optional

from .lang import norm, transliterate, HONORIFICS

# ---------------------------------------------------------------- numbers
UNITS = {
    # Hindi / Marathi (normalised keys)
    "ek": 1, "do": 2, "don": 2, "tin": 3, "char": 4, "pach": 5, "panch": 5, "pac": 5,
    "chah": 6, "sat": 7, "sath": 60, "ath": 8, "nau": 9, "nav": 9,
    "das": 10, "dah": 10, "giarah": 11, "giara": 11, "barah": 12, "bara": 12,
    "terah": 13, "tera": 13, "chodah": 14, "chauda": 14, "pandrah": 15, "pandra": 15,
    "solah": 16, "sola": 16, "satrah": 17, "atharah": 18, "unis": 19, "bis": 20,
    "pachis": 25, "tis": 30, "pentis": 35, "chalis": 40, "paintalis": 45,
    "pachas": 50, "pachpan": 55, "satar": 70, "pachatar": 75, "asi": 80, "nabe": 90,
    "dedh": 1.5, "derh": 1.5, "dhai": 2.5, "adhai": 2.5,
    # English
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15,
    "twenti": 20, "twenty": 20, "thirti": 30, "forti": 40, "fifti": 50, "sixti": 60,
    "seventi": 70, "eighti": 80, "nineti": 90, "half": 0.5,
}
MULT = {"sau": 100, "sav": 100, "hundred": 100, "hajar": 1000, "k": 1000,
        "hajaar": 1000, "thousand": 1000, "lak": 100000, "lakh": 100000, "lac": 100000}
FRACT_PREFIX = {"sade": 0.5, "sadhe": 0.5, "sarhe": 0.5, "sava": 0.25, "pone": -0.25, "paune": -0.25}

# ---------------------------------------------------------------- keywords (normalised)
CURRENCY = {"paise", "paisa", "pese", "rs", "rupe", "rupae", "rupie", "rupia", "rupai", "rupees", "rupes", "rupee", "ru", "rupaia", "rupaie", "rupaye", "inr", "rupei", "rupa", "rupaian", "rupaiache", "rupaiachi"}
PAYMENT_STRONG = {"jama", "jma", "chukaia", "chukae", "chukai", "chukaie", "vapas", "vapis", "lautae", "lautaia", "lotae", "lotaia", "paid", "pai", "pay", "paiment", "payment", "received", "recived", "receive", "return", "returned", "bhare", "bharle", "bharla", "bharli", "settled", "setled", "upi", "chuka", "chukaya", "chukta", "lautaie", "lautai", "lautaye", "lautaya",
                  "bharale", "bharala", "bharali", "bharalia", "gpai", "gpay", "fonpe", "phonepe", "paytm", "clear", "cleared", "jmakie", "jamakie"}
GIVE_VERBS = {"die", "dia", "de", "diia", "dile", "dila", "dili", "deke", "dedie", "gave", "given"}
CREDIT_KW = {"udhar", "udhari", "udar", "udari", "udhaar", "lia", "le", "lie", "liia", "legaia", "lekar", "leke", "saman", "saaman", "maal", "mal", "credit", "took", "taken", "bought", "ghetle", "ghetla", "ghetli", "ghetale", "nele", "nela", "neli", "khata", "khate", "purchase"}
MARKERS_SUBJ = {"ne", "ni", "nin"}          # Ramesh ne ... (subject)
MARKERS_OBJ = {"ko", "la"}       # Pappu ko ... (recipient)
MARKERS_POSS = {"ka", "ki", "ke", "che", "chi", "cha", "kade", "iance", "ianche", "iancha", "ianchi"}
QUESTION = {"kitna", "kitne", "kitni", "kitana", "kitane", "kitani", "kiti", "kitni", "how", "much", "balance", "bakaia", "bakaya", "owe", "owes", "due", "batao", "bolo", "sangha", "sanga", "?"}
DUE_WORDS = {"baki", "baaki", "bakaia", "balance", "due", "owe", "owes", "pending", "outstanding", "lene", "dene", "udhar", "hisab", "hisaab"}
TODAY = {"aj", "aaj", "today"}
WHO = {"kis", "kisne", "kisko", "kisse", "kisase", "kinse", "kinko", "konakadun", "kunakadun", "kunala", "kon", "kaun", "kaunse", "who", "kona", "konache", "konala", "konakade", "list", "sab", "sare", "sabhi",
       "sabka", "sabki", "sabke", "sabaka", "sabaki", "sabake", "everyone", "everybody", "all", "sagle", "saglyanche"}
TOP = {"sabse", "sabase", "jiada", "jada", "jyada", "ziada", "most", "highest", "top", "sarvat", "jast", "biggest"}
TOTAL = {"kul", "total", "overall", "ekun", "milake", "milakar"}
UNDO = {"cancel", "undo", "rad", "radd", "hatao", "hata", "delete", "galat", "mitao", "mita", "remove", "wrong", "kat", "kato", "katao", "rada", "kainsal", "kensal", "kansal"}
LAST = {"pichli", "pichla", "last", "previous", "akhri", "shevti", "magil", "abhi", "pichle", "pichali", "pichale", "pichla"}
# --- reminders and the daily collection brief
REMIND_CORE = {"yaad", "yad", "remind", "reminder", "aathvan", "athvan", "athavan", "aathavan", "whatsapp", "watsap",
               "vatsap", "message", "msg", "sandesh", "tagada", "takaja"}
REMIND_EXTRA = {"dilao", "dila", "dilado", "dilana", "dilaiye", "dilaana", "bhejo", "bhej", "bhejdo", "bhejiye", "send",
                "kara", "karo", "kar"}
COLLECT = {"lene", "lena", "leni", "vasul", "vasuli", "wasool", "collect", "collection", "ghyaiache", "ghyaiachi",
           "ghiaiache", "milne", "aane", "ana"}
YES = {"han", "haan", "ha", "hm", "hmm", "ji", "yes", "sahi", "thik", "thek", "barobar", "ok", "okay", "ho", "hoi", "bilkul", "correct", "right", "save"}
NO = {"nahi", "nai", "na", "no", "nako", "galat", "wrong", "cancel", "nahin", "mat", "nahi"}

# --- "kal dega" style promises: a time word + a future verb
FUTURE_VERBS = {"dega", "degi", "denge", "dengi", "dunga", "dungi", "dege", "dene", "dein", "deta", "deti", "deto", "dete",
                "diel", "deil", "deu", "denar", "denare", "dungaa", "will", "shall", "promised", "promises", "promise"}
FUTURE_SUFFIX = ("ega", "egi", "enge", "unga", "ungi", "engi")     # lautaega, chukaegi, layenge ...
T_TOMORROW = {"kal", "udia", "tomorov", "tomoro", "kl"}
T_AFTER = {"parason", "parava", "parso", "parsu", "parson", "parsoon"}
T_TODAY = {"aj", "sam", "tonight", "evening", "sanj", "sanjh", "sandhia", "tonite", "today"}
U_DAY = {"din", "divas", "dinon", "days", "day"}
U_WEEK = {"hafte", "hafta", "saptah", "week", "weeks", "athvade", "aathvade"}
U_MONTH = {"mahine", "mahina", "month", "months", "mahinia", "mahinyat"}

# --- "Ramesh ka 50 kam kar do": take money OFF the balance (a payment), never add it
REDUCE = {"ghatao", "ghata", "ghatado", "ghatana", "minus", "reduce", "less", "vaja", "vajakar"}
# "kam" is also "kaam" (work) once normalised, so it counts only as "kam kar do" / "kam karo" / "kami karo"
REDUCE_WEAK = {"kam", "kum", "kami"}
REDUCE_VERB = {"kar", "karo", "kardo", "karde", "kardena", "do", "de", "dena", "karna", "kijie", "kariye", "kara"}
REDUCE_CUT = {"kat", "kaat", "kato", "katao", "kaatdo", "katdo", "cut", "cutt", "cutdo"}       # "50 kaat do" (with an amount, not an undo)
INCREASE = {"badhao", "badha", "badhado", "badhana", "jod", "jodo", "plus", "vadhva", "vadhav"}
# --- "Mohan ne poora hisaab clear kar diya": the amount is his whole (or half) balance
SETTLE_FULL = {"poora", "pura", "pure", "puri", "poore", "poori", "sara", "saara", "sare", "saare", "full", "whole",
               "entire", "sampurn", "sampurna", "purn", "sagla", "sagle", "sagli", "sab", "sabhi", "pura", "everything", "all"}
SETTLE_HALF = {"aadha", "adha", "adhe", "aadhe", "adhi", "aadhi", "half", "ardha", "ardhe"}
# "udhaar chuka diya" / "udhaar clear": paying the credit back, even though "udhaar" is said
CLEAR_WORDS = {"lautaie", "lautai", "bharale", "bharala", "bharali", "chuka", "chukaia", "chukae", "chukai", "chukaya", "chukta", "clear", "cleared", "vapas", "vapis",
               "lautae", "lautaia", "lotae", "lotaia", "return", "returned", "bhare", "bharle", "bharla", "bharli"}
# "Ramesh ka 300 aa gaya" / "Ramesh se 300 mil gaye": the shop received money
RECV_ONE = {"aia", "aie", "ai", "mila", "mile", "mili", "got", "received", "recived", "receive", "milgaia", "agaia"}
RECV_PAIR_FIRST = {"a", "mil"}
RECV_PAIR_SECOND = {"gaia", "gaie", "gai", "gae", "gia"}
# "vasooli dikhao" / "report kholo" / "Ramesh ka khata kholo": move around the app by voice
NAV_VERBS = {"dikhao", "dikha", "dikhaie", "dikhaiye", "kholo", "khol", "kholie", "open", "sov", "jao", "chalo", "dakhva",
             "dakhava", "ughda", "ughada", "go"}
NAV_TARGETS = {
    "collect": {"vasuli", "vasul", "colect", "colection", "colections", "colect", "tagada"},
    "customers": {"grahak", "customers", "customer", "grahakon", "grahakan", "sare"},
    "reports": {"report", "reports", "riport", "riports", "chart"},
    "settings": {"seting", "setings", "setting", "settings"},
    "home": {"home", "hom", "ghar"},
}
NAV_CUSTOMER = {"khata", "khate", "page", "pej", "ledger", "account", "acunt", "hisab", "hisaab"}
TO_ME = {"me", "us", "mujhe", "muje", "hame", "hume", "hamko", "mujhko"}        # "Sunita gave me 500"
OUT_OF = {"mein", "mai", "me", "mese", "out"}                                    # "500 mein se 300 diye"
# --- "Kal Ramesh ne 100 diye the": the entry happened yesterday, not today
T_YESTERDAY = {"yesterday", "kal", "kl", "kalcha", "kalchya", "kalchi", "kalla"}
T_DAYBEFORE = {"parason", "parso", "parsu", "parson", "parsoon", "parava"}
PAST = {"tha", "the", "thi", "tho", "hota", "hoti", "hote", "lia", "liia", "dia", "diia", "die", "kie", "kia", "kiye",
        "liye", "diye", "gave", "took", "paid", "bought", "returned", "dile", "dila", "dili", "ghetle", "ghetla",
        "ghetli", "kele", "keli", "kela", "bhare", "chukaia", "chukae", "chukai", "lautaia", "lautae", "vapas"}

STOP = {
    "aj", "abhi", "kal", "sam", "subah", "subh", "rat", "se", "mein", "me", "mai", "par", "pe",
    "aur", "or", "and", "hai", "he", "ha", "tha", "the", "thi", "ho", "hua", "hue", "gaia", "gaya", "gia",
    "gai", "gae", "kar", "kie", "kia", "kiye", "kiia", "karo", "karna", "diia", "the", "a", "an", "of",
    "for", "on", "to", "has", "have", "had", "is", "was", "from", "rupe", "ka", "ki", "ke", "uska", "uske",
    "unka", "unke", "apna", "aapka", "mera", "hamara", "vala", "vale", "vali", "packet", "paket", "kilo",
    "kg", "litre", "liter", "ltr", "gram", "dabba", "bori", "bag", "pis", "piece", "pieces", "aahe",
    "ahe", "ahet", "kele", "keli", "kela", "zale", "jhale", "ata", "atta" , "tak", "liie", "liye", "lie",
    "worth", "of", "credit", "plis", "please", "bhaiia", "entri", "entry", "naam", "nam", "name",
    "customer", "grahak", "account", "acunt", "his", "her", "dues", "put", "agle", "agli", "agla", "next", "give", "write", "likh", "likho",
    "haan", "han", "sahi", "galat", "take", "tab", "in", "colections", "colection", "show", "tarikh", "tarik", "tareekh", "taarikh", "tarikh", "date", "got", "received", "recived", "on", "should", "i", "send", "add", "dalo", "daalo", "jodo", "ab", "fir", "phir", "bhi", "does", "did", "much", "how", "what", "kitna", "by", "money",
    "it", "its", "make", "change", "actually", "sorry", "wait", "she", "they", "him", "them", "not", "no",
}
ITEM_HINTS = {"dud", "doodh", "dudh", "ata", "atta", "chaval", "caval", "dal", "tel", "oil", "sabun", "chini", "sugar", "chai", "biskut", "biscuit", "masala", "anda", "ande", "bread", "maida", "rice", "namak", "ghi", "ghee", "surf", "saman", "maal", "mal", "sigret", "gutka", "paneer", "dahi", "makhan", "batter", "butter", "kirana", "rashan", "rasan", "gas", "kerosin"}


def _N(s):
    return {norm(x) if x != "?" else x for x in s}


UNITS = {norm(k): v for k, v in UNITS.items()}
EN_ONES = {norm(w) for w in ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine")}
EN_TENS = {norm(w) for w in ("twenty", "twenti", "thirti", "forti", "fifti", "sixti", "seventi", "eighti", "nineti")}
_YAAD = {norm("yaad"), norm("yad")}
_I_WE = {norm(w) for w in ("i", "we", "maine", "hamne")}
_HISAB = {norm(w) for w in ("hisab", "hisaab", "hishab", "khata")}
_DONE = {norm(w) for w in ("gaya", "gaia", "gya", "barabar", "khatam", "khatm", "done")}
_BAAKI = {norm(w) for w in ("baki", "baaki", "baqi", "bakaya", "baakee")}
_DATE_WORDS = {norm(w) for w in ("tarikh", "tarik", "tareekh", "taarikh", "date")}
_PAST_GIVE = {norm(w) for w in ("di", "li", "diya", "liya", "dia", "lia", "diye", "liye", "dili", "dile", "dila")}
_NEG = {norm(w) for w in ("nahi", "nahin", "nai", "na", "nhi")}
_DIGITS = re.compile(r"\d+(\.\d+)?")
MULT = {norm(k): v for k, v in MULT.items()}
FRACT_PREFIX = {norm(k): v for k, v in FRACT_PREFIX.items()}
(CURRENCY, PAYMENT_STRONG, GIVE_VERBS, CREDIT_KW, MARKERS_SUBJ, MARKERS_OBJ, MARKERS_POSS,
 QUESTION, DUE_WORDS, TODAY, WHO, TOP, TOTAL, UNDO, LAST, YES, NO, STOP, ITEM_HINTS,
 FUTURE_VERBS, T_TOMORROW, T_AFTER, T_TODAY, U_DAY, U_WEEK, U_MONTH,
 REMIND_CORE, REMIND_EXTRA, COLLECT, REDUCE, REDUCE_CUT, INCREASE, SETTLE_FULL, SETTLE_HALF,
 T_YESTERDAY, T_DAYBEFORE, PAST, REDUCE_WEAK, REDUCE_VERB, CLEAR_WORDS) = map(_N, (
    CURRENCY, PAYMENT_STRONG, GIVE_VERBS, CREDIT_KW, MARKERS_SUBJ, MARKERS_OBJ, MARKERS_POSS,
    QUESTION, DUE_WORDS, TODAY, WHO, TOP, TOTAL, UNDO, LAST, YES, NO, STOP, ITEM_HINTS,
    FUTURE_VERBS, T_TOMORROW, T_AFTER, T_TODAY, U_DAY, U_WEEK, U_MONTH,
    REMIND_CORE, REMIND_EXTRA, COLLECT, REDUCE, REDUCE_CUT, INCREASE, SETTLE_FULL, SETTLE_HALF,
    T_YESTERDAY, T_DAYBEFORE, PAST, REDUCE_WEAK, REDUCE_VERB, CLEAR_WORDS))
_WILL = {norm("will"), norm("shall")}
# "he will pay on Friday": the next such day (a week ahead if it is today)
WEEKDAYS = {}
for _i, _ws in enumerate((("monday", "somvar", "somwar"), ("tuesday", "mangalvar", "mangalwar"), ("wednesday", "budhvar", "budhwar"),
                          ("thursday", "guruvar", "guruwar", "brihaspativar"), ("friday", "shukravar", "shukrawar"),
                          ("saturday", "shanivar", "shaniwar"), ("sunday", "ravivar", "raviwar", "itvar", "itwar"))):
    for _w in _ws:
        WEEKDAYS[norm(_w)] = _i
# words around a spoken correction ("no, it was 300", "make it 300"): never a name
_FILLER = {norm(w) for w in ("no", "nahi", "nahin", "it", "its", "make", "was", "is", "change", "to", "not", "actually",
                             "sorry", "wait", "karo", "kar", "do", "tha", "hai", "galat", "amount", "rupees", "rs", "the")}
_WILL_VERBS = {norm(w) for w in ("bring", "give", "settle")}
PROMISE_WORDS = FUTURE_VERBS | T_TOMORROW | T_AFTER | T_TODAY | U_DAY | U_WEEK | U_MONTH
CURRENCY_STEMS = _N({"rupaian", "rupaia", "rupae"})


@dataclass
class Parsed:
    intent: str = "unknown"          # entry | balance | today | top | total | dues | open | undo | remind | brief | yes | no | unknown
    name: Optional[str] = None
    amount: Optional[float] = None
    type: Optional[str] = None       # credit | payment
    type_defaulted: bool = False
    note: Optional[str] = None
    promise_days: Optional[int] = None   # "kal dega" -> 1 (days from today); None = no promise
    confidence: float = 0.0
    transcript: str = ""
    source: str = "rules"
    target: Optional[str] = None         # intent "open": collect | customers | reports | settings | home | customer
    settle: Optional[str] = None         # "full" | "half": amount = the customer's balance (or half of it)
    days_ago: Optional[int] = None       # "kal ... diye the" -> 1; the entry is dated in the past
    signals: list = field(default_factory=list)   # why the parser decided what it did (shown in the app)

    def dict(self):
        return asdict(self)


DEV_SUFFIXES = ["कडे", "ने", "ला", "चे", "ची", "चा", "चं", "नी"]
KEEP_WHOLE = {"कोणाला", "मला", "तुला", "त्याला", "आपला", "माझा", "उधारीचे",
              "लेने", "देने", "घ्यायचे", "घ्यायची", "द्यायचे", "किसने", "उसने"}


def _split_suffix(tok: str):
    """Marathi glues case markers onto names: "रमेशने" -> "रमेश", "ने"."""
    if re.search(r"[\u0900-\u097F]", tok) and tok not in KEEP_WHOLE:
        for suf in DEV_SUFFIXES:
            if tok.endswith(suf) and len(tok) - len(suf) >= 2:
                stem = tok[: -len(suf)]
                if norm(stem) not in CURRENCY_STEMS:
                    return [stem, suf]
                return [tok]
    return [tok]



def _tokenise(text: str):
    text = (text or "").replace("₹", " rs ").replace(",", "")
    text = re.sub(r"(\w)['’]ll\b", r"\1 will", text, flags=re.I)       # "he'll pay" -> "he will pay"
    text = re.sub(r"(\w)n['’]t\b", r"\1 not", text, flags=re.I)        # "hasn't" -> "has not"
    text = re.sub(r"(\w)['’]s\b", r"\1", text)                  # "Sunita's balance" -> "Sunita balance"
    # split "250rs" / "rs250"
    text = re.sub(r"(\d)([^\d\s.])", r"\1 \2", text)
    text = re.sub(r"([^\d\s.])(\d)", r"\1 \2", text)
    # a dot splits words but not "1.5" (so "1.5 hazaar" is 1,500, not 1 + 5 thousand)
    raw = [t for t in re.split(r"[\s!।,;:]+|(?<!\d)\.|\.(?!\d)|(?<=\S)\?|\?(?=\S)", text) if t]
    toks = []
    for r in raw:
        if r == "?":
            toks.append(("?", "?"))
            continue
        clean = r.strip("\"'()[]{}")
        if not clean:
            continue
        for part in _split_suffix(clean):
            n = part if re.fullmatch(r"\d+\.\d+", part) else norm(part)
            if n.endswith("ase") and n[:-3] in UNITS and re.search(r"[\u0900-\u097F]", part):
                toks.append((part, n[:-3]))      # "तीनशे" -> three hundred
                toks.append(("शे", "sau"))
            else:
                toks.append((part, n))
    if "?" in text and not any(n == "?" for _, n in toks):
        toks.append(("?", "?"))
    return toks


def _is_number_tok(n: str) -> bool:
    return bool(re.fullmatch(r"\d+(\.\d+)?", n)) or n in UNITS or n in MULT or n in FRACT_PREFIX


def _small_number(n):
    if re.fullmatch(r"\d+", n):
        return int(n)
    v = UNITS.get(n)
    return int(v) if v and float(v).is_integer() else None


def _promise(toks):
    """Find "will pay tomorrow"-style promises. Returns (days_from_today | None, token_indexes_used)."""
    norms = [n for _, n in toks]
    fut = {i for i, n in enumerate(norms) if n in FUTURE_VERBS or (len(n) >= 4 and n.endswith(FUTURE_SUFFIX))}
    if not fut:
        return None, set()
    days, used = None, set()
    for i, n in enumerate(norms):
        if n in T_AFTER:
            days, used = 2, {i}
        elif n in T_TOMORROW:
            days, used = 1, {i}
        elif n in T_TODAY and days is None:
            days, used = 0, {i}
        elif n in WEEKDAYS:
            from datetime import datetime, timedelta
            today = (datetime.utcnow() + timedelta(hours=5, minutes=30)).weekday()
            days, used = ((WEEKDAYS[n] - today) % 7) or 7, {i}
        elif n in U_DAY | U_WEEK | U_MONTH:
            q = _small_number(norms[i - 1]) if i > 0 else None
            if q is None and n in U_DAY:
                continue                                  # a bare "din" is not a date
            q = q or 1
            days = q * (1 if n in U_DAY else 7 if n in U_WEEK else 30)
            used = {i} | ({i - 1} if i > 0 and _small_number(norms[i - 1]) is not None else set())
        if days is not None and n not in T_TODAY:
            break
    if days is None or days > 365:
        return None, set()
    used |= fut
    for i in fut:                                         # "de dega" / "lauta dunga": the helper verb is part of the promise
        if i > 0 and norms[i - 1] in GIVE_VERBS | {"le", "lauta", "chuka"}:
            used.add(i - 1)
    for i in fut:                                         # "will pay" / "will return": swallow the verb too
        if norms[i] in _WILL and i + 1 < len(norms) and norms[i + 1] in (PAYMENT_STRONG | GIVE_VERBS | _WILL_VERBS):
            used.add(i + 1)
    return days, used


def _parse_amount(toks, skip=frozenset()):
    """Return (amount, set_of_token_indexes_used). Picks the number run that is
    most likely the rupee amount (next to a currency word, else the largest)."""
    runs, i = [], 0
    while i < len(toks):
        if _is_number_tok(toks[i][1]) and i not in skip:
            j = i
            while j < len(toks) and _is_number_tok(toks[j][1]) and j not in skip:
                if j > i and _DIGITS.fullmatch(toks[j][1]) and toks[j - 1][1] in UNITS:
                    break                         # "likh do 780", "badha do 90": a word then digits is two things
                j += 1
                if (j + 1 < len(toks) and toks[j][1] == "and" and toks[j - 1][1] in MULT
                        and _is_number_tok(toks[j + 1][1]) and j + 1 not in skip):
                    j += 1                        # "four hundred and twenty": "and" stays inside the number
            runs.append((i, j))
            i = j
        else:
            i += 1
    best, best_score, used = None, -1, set()
    for (a, b) in runs:
        total, cur, frac = 0.0, 0.0, 0.0
        only_mult = True
        for k in range(a, b):
            n = toks[k][1]
            if re.fullmatch(r"\d+(\.\d+)?", n):
                cur += float(n) + frac; frac = 0; only_mult = False
            elif n in FRACT_PREFIX:
                frac = FRACT_PREFIX[n]; only_mult = False
            elif n in UNITS:
                cur += UNITS[n] + frac; frac = 0; only_mult = False
            elif n in MULT:
                m = MULT[n]
                base = (cur or 1) + frac if frac and not cur else (cur or 1)    # "sava sau" = 1.25 x 100
                frac = 0
                if m >= 1000:
                    total += base * m; cur = 0
                else:
                    cur = base * m
        value = total + cur
        if b - a == 2 and toks[a][1] in EN_ONES and toks[a + 1][1] in EN_TENS:
            value = UNITS[toks[a][1]] * 100 + UNITS[toks[a + 1][1]]   # "one fifty" = 150, "two fifty" = 250
        if all(toks[k][1] == "half" for k in range(a, b)):
            continue                              # "paid half" is a share of the balance, not 50 paise
        nxt = toks[b][1] if b < len(toks) else ""
        prv = toks[a - 1][1] if a > 0 else ""
        if b - a == 1 and toks[a][1] in ("do", "don") and not (nxt in CURRENCY or prv in CURRENCY or nxt in MARKERS_POSS):
            continue                              # "yaad dila do" / "kam kar do": "do" is "give", not 2
        if value <= 0:
            continue
        if nxt in _DATE_WORDS:
            continue                              # "15 tarikh ko": a date, not rupees
        near_money = nxt in CURRENCY or prv in CURRENCY or nxt in MARKERS_POSS or nxt in {"ka", "ki", "ke", "cha", "che", "chi"}
        if (value < 10 and not near_money and all(toks[k][1] in UNITS for k in range(a, b))):
            continue                              # "ek sabun", "do packet": a spelled small count, not the rupees
        if only_mult and not (nxt in CURRENCY or prv in CURRENCY or nxt in MARKERS_POSS):
            continue                              # a bare "sau" is only money when it sits by "rupaye"/"ka"
        score = value / 1e6
        if nxt in CURRENCY or prv in CURRENCY:
            score += 10
        if nxt in {"ka", "ki", "ke", "ki", "cha", "che", "chi"}:
            score += 5  # "250 ka saman"
        if nxt in {"paket", "packet", "kilo", "kg", "litre", "liter", "ltr", "dabba", "bori", "pis", "piece", "pieces"}:
            score -= 8  # "3 packet" is a quantity, not money
        nxt2 = toks[b + 1][1] if b + 1 < len(toks) else ""
        if (nxt in OUT_OF and nxt2 in {"se", "of"}) or nxt == "mese":
            score -= 30  # "500 mein se 300 diye": the money is the 300
        if score > best_score:
            best, best_score, used = value, score, set(range(a, b))
    if best is not None:
        best = round(best, 2)
        if best == int(best):
            best = int(best)
    return best, used


def _keyword_sets(norms):
    s = set(norms)
    # fuzzy: compound words "lelia", "legaia", "dedia"
    joined = " ".join(norms)
    return s, joined


def _extract_name(toks, used):
    norms = [n for _, n in toks]
    skip = (STOP | CURRENCY | PAYMENT_STRONG | GIVE_VERBS | CREDIT_KW | QUESTION | DUE_WORDS
            | TODAY | WHO | TOP | TOTAL | UNDO | LAST | ITEM_HINTS | MARKERS_SUBJ | MARKERS_OBJ | MARKERS_POSS
            | PROMISE_WORDS | REMIND_CORE | REMIND_EXTRA | COLLECT | REDUCE | REDUCE_CUT | INCREASE
            | SETTLE_FULL | SETTLE_HALF | T_YESTERDAY | T_DAYBEFORE | NAV_VERBS | set().union(*NAV_TARGETS.values()))

    def name_like(k):
        o, n = toks[k]
        return (k not in used and n and n not in skip and not (len(n) >= 4 and n.endswith(FUTURE_SUFFIX)) and not _is_number_tok(n)
                and not re.fullmatch(r"\d.*", n) and n != "?")

    # 1) token(s) right before a case marker: "Ramesh ne", "Pappu ko", "Ramesh ka"
    for k, n in enumerate(norms):
        if k > 0 and n in (MARKERS_SUBJ | MARKERS_OBJ | MARKERS_POSS):
            j = k - 1
            parts = []
            while j >= 0 and len(parts) < 3 and (name_like(j) or (parts and norms[j] in HONORIFICS)):
                parts.insert(0, toks[j][0]); j -= 1
            if parts:
                return " ".join(parts), n
    # 2) first contiguous run of name-like tokens
    for k in range(len(toks)):
        if name_like(k):
            parts = [toks[k][0]]
            j = k + 1
            while j < len(toks) and len(parts) < 3 and (name_like(j) or norms[j] in HONORIFICS):
                parts.append(toks[j][0]); j += 1
            return " ".join(parts), None
    return None, None


def _clean_name(name):
    if not name:
        return None
    parts = [p for p in name.split() if norm(p) not in {"ji", "jee"}]
    name = " ".join(parts).strip()
    if not name:
        return None
    if not re.search(r"[ऀ-ॿ]", name):
        name = " ".join(p[:1].upper() + p[1:] for p in name.split())
    return name


def _note(toks, used, name):
    name_norms = {norm(p) for p in (name or "").split()}
    items = []
    for k, (o, n) in enumerate(toks):
        if k in used or n in name_norms:
            continue
        if n in ITEM_HINTS and n not in {"saman", "maal", "mal"}:
            # keep the quantity before an item ("3 packet doodh")
            q = []
            if k >= 2 and re.fullmatch(r"\d+", toks[k - 2][1]) and toks[k - 1][1] in {"paket", "packet", "kilo", "kg", "litre", "liter", "dabba"}:
                q = [toks[k - 2][0], toks[k - 1][0]]
            elif k >= 1 and re.fullmatch(r"\d+", toks[k - 1][1]) and (k - 1) not in used:
                q = [toks[k - 1][0]]
            items.append(" ".join(q + [o]))
    return ", ".join(items) if items else None


def parse(text: str, context: Optional[dict] = None) -> Parsed:
    p = Parsed(transcript=text or "")
    toks = _tokenise(text)
    if not toks:
        return p
    norms = [n for _, n in toks]
    s, joined = _keyword_sets(norms)
    context = context or {}

    # --- confirmation replies ("haan" / "nahi") while a card is open
    has_number = any(_is_number_tok(n) or n.isdigit() for n in norms)
    if context.get("awaiting") == "confirm" and len(norms) <= 4:
        if s & NO and not (s & {"sahi"}) and not has_number:
            p.intent, p.confidence = "no", 0.9
            return p
        if s & YES:
            p.intent, p.confidence = "yes", 0.9
            return p

    # "Sunita ka pura hisaab ho gaya": the whole balance is settled (same as "poora hisaab clear")
    if (s & SETTLE_FULL) and (s & _HISAB) and (s & _DONE) and not any(ch.isdigit() for ch in (text or "")):
        toks = toks + [("clear", norm("clear"))]
        norms = [n for _, n in toks]
        s, joined = _keyword_sets(norms)

    promise_days, promise_idx = _promise(toks)
    if promise_days is None:                      # "500 diye, baaki kal": the rest comes tomorrow
        for k in range(len(norms) - 1):
            if norms[k] in _BAAKI and norms[k + 1] in T_TOMORROW:
                promise_days, promise_idx = 1, {k, k + 1}
                break
    if promise_days is None and s & CREDIT_KW:            # "took 250, he will pay later": a future payment is not a payment now
        for k in range(len(norms) - 1):
            if norms[k] in _WILL and norms[k + 1] in (PAYMENT_STRONG | GIVE_VERBS | _WILL_VERBS):
                promise_idx = set(promise_idx) | {k, k + 1}
    # "hasn't paid, he took 400" / "did not pay": a payment word with "not" in front is not a payment
    _not = {norm("not"), norm("never")}
    for k in range(1, len(norms)):
        if norms[k] in PAYMENT_STRONG and (norms[k - 1] in _not or (k > 1 and norms[k - 2] in _not and norms[k - 1] in {norm("yet"), norm("fully")})):
            promise_idx = set(promise_idx) | {k - 1, k}
        elif norms[k - 1] in _not and (_is_number_tok(norms[k]) or norms[k].isdigit()):
            j = k                                          # "paid 100, not 200": the number after "not" is the wrong one
            while j < len(norms) and (_is_number_tok(norms[j]) or norms[j].isdigit()):
                j += 1
            promise_idx = set(promise_idx) | set(range(k - 1, j))
    amount, used = _parse_amount(toks, skip=promise_idx)
    used = used | promise_idx
    name, marker = _extract_name(toks, used)
    name = _clean_name(name)
    if name and all(norm(w) in _FILLER for w in name.split()):
        name = None                                       # "Make it 300" is not a customer called "Make It"
    # a spoken correction while the card is open: "no, it was 300" / "make it 300" keeps the same customer
    if context.get("awaiting") == "confirm" and context.get("name") and amount is not None and not name:
        p.intent, p.name, p.amount = "entry", context["name"], amount
        p.type = context.get("type") or "credit"
        p.type_defaulted = bool(context.get("type_defaulted"))
        p.signals = ["corrected"]
        p.confidence = 0.85
        return p

    # --- commands and questions
    # "Ramesh ke 50 kaat do" reduces; "250 wali entry kaat do" / "pichli kaat do" still cancel an entry
    cut_amount = (amount is not None and bool(s & REDUCE_CUT) and not (s & LAST)
                  and not ({"entri", "entry"} & s))
    if s & UNDO and not cut_amount and (s & LAST or len(norms) <= 5 or "entri" in s or "entry" in s):
        p.intent, p.confidence = "undo", 0.9
        return p
    # "vasooli dikhao" / "report kholo" / "Ramesh ka khata kholo": open a screen (never an entry)
    if amount is None and s & NAV_VERBS and not (s & (PAYMENT_STRONG | CREDIT_KW - {"khata", "khate"})):
        if name and (s & NAV_CUSTOMER or len(norms) <= 4):
            p.intent, p.name, p.target, p.confidence = "open", name, "customer", 0.85
            return p
        for target, words in NAV_TARGETS.items():
            if s & words:
                p.intent, p.target, p.confidence = "open", target, 0.9
                return p
    forgot = any(norms[k] in _YAAD and k + 1 < len(norms) and norms[k + 1] in _NEG for k in range(len(norms)))
    is_question = (bool(s & QUESTION) or "?" in s) and not forgot   # "kitna yaad nahi" is not a question
    # "aaj kisse paise lene hain" / "kisko yaad dilana hai": who should I collect from?
    if amount is None and (s & (COLLECT | REMIND_CORE)) and (s & WHO or (s & TODAY and s & COLLECT)):
        p.intent, p.confidence = "brief", 0.85
        return p
    # "Ramesh ko yaad dilao" / "remind Ramesh": send the WhatsApp reminder
    # ("kitna yaad nahi" is "I don't remember how much", not a reminder)
    if amount is None and name and (s & REMIND_CORE) and not forgot:
        p.intent, p.name, p.confidence = "remind", name, 0.85
        return p
    if (s & TODAY) and (s & WHO) and amount is None:
        p.intent, p.confidence = "today", 0.85
        return p
    # "kaun kaun ka paisa baaki hai" / "kis kis ka udhaar hai": everyone who owes
    if amount is None and not name and (s & WHO) and (s & DUE_WORDS) and not (s & TOP):
        p.intent, p.confidence = "dues", 0.85
        return p
    if (s & TOP) and amount is None and (s & DUE_WORDS or s & WHO or s & QUESTION):
        p.intent, p.confidence = "top", 0.85
        return p
    if (s & TOTAL) and amount is None and not name:
        p.intent, p.confidence = "total", 0.85
        return p
    if amount is None and name and (is_question or s & DUE_WORDS) and not (s & PAYMENT_STRONG):
        p.intent, p.name, p.confidence = "balance", name, 0.85
        return p
    if amount is None and not name and (s & DUE_WORDS) and (s & TOTAL or is_question):
        p.intent, p.confidence = "total", 0.6
        return p

    # "Ramesh kal dega" / "Ramesh will pay 500 tomorrow" (no new purchase): only the promise date changes
    if promise_days is not None and name:
        words = {n for k, n in enumerate(norms) if k not in promise_idx}
        if not (words & (CREDIT_KW | PAYMENT_STRONG | GIVE_VERBS)) and not (amount is not None and words & _PAST_GIVE):
            p.intent, p.name, p.promise_days, p.confidence = "promise", name, promise_days, 0.8
            return p

    # --- ledger entry (promise words are not part of what was bought or paid)
    s = {n for k, n in enumerate(norms) if k not in promise_idx}
    joined = " ".join(n for k, n in enumerate(norms) if k not in promise_idx)
    credit_hits = s & CREDIT_KW or any(w in joined for w in ("lelia", "legaia", "lekegaia", "udhar"))
    pay_hits = s & PAYMENT_STRONG
    give_hits = s & GIVE_VERBS
    t, defaulted, why = None, False, None
    weak = any(n in REDUCE_WEAK and k + 1 < len(norms) and norms[k + 1] in REDUCE_VERB
               for k, n in enumerate(norms))
    take_off = any(raw.lower() == "off" for raw, _ in toks) and bool(s & {norm("take"), norm("knock")})
    reduce_hits = (s & REDUCE) or weak or (cut_amount and s & REDUCE_CUT) or take_off   # "take 50 off Ramesh"
    if reduce_hits and amount is not None and not (s & {"udhar", "udhari", "udar", "udhaar"}):
        t, why = "payment", "type_reduce"          # "Ramesh ka 50 kam kar do": balance goes down
    elif pay_hits and (not (s & {"udhar", "udhari", "udar", "udhaar"}) or s & CLEAR_WORDS):
        t, why = "payment", "type_paid_word"
    elif any(n in GIVE_VERBS and k + 1 < len(norms) and norms[k + 1] in TO_ME for k, n in enumerate(norms)):
        t, why = "payment", "type_subject_gave"     # "Sunita gave me 500"
    elif norm("gave") in s and norms and norms[0] not in _I_WE and marker not in MARKERS_OBJ and not credit_hits:
        t, why = "payment", "type_subject_gave"     # "Sunita gave 150" (English: the customer is the subject)
    elif marker not in MARKERS_OBJ and (s & RECV_ONE or any(
            n in RECV_PAIR_FIRST and k + 1 < len(norms) and norms[k + 1] in RECV_PAIR_SECOND for k, n in enumerate(norms))):
        t, why = "payment", "type_received"         # "Ramesh ka 300 aa gaya": money came in
    elif s & INCREASE and amount is not None:
        t, why = "credit", "type_increase"
    elif marker in MARKERS_OBJ and (give_hits or credit_hits):
        t, why = "credit", "type_gave_to"           # "Pappu ko doodh diya" -> we gave on credit
    elif credit_hits:
        t, why = "credit", "type_credit_word"
    elif give_hits and marker in MARKERS_SUBJ:
        t, why = "payment", "type_subject_gave"     # "Sunita ne 500 diye" -> she paid
    elif context.get("type"):
        t, why = context["type"], "type_context"
    else:
        t, defaulted, why = "credit", True, "type_default"
    p.signals.append(why)

    # "poora hisaab clear" / "aadha chuka diya": a share of the balance, worked out from the ledger
    if amount is None and t == "payment" and not context.get("awaiting"):
        if s & SETTLE_HALF:
            p.settle = "half"
        elif s & SETTLE_FULL or s & {"clear", "cleared", "chukta", "setled", "setle", "settled"}:
            p.settle = "full"                    # "Pappu cleared his dues" / "hisaab chukta"
        if p.settle:
            p.signals.append("settle_" + p.settle)

    # "kal Ramesh ne 100 diye the": yesterday's entry (a promise is about the future, so not then)
    if promise_days is None:
        if s & T_DAYBEFORE and (s & PAST):
            p.days_ago = 2
        elif s & T_YESTERDAY and s & PAST:
            p.days_ago = 1
        if p.days_ago:
            p.signals.append("dated_past")

    # merge with context from a follow-up question ("Kitne rupaye?")
    if context.get("awaiting") in ("amount", "name"):
        if amount is None and context.get("amount") is not None:
            amount = context["amount"]
        if not name and context.get("name"):
            name = context["name"]
        if context.get("type") and not (pay_hits or credit_hits or give_hits):
            t, defaulted = context["type"], context.get("type_defaulted", False)

    p.name, p.amount, p.type, p.type_defaulted = name, amount, t, defaulted
    p.promise_days = promise_days if t == "credit" else None
    p.note = _note(toks, used, name)
    if amount is not None or name:
        p.intent = "entry"
        conf = 0.4
        if amount is not None:
            conf += 0.3
        if name:
            conf += 0.2
        if not defaulted:
            conf += 0.1
        p.confidence = round(min(conf, 1.0), 2)
        if amount is not None and any(toks[k][1] in UNITS or toks[k][1] in MULT for k in used):
            p.signals.append("amount_words")
    return p


# "aur" / "and" / "आणि" / commas between two complete entries
_MULTI_SEP = re.compile(r"\s+(?:aur|and|then|phir|fir|aani|ani|और|फिर|आणि)\s+|,\s+|;\s*|।\s*", re.IGNORECASE)


def split_multi(text: str, limit: int = 8):
    """Split "Ramesh ne 200 liya aur Sunita ne 500 diye" into one sentence per entry.
    Returns [] unless every piece is a complete entry (a name and an amount), so a
    sentence like "Ramesh ne 250 liya aur kal dega" stays one entry."""
    parts = [x.strip(" ,.;।") for x in _MULTI_SEP.split(text or "")]
    parts = [x for x in parts if x]
    if not (2 <= len(parts) <= limit):
        return []
    for part in parts:
        q = parse(part)
        if q.intent != "entry" or q.amount is None or not q.name:
            return []
    return parts


def describe(text: str):
    """Debug helper."""
    return parse(text).dict() | {"latin": transliterate(text)}
