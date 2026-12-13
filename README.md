# Bolo Khata (बोलो खाता)

[![CI](https://github.com/shen947/bolo-khata/actions/workflows/ci.yml/badge.svg)](https://github.com/shen947/bolo-khata/actions/workflows/ci.yml)

**A voice-first udhaar (credit) ledger for India's kirana shops.**
The shop owner taps one button and says *"Ramesh ne 250 ka saman liya"*. The app hears the name, the amount and whether it was credit or a payment, reads it back (*"Ramesh, 250 rupaye udhaar. Sahi hai?"*) and saves it. No forms, no typing, no reading.

Built for the Scaler × Wispr Flow hackathon *India Runs on Voice*. Track: **Livelihoods and small business**.

## For reviewers: the 60-second version

| | |
|---|---|
| **User** | Kirana / general-store owners who keep udhaar (credit) in a paper notebook: busy counter, one hand free, often slow to read and type. |
| **Real-user evidence** | My father's shop (Anand General Store): about 100 customers a day, 60–65% on udhaar or advance. One notebook entry takes him 1–2 minutes; with Bolo Khata, a few seconds. He used it on his own at the counter. One shop, his own estimates. |
| **Market** | ~13M kiranas, ~1.4M digitised; kiranas carry ~91% of grocery; 958M internet users, 57% rural, 44% already use voice/AI features (sources in the deck). |
| **Why voice, why switch** | Ledger apps (Khatabook, OkCredit) still need a form per entry. Here one spoken sentence becomes the entry, read back and saved in 5 s. Then one tap sends a WhatsApp reminder with a UPI statement link. |
| **Technical depth** (built by us, not a wrapper) | A rules parser for real shop speech in Hindi, Marathi, English and mixes: spoken numbers (*dhai sau*, *1.5k*), two entries in one sentence, corrections (*50 kam kar do*, *take 50 off*), settle-ups from the ledger (*poora hisaab clear*), promises (*kal dega*), voice navigation (*vasooli dikhao*), and a "How it understood you" panel for every entry. **Gemini is optional and only a safety net:** it is asked only about sentences the rules can't read, and the rules keep the final say on money direction, dates and settle-ups. |
| **Cost** | ₹0 to run a shop: browser speech, our own rules, WhatsApp and UPI deep links. No paid API is required. |
| **Quality** | 358 backend tests (incl. 100 counter sentences written to break it, 41 English sentences), 42 end-to-end browser flows, 4,000 fuzzed sentences without a crash, WCAG checks (axe: 0 violations), CI on every change. |
| **Risks we know** | Mishearing (read-back + 5 s to say no + voice undo), big apps adding a mic (our edge is shop speech, not the mic), habit (free core, nothing to type), noise (best of several readings; typing gives the same result), data (PIN, private links, no money held). **Not known yet:** accuracy on live counter noise, trust after a week, how many customers pay from the link. |
| **Try it** | Live: https://bolo-khata-lucv.onrender.com (free plan; first load can take ~30 s). Say or type: *Ramesh Patil ne 250 ka saman liya, kal dega* · *Ramesh Patil ka 50 kam kar do* · *Mohan Lal ne poora hisaab clear kar diya* · *vasooli dikhao* · *Sunita took 200 and Mohan paid 150*. |
| **Watch** | 60-second launch video (a recording, separate from the live demo): https://drive.google.com/file/d/1WZqULQn2dxvKkSxSnJ2WQqoT_6iksasq/view |

![Bolo Khata on a laptop](docs/laptop.png)

| Speak | Confirm | Collect | The customer's statement (from WhatsApp) |
|---|---|---|---|
| ![Home](docs/home.png) | ![Confirm](docs/confirm.png) | ![Collect](docs/collect.png) | ![Statement with UPI QR](docs/statement.png) |

## Why this exists

My father runs a retail store. Every day customers pick up atta, oil or milk and say *"shaam ko de dunga"*. He's serving three other people, so the entry goes into a notebook later, half-written, or not at all. A month later nobody agrees on the balance and the money is written off.

Khata apps exist, but they're built around forms: pick a customer, type an amount, choose credit or debit, then save. That's too many steps at a busy counter, and too hard for owners who aren't comfortable typing. **Speaking one sentence takes three seconds and needs no free hands.** Here, voice is the only way the entry gets made at the moment the udhaar happens, not a feature added on top.

## The loop: record, remind, get paid

1. **Record by voice.** *"Ramesh ne 250 ka saman liya, kal dega"* becomes a credit entry with a promise date, read back and saved in five seconds.
2. **Remind in one tap.** The **Collect** screen lists who to chase today (broken promises, promises due today, money owed for 30+ days), each with a WhatsApp button. Or just say *"Ramesh ko yaad dilao"*.
3. **Get paid.** The WhatsApp message carries a link to the customer's own **statement page**: their balance, every entry with a running balance, and, once you add your UPI ID in Settings, a **Pay by UPI** button and a **QR code** for GPay, PhonePe, Paytm or BHIM. Every reminder is logged, so you can see who was reminded and when.
4. **See how it's going.** **Reports** shows credit given vs collected each week, your collection rate, how old the money owed is, and the largest dues.

## What you can say

| Say | What happens |
|---|---|
| `Ramesh ne 250 ka saman liya` / `रमेश ने 250 का सामान लिया` | Credit entry → spoken read-back → auto-saves in 5 s unless you say "nahi" |
| `Ramesh ne 500 ka saman liya, kal dega` / `...will pay tomorrow` | Credit entry **plus a promise date**. It shows on the home screen as *Promised payments* and goes *Overdue* if the day passes |
| `Ramesh kal dega` | Sets or moves Ramesh's promise date without a new entry |
| `Sunita ne 500 jama kiye` / `Sunita paid 500` | Payment entry |
| `Pappu ko 3 packet doodh diya 90 rupaye` | ₹90 credit; "3 packet doodh" kept as the note (quantity ≠ amount) |
| `Mohan ne dhai sau ka atta liya` | Number words work: dhai sau = 250, saade teen sau = 350, do hazaar paanch sau = 2500 |
| `रमेशने 300 रुपयांचे सामान घेतले` | Marathi, with glued case markers split correctly |
| `Ramesh ka kitna baaki hai?` | Speaks the balance |
| `Aaj kis kis ka udhaar hai?` | Who took credit today, with totals |
| `Sabse zyada kiska baaki hai?` | Top 5 balances |
| `Kul kitna baaki hai?` | Total pending across all customers |
| `Ramesh ne 200 liya aur Sunita ne 500 jama kiye` | **Two entries from one sentence**, shown on one card, confirmed once (up to 8) |
| `Ramesh ko yaad dilao` / `Remind Ramesh` / `रमेशला आठवण करा` | Gets the WhatsApp reminder ready with his exact balance (and his broken promise, if any): one tap to send |
| `Aaj kisse paise lene hain?` / `Who should I remind today?` | **Today's collection list**: broken promises first, then promises due today, then money owed for 30+ days |
| `Pichli entry cancel karo` | Cancels the last entry (kept in the audit trail) |
| `haan` / `nahi` | Confirms or rejects the card on screen |

**Built for real counters:**
- **Missing piece? It asks only for that.** *"Ramesh ne saman liya"* gets back *"Ramesh, kitne rupaye?"* and it listens again hands-free.
- **Two Rameshes?** It shows both as big buttons and asks *"Kaun se Ramesh?"*
- **Devanagari ⇄ Latin matching.** "मोहन" finds the customer saved as "Mohan Lal".
- **Unclear credit or payment?** It defaults to udhaar and *says so*. One tap switches it.
- **Misheard words are cross-checked.** Chrome offers up to three readings of what it heard; the server keeps the first unless another is clearly more complete (a known customer, an amount), so "rame shne do sau" becomes *Ramesh ne do sau*.
- **The ledger learns nicknames.** When a "new customer" card shows *Is this an existing customer?* and you tap Ramesh Patil, the spoken name is saved as his nickname, so it matches next time. Nicknames can also be added by hand.
- **Fix duplicates.** Rename a customer, or merge a duplicate account (made by a misheard name) into the right one. Every entry moves, the old name becomes a nickname, and the audit trail records it.
- **How old is the money?** The home screen shows what is owed by age (up to 7 days, 8–30, 31–60, over 60), counting payments against the oldest credit first, and says how much has been stuck for over a month.
- **Mistakes:** 30-second undo toast, voice undo, and per-entry cancel. Nothing is ever hard-deleted; every change is in `/api/audit`.
- **Weak internet:** the app shell is cached (PWA). Entries spoken or typed offline are queued on the phone and processed when the network returns. Ledger data itself is never cached on the device.
- **Promises are tracked, not forgotten.** *"Kal dega"*, *"parso"*, *"shaam tak"*, *"do din mein"*, *"agle hafte"* become a date. The home screen lists who promised what, and the WhatsApp reminder for an overdue promise says *"you had said you would pay by 27 Nov"*. A full payment clears the promise.
- **WhatsApp reminder** in one tap, with the exact balance, in the shop's language.
- **Three languages:** Hindi, Marathi, English (UI, speech recognition and spoken replies).
- **PIN lock** (optional, Settings): once set, nobody else on the shop Wi-Fi can open the ledger. 5 wrong tries lock it.
- **Type if you prefer.** A *New entry* form (gave credit / got payment, customer, amount, items, promise date) sits beside the mic, and each customer page has one-tap *Gave credit* / *Got payment* buttons. Any dictation keyboard, including Wispr Flow, works in the text box.
- **A real ledger per customer:** date, details, credit, paid and running balance, with per-entry cancel; phone number, promise date, statement link (copy, open, or reset to kill the old link), nicknames, rename and merge.
- **Reminder tone:** polite or firm, chosen in Settings; you always see the message in WhatsApp before it goes.
- **Your data is yours:** download the whole ledger as CSV (opens in Excel), or a full **backup** (one SQLite file, taken safely while the app runs; login sessions are removed from it) from Settings.
- **Starts empty when you want it to.** A first-run welcome explains the three steps, and *Clear samples and start my shop* removes the demo ledger in two taps without touching anything you entered.

## Run it

```bash
docker compose up
```

Open **http://localhost:8000** in **Chrome** (desktop or Android) and allow the microphone. No `.env` and no API keys needed. It starts with 10 demo customers (clear them any time from the home screen or Settings).

> Speech recognition uses the browser's Web Speech API (`hi-IN`, `mr-IN`, `en-IN`). Chrome supports it fully on desktop and Android; Safari (macOS and iOS 14.5+) has partial support that I have not tested; Firefox does not support it. On a browser with none, the app records a short clip and sends it to a speech-to-text provider **if you set `STT_API_KEY`** (any OpenAI-compatible `/audio/transcriptions` endpoint, e.g. OpenAI, Groq or a self-hosted Whisper). With no key, the text box under the mic always works and everything else is identical. In Chrome the browser sends your audio to Google for recognition; in Safari, to Apple.

### Deploy a live copy (HTTPS)
Chrome's microphone needs HTTPS, so a hosted copy is the easiest way to try the voice features. [One-click deploy on Render](https://render.com/deploy?repo=https://github.com/shen947/bolo-khata) reads `render.yaml` (free plan, `COOKIE_SECURE=true`, which also makes statement links in reminders start with `https://`). On the free plan the database lives on the container's disk and resets when the service restarts or redeploys, which is fine for a demo and not for real records. Put the shop's UPI ID in the `UPI_ID` environment variable there, so the pay button survives restarts. Set `PUBLIC_URL` if customers should reach the statement pages at a different address than the one you use.

### Without Docker
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Tests
```bash
cd backend && pip install -r requirements-dev.txt && pytest
```
159 tests cover Hindi, Hinglish, Marathi and English sentences, number words, quantity-vs-amount, promise dates, follow-up questions, ambiguous names, voice undo, the full API flow, the speech-to-text fallback, several entries in one sentence, best-of-N speech readings, voice reminders, the collection list, money age, nicknames, merging, backups, UPI settings, statement links and their reset, the collection queue and reminder log, reports and running balances, and security: PIN lock and brute-force lockout, hashed PIN and sessions, CSRF and origin checks, input limits, CSV formula injection, rate limits, headers, and LLM output validation.

**Parser accuracy** is measured, not claimed: `backend/tests/phrases.py` holds 73 counter sentences across Hindi, Hinglish, Marathi and English (entries, balances, shop-level questions, undo, promises). The first 58 were used to find bugs (89.7% before the fixes, 100% after); the next 15 were written afterwards and never tuned against and also pass. CI fails if accuracy drops below 92%, so a parser change can't quietly make it worse. This is a regression set written by the author, not a benchmark of real shop audio; measuring on real recordings is the first pilot task.

A browser run (`e2e/browser_flows.py`, 31 checks in real Chrome: typed and multi entries, auto-save, undo, swap, ambiguous names, voice queries, reminders, the manual form, the customer ledger, Back discarding a card, filters, the Collect log, the statement page with its QR, reports, settings and PIN lock, then a switch to Marathi) passes with no console errors. A layout check finds no screen wider than the viewport in Hindi, Marathi or English at any width from 320px to 1920px.

CI runs the tests, **bandit** (static security analysis), **pip-audit** (known CVEs in dependencies) and a `docker compose up` smoke test on every push.

## Security and privacy

Full threat model in **[SECURITY.md](SECURITY.md)**. In short:

- **Optional PIN lock.** PBKDF2-SHA256 hashed PIN, 256-bit session tokens stored only as hashes, `HttpOnly; SameSite=Strict` cookies, brute-force lockout.
- **Strict Content-Security-Policy.** No inline scripts or styles, no third-party origins (the font is self-hosted), `frame-ancestors 'none'`, plus `nosniff`, `no-referrer` and a Permissions-Policy that allows only the microphone.
- **CSRF and abuse protection.** Writes must be JSON and same-origin, per-IP rate limits, a 16 KB body cap, and length or format limits on every field. Control and bidi characters are stripped.
- **Hardened container.** Non-root user, read-only filesystem, all capabilities dropped, `no-new-privileges`, memory and PID limits. API docs are off by default.
- **Privacy.** Audio is never recorded or stored. Data stays in one SQLite file on the shop's own machine. Entries are never hard-deleted, and every change is audited. The optional LLM only ever sees the sentence text, and its output is validated like any other untrusted input.

## Configuration (all optional)

See [`.env.example`](.env.example).

| Variable | Default | What it does |
|---|---|---|
| `SHOP_NAME` | Singh General Store | Header and WhatsApp reminder text |
| `DEFAULT_LANG` | `hi` | `hi`, `mr` or `en` |
| `SEED_DEMO` | `true` | Load 10 demo customers on first start |
| `LLM_API_KEY` | *(empty)* | Optional. Adds an LLM parser for unusual sentences; falls back to rules on any error |
| `LLM_BASE_URL` | OpenAI | Any OpenAI-compatible endpoint (Groq, OpenRouter, Sarvam, local Ollama…) |
| `LLM_MODEL` | `gpt-4o-mini` | Model name |
| `STORE_TRANSCRIPTS` | `true` | Keep the recognised sentence with each entry (audio is never stored) |
| `COOKIE_SECURE` | `false` | Set `true` behind HTTPS (Secure cookies + HSTS) |
| `TRUST_PROXY` | `false` | Trust `X-Forwarded-*` from your own reverse proxy |
| `RATE_LIMIT_PER_MIN` | `240` | API requests per minute per IP |
| `ENABLE_API_DOCS` | `false` | Interactive docs at `/docs` |
| `SESSION_DAYS` | `30` | How long a device stays unlocked after entering the PIN |
| `UPI_ID` | *(empty)* | Shop's UPI ID for statement pay buttons when none is saved in Settings (use it on hosts that wipe the disk) |
| `PUBLIC_URL` | *(empty)* | Address customers use for statement links (e.g. `https://khata.example.in`); default is the address the request came in on |
| `STATEMENT_LIMIT_PER_MIN` | `60` | Statement page views per minute per IP |
| `STT_API_KEY` | *(empty)* | Optional. Turns on the speech-to-text fallback for browsers without built-in recognition |
| `STT_BASE_URL` | OpenAI | Any OpenAI-compatible `/audio/transcriptions` endpoint (Groq, self-hosted Whisper…) |
| `STT_MODEL` | `whisper-1` | Model name (e.g. `whisper-large-v3-turbo` on Groq) |
| `STT_LIMIT_PER_MIN` | `20` | Transcription requests per minute per IP (it costs money, so it is capped separately) |
| `STT_MAX_BYTES` | `700000` | Largest audio clip accepted (about 25 s) |

## How it works

```
 Chrome (PWA)                                   FastAPI                       SQLite
 ┌──────────────────────────┐   text + lang    ┌─────────────────────────┐   ┌──────────┐
 │ 🎙 Web Speech API         │ ───────────────▶ │ /api/interpret           │   │customers │
 │   hi-IN / mr-IN / en-IN   │                  │  rules parser (default)  │◀─▶│entries   │
 │ confirm card + 5s timer   │ ◀─────────────── │  optional LLM parser     │   │audit     │
 │ 🔊 speechSynthesis replies│  kind + reply    │  fuzzy name matcher      │   └──────────┘
 │ offline queue (local)     │                  │ /api/entries, /customers │
 └──────────────────────────┘                  └─────────────────────────┘
```

- **`backend/app/parser.py`**: a rules parser for one counter sentence. It transliterates Devanagari to a phonetic key, so a keyword list written once matches उधार, udhaar and udhar. It finds the amount (digits, Hindi/Marathi/English number words, dedh/dhai/saade/sava), the name (by case markers ne/ko/ka/la/चे, including Marathi glued suffixes), credit vs payment (with "X ko diya" vs "X ne diye" handled correctly), notes, and query intents.
- **`backend/app/lang.py`**: Devanagari → Latin transliteration with schwa deletion, plus the phonetic normaliser used for matching.
- **`backend/app/db.py`**: the ledger, balances, fuzzy customer matching (exact / ambiguous / new) and the audit trail.
- **`backend/app/replies.py`**: one-line spoken replies in Hindi, Marathi and English.
- **`backend/app/security.py`**: PIN and sessions, lockout, rate limit, CSRF/origin checks and security headers.
- **Works with any dictation keyboard**, including Wispr Flow: dictate into the text box under the mic and press Send; it goes through exactly the same parser.
- **`frontend/`**: plain HTML/CSS/JS with no build step and no third-party requests. Includes the service worker (app shell only) and the self-hosted Rozha One and Hind fonts (OFL, Indian Type Foundry).

### API
| Method | Path | |
|---|---|---|
| POST | `/api/interpret` | `{text, lang, context?, alternatives?}` → `confirm` / `multi` / `sequence` / `clarify` / `choose` / `promise` / `remind` / `brief` / `answer` / `undone` / `unknown` |
| POST | `/api/transcribe?lang=` | Audio clip → text. Only when `STT_API_KEY` is set (otherwise 501) |
| POST | `/api/demo/clear` | Remove the sample ledger (never touches real entries) |
| POST | `/api/entries` | Save an entry (`customer_id` or `name`, `amount`, `type`) |
| POST | `/api/entries/batch` | Save up to 8 entries confirmed together |
| POST | `/api/customers/{id}/alias` | Teach a nickname |
| POST | `/api/customers/{id}/merge` | Fold a duplicate into `{into}` |
| GET | `/api/backup` | Whole ledger as an SQLite file |
| GET | `/api/collect?lang=` | Who to collect from, most urgent first, each with a ready WhatsApp link and last-reminded time |
| POST | `/api/customers/{id}/reminded` | Log a reminder (`whatsapp`, `call`, `sms`, `in_person`) |
| POST | `/api/customers/{id}/share/reset` | New statement link; the old one stops working |
| GET | `/api/reports` | 8 weeks of credit vs collected, last 30 days, collection rate, money age, top dues |
| GET | `/s/{token}` | The customer's own statement page (public, read-only, unguessable link, rate-limited, `noindex`) |
| POST | `/api/entries/{id}/cancel` | Cancel (soft) |
| GET | `/api/summary` | Today's credit and collections, total pending, recent entries |
| GET | `/api/customers` · `/api/customers/{id}` | Balances, history, WhatsApp reminder link |
| PATCH | `/api/customers/{id}` | Save a phone number or a promise date (`""` clears it) |
| GET | `/api/audit` | Every change, ever |
| GET/PATCH | `/api/settings` | Shop name, UPI ID, reminder tone, PIN status |
| POST | `/api/auth/login` · `/logout` · `/pin` | Unlock, lock, set/change/remove PIN |
| GET | `/api/export.csv` | Whole ledger as CSV |

## Dependencies and their risks

| Dependency | Used for | Cost | Risk and mitigation |
|---|---|---|---|
| Chrome Web Speech API | Speech-to-text (default) | Free | Chrome works fully; Safari partially (untested by me); Firefox not at all; needs internet; the browser vendor hears the audio. Fallbacks: the text box always works, and the optional server-side STT (below) covers browsers with no support |
| Optional STT provider (`STT_API_KEY`) | Speech-to-text in any browser | OpenAI whisper-1 is $0.006/min; Groq Whisper turbo is $0.04/hour (billed 10 s minimum per request, so ~$0.11 per 1,000 entries). Check current prices | Off by default; audio is forwarded, never stored; capped at 20 clips/min/IP and 700 KB each. If the provider is down the app returns an empty result and the user types instead |
| Browser speechSynthesis | Spoken replies | Free | Marathi voices are missing on some phones; falls back to the Hindi voice |
| Optional LLM | Odd sentences | ~₹0.01 per entry with a small model | Off by default; rules parser is the fallback |
| WhatsApp `wa.me` links | Reminders | Free | Owner presses send; no WhatsApp Business API needed |
| UPI deep links + QR (`segno`, BSD) | Customer pays from the statement page | Free, no payment gateway | Money goes straight to the shop's own UPI ID; the shop records the payment (no automatic reconciliation without a gateway) |

## Roadmap
- Pilot at my father's store and 10 nearby shops: measure the share of udhaar captured vs the notebook, seconds per entry, and recovery of 30+ day dues.
- Android wrapper with on-device STT for no-network shops.
- Promise reminders pushed to the owner each morning (today the collection list is one tap or one sentence away).
- Payment gateway (UPI collect with webhooks) so a payment from the statement page records itself.
- Scheduled morning reminder to the owner with the day's collection list.
- Measure the parser on real shop recordings, not only on author-written sentences.

## License
MIT
