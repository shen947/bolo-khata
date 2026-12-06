"""The customer's own statement page, opened from the WhatsApp reminder.

Server-rendered HTML with no JavaScript, so it works on any phone browser and fits
the strict CSP. Every value from the ledger goes through html.escape. The UPI link
and its QR only appear when the shop has set a UPI ID in Settings."""
import io
from datetime import date, datetime
from html import escape
from urllib.parse import quote

import segno

from .replies import inr

HEADERS = {"X-Robots-Tag": "noindex, nofollow", "Cache-Control": "no-store"}

T = {
    "title": {"hi": "आपका हिसाब", "mr": "तुमचा हिशोब", "en": "Your statement"},
    "due": {"hi": "बाकी", "mr": "बाकी", "en": "Amount due"},
    "clear": {"hi": "कुछ बाकी नहीं। धन्यवाद!", "mr": "काही बाकी नाही. धन्यवाद!", "en": "Nothing due. Thank you."},
    "advance": {"hi": "आपका एडवांस जमा", "mr": "तुमचे आगाऊ जमा", "en": "Your advance"},
    "pay": {"hi": "UPI से {amt} भुगतान करें", "mr": "UPI ने {amt} भरा", "en": "Pay {amt} by UPI"},
    "scan": {"hi": "या किसी भी UPI ऐप से यह QR स्कैन करें", "mr": "किंवा कोणत्याही UPI अॅपने हा QR स्कॅन करा", "en": "Or scan this QR with any UPI app"},
    "upi_id": {"hi": "UPI ID", "mr": "UPI ID", "en": "UPI ID"},
    "promise": {"hi": "आपने {when} तक देने को कहा था", "mr": "तुम्ही {when} पर्यंत देणार होता", "en": "You said you would pay by {when}"},
    "history": {"hi": "लेन-देन", "mr": "व्यवहार", "en": "Transactions"},
    "credit": {"hi": "उधार", "mr": "उधार", "en": "Credit"},
    "payment": {"hi": "जमा", "mr": "जमा", "en": "Paid"},
    "balance": {"hi": "बाकी", "mr": "बाकी", "en": "Balance"},
    "updated": {"hi": "{d} तक का हिसाब", "mr": "{d} पर्यंतचा हिशोब", "en": "As of {d}"},
    "foot": {"hi": "{shop} का हिसाब, बोलो खाता से। कोई गलती लगे तो दुकान पर बताइए।",
             "mr": "{shop} चा हिशोब, बोलो खाता वरून. काही चूक वाटल्यास दुकानात सांगा.",
             "en": "Kept by {shop} with Bolo Khata. If something looks wrong, tell the shop."},
    "after_pay": {"hi": "भुगतान के बाद दुकान पर बता दीजिए, हिसाब अपडेट हो जाएगा।",
                  "mr": "पेमेंट नंतर दुकानात सांगा, हिशोब अपडेट होईल.",
                  "en": "After paying, let the shop know and they will update your account."},
    "gone": {"hi": "यह लिंक अब काम नहीं करता। दुकान से नया लिंक माँगिए।", "mr": "हा लिंक आता चालत नाही. दुकानाकडून नवीन लिंक मागा.",
             "en": "This link no longer works. Ask the shop for a new one."},
}
MONTHS = {"hi": ["जन", "फ़र", "मार्च", "अप्रै", "मई", "जून", "जुल", "अग", "सित", "अक्टू", "नव", "दिस"],
          "mr": ["जाने", "फेब्रु", "मार्च", "एप्रि", "मे", "जून", "जुलै", "ऑग", "सप्टें", "ऑक्टो", "नोव्हें", "डिसें"],
          "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]}


def t(k, lang, **kw):
    return T[k][lang].format(**kw)


def _d(iso, lang):
    d = date.fromisoformat(iso[:10])
    return f"{d.day} {MONTHS[lang][d.month - 1]} {d.year}"


def upi_link(vpa, shop, amount):
    am = f"{amount:.2f}".rstrip("0").rstrip(".")
    return (f"upi://pay?pa={quote(vpa, safe='')}&pn={quote(shop, safe='')}&am={am}&cu=INR"
            f"&tn={quote('Bolo Khata dues', safe='')}")


def qr_svg(data):
    q = segno.make(data, error="m")
    buf = io.BytesIO()
    q.save(buf, kind="svg", xmldecl=False, svgns=True, nl=False, border=2, scale=1, omitsize=True,
           dark="#1c1917", svgclass="qr", lineclass=None)
    return buf.getvalue().decode()


def _page(lang, body):
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow">
<title>{t('title', lang)}</title><link rel="stylesheet" href="/static/statement.css"></head>
<body><main class="st">{body}</main></body></html>"""


def not_found(lang="hi"):
    return _page(lang, f'<p class="gone">{t("gone", lang)}</p>')


def render(c, entries, shop, vpa, lang):
    bal = c["balance"]
    head = f"""<header class="st-head"><div class="st-shop">{escape(shop)}</div>
      <div class="st-who">{escape(c['name'])}</div></header>"""
    if bal > 0:
        amount = f"""<section class="st-amt"><div class="lbl">{t('due', lang)}</div>
          <div class="big">₹{inr(bal)}</div>"""
        if c.get("promise_date"):
            amount += f'<div class="promise">{t("promise", lang, when=_d(c["promise_date"], lang))}</div>'
        amount += "</section>"
    elif bal < 0:
        amount = f'<section class="st-amt"><div class="lbl">{t("advance", lang)}</div><div class="big ok">₹{inr(-bal)}</div></section>'
    else:
        amount = f'<section class="st-amt"><div class="big ok">{t("clear", lang)}</div></section>'
    pay = ""
    if vpa and bal > 0:
        link = upi_link(vpa, shop, bal)
        pay = f"""<section class="st-pay">
          <a class="pay" href="{escape(link)}">{t('pay', lang, amt='₹' + inr(bal))}</a>
          <div class="qrwrap">{qr_svg(link)}</div>
          <p class="hint">{t('scan', lang)}</p>
          <p class="vpa">{t('upi_id', lang)}: <b>{escape(vpa)}</b></p>
          <p class="hint">{t('after_pay', lang)}</p></section>"""
    rows = "".join(
        f"""<li class="{'x' if e['status'] != 'active' else ''}"><span class="d">{_d(e['created_at'], lang)}</span>
          <span class="w">{t(e['type'], lang)}{(', ' + escape(e['note'])) if e.get('note') else ''}</span>
          <span class="a {e['type']}">{'+' if e['type'] == 'credit' else '−'}₹{inr(e['amount'])}</span>
          <span class="r">₹{inr(e['running'])}</span></li>"""
        for e in entries if e["status"] == "active")
    hist = f"""<section class="st-hist"><h2>{t('history', lang)}</h2>
      <div class="cols"><span></span><span></span><span></span><span>{t('balance', lang)}</span></div>
      <ul>{rows}</ul></section>""" if rows else ""
    foot = f"""<footer class="st-foot"><p>{t('updated', lang, d=_d(datetime.now().date().isoformat(), lang))}</p>
      <p>{t('foot', lang, shop=escape(shop))}</p></footer>"""
    return _page(lang, head + amount + pay + hist + foot)
