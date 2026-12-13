# Changelog

## 2.2.4 (13 Dec)
- The mic keeps listening through short pauses and ends 2 seconds after the last word, on a tap, or after 15 seconds (it used to stop at the first pause). Tapping the mic again finishes the entry and keeps what was heard. Android Chrome keeps one-shot listening.
- Spoken replies pick the most natural voice on the device (Natural/Neural/Premium voices, then Google voices).
- English as the recogniser writes it: "he'll pay tomorrow" and "he will pay on Friday/later" next to a purchase are credit with a promise, never a payment; weekdays are promise dates; "hasn't paid" / "did not pay" is not a payment; "paid 100, not 200" keeps 100.
- Corrections while the card is open ("no, it was 300", "make it 300", "change it to 300") keep the same customer; filler words are never saved as a new customer.

## 2.2.3 (2026-12-13): a second off-script batch before Round 1
- "Raju bhai ka 60 cut karo" added ₹60 udhaar; "cut" now takes it off, like "kaat do".
- "Anita didi ko 75 rupaye ki chocolate di, kal degi" saved only a promise and lost the ₹75; now ₹75 udhaar with the promise.
- "Ramesh ne 500 diye, baaki kal" dated the payment yesterday; "baaki kal" is the rest tomorrow, not the past.
- "Sunita ka pura hisaab ho gaya" was a balance question; now a full settle-up (waits for a tap).
- "Sunita 15 tarikh ko degi" read ₹15 from a customer "Tarikh"; a date is not money.
- Names no longer swallow "agle", "give", "haan sahi" ("Mohan Agle", "Give Mohan", "Haan Sahi").
- English, as a Bengaluru jury would say it: "Sunita gave 150" was udhaar (now a payment); "Take 50 off Ramesh" was ₹50 udhaar to a customer "Take" (now −₹50 for Ramesh); "Put 80 on Sunita's tab" made a customer "Sunita Tab"; "How much is pending in total" asked for a customer "In"; "Show collections" opened a customer "Collections" (now the Collect screen); "paid everything she owed" now settles in full. 41 English sentences checked; multi-entry with "and" works.
- 18 tests; 358 backend tests; 4,000 fuzzed sentences, no crash.

## 2.2.2 (2026-12-13): AI only as a safety net
- The rules parser reads every sentence first. The optional AI (any OpenAI-compatible endpoint; Gemini via `LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai`, `LLM_MODEL=gemini-3.5-flash-lite`) is asked only when the rules could not read a sentence, or found an entry with no amount. Before, with a key set, the AI read first and could turn a clear payment into a credit; now the rules keep the say on money direction, dates, settle-ups and "kam kar do".
- Without a key nothing changes: ₹0, no network call.
- Optional `LLM_REASONING_EFFORT` (e.g. `low`) for Gemini 3 models; a JSON reply wrapped in a code fence is read.
- Off-script amounts found while testing (the rules read them confidently, so the AI was never asked): "likh do, 780" read ₹782 and "badha do 90 se" ₹92 ("do" the helper verb counted as 2); "ek sabun liya" read ₹1 (now asks for the amount); English "one fifty" read ₹51 (now ₹150); "four hundred and twenty" read ₹400 (now ₹420); "paisa aaya, kitna yaad nahi" was a reminder request (now a payment that asks how much). 18 tests.
- 10 tests: AI not called for sentences the rules read (entries, corrections, settle-ups, navigation, questions); AI used and checked when they can't; AI down → rules; request/response round trip against a local OpenAI-compatible stand-in; unreachable AI fails in under 3 s. 321 backend tests, 42/42 browser flows.

## 2.2.1 polish (2026-12-12, evening)
Unslop audit (unslop by @heydamir, CC BY 4.0) on every screen. The app was mostly clean: no hue gradients, no uppercase tracked labels, no emoji in the interface, and the only looping motion is the mic ripple while it really listens. Fixed the few signs it found:
- The mic buttons' red glow shadow is now a soft neutral shadow (the pale ring around the mic stays).
- Amounts, KPI figures and the logo use weight 600 instead of 700; size carries the hierarchy.
- Negative letter spacing only on the page title, not on small headings.
- The "saved" tick appears without an overshoot bounce.
- No exclamation marks: "किसी का कुछ बाकी नहीं।" and "नमस्ते, बोलो खाता में…".
- One icon size off the 4px grid (26 → 24px).
- Astryx design-spec check (Meta's design system docs, used as a rubric only; the app keeps its own stack): inputs are 16px and their borders reach 3.3–3.6:1; status is never colour alone (badges say उधार/जमा/वादा टूटा, amounts carry + or −). Fixed: cards and KPI tiles use one edge (border, no shadow); ledger badges 11px → 12px.
- Service worker cache v14. Kept on purpose: 🙏 in the WhatsApp reminder text, which the customer reads.

## 2.2.1 (2026-12-12)

A full review of the app before the finale: 100 new counter sentences (60 used to find bugs, 40 written afterwards), 4,000 random sentences against the API, an accessibility scan of every screen, and an injection test.

- **Money received is a payment**: "Ramesh ka 300 aa gaya", "Ramesh se 300 mil gaye", "Gita ka 80 aaya", "गीता का 80 आया" and "got 65 from Gita" were saved as credit.
- "Sunita gave me 500" is a payment (was credit). "Gita ne 80 lautaye" and Marathi "भरले" are payments.
- **Amounts**: "1.5 hazaar" is 1,500 (was 6,000); "2k" / "2.5k"; "sava sau" is 125; "500 mein se 300 diye" is 300 (was 500).
- **"Yaad dila do" / "kam kar do"**: "do" is "give", not the number 2 (a reminder was being saved as a ₹2 credit).
- "Saara udhaar chuka diya", "pura udhaar clear", "Pappu cleared his dues" are full settle-ups (wait for a tap).
- "Ramesh kal tak de dega" is a promise. "Sunita's balance", "Pappu's account" find the right name.
- Small phones (320px): the logo link and the New entry button now have names for screen readers.
- **Accessibility review**: a key press or touch on the confirm card stops the 5-second auto-save (WCAG 2.2.1, nobody is rushed); keyboard focus stays inside the open card; icon buttons, WhatsApp and cancel buttons are 44px, the language switch 40px, the "Fix name" toggle 44px tall.
- **Move around by voice**: "vasooli dikhao", "report kholo", "grahak dikhao", "open settings", "Ramesh ka khata kholo" (opens his page and says his balance). These used to be read as a new customer called "Report Kholo" with no amount.
- **Wording review**: "parser" is gone from the Hindi and Marathi panel ("ऐप के अपने नियम"); "उधार या जमा" replaces "किस तरफ़"; the half-payment line reads naturally aloud.
- 298 backend tests (100 new in `test_review_battery.py`); 42 browser flows; 311 backend tests after navigation; no crashes in 4,000 fuzzed sentences; no HTML injection on any screen or the statement page; no known vulnerable dependencies.

## 2.2.0 (2026-12-12)

Found by saying things nobody scripted. Every fix below has a test.

- **"Ramesh ka 50 kam kar do" now takes 50 off.** It used to be saved as 50 more credit, at high confidence, and auto-saved. "ghatao", "minus", "reduce" and "50 kaat do" work the same way; "badhao" / "jodo" add. With an LLM key set, the rules still decide the direction for these words.
- **"Ramesh ke 50 kaat do" no longer cancels the last entry.** "kaat" with an amount reduces the balance; "pichli entry kaat do" still undoes.
- **"Kaun kaun ka paisa baaki hai"**: a new question that lists everyone who owes, highest first, with the total.
- **Settle-ups from the ledger**: "Mohan ne poora hisaab clear kar diya" (or "sab chuka diya", "paid in full") fills in Mohan's whole balance; "aadha chuka diya" / "paid half" fills in half. Because the app worked the amount out, the card waits for a yes or a tap and never auto-saves. Unknown names and two-Mohan cases still ask the amount.
- **Past dates**: "Kal Ramesh ne 100 diye the" and "paid 300 yesterday" are dated yesterday; "parso … liya tha" two days ago. "kal dega" is still a promise. Entries can be dated up to 7 days back (`days_ago`).
- **"How it understood you"** under every confirm card: what was heard, which reading was picked, rules or AI, the intent and confidence, the amount (and whether it came from number words or the ledger), why it is credit or payment, the customer match, and whether it will auto-save. Opening it pauses the auto-save. `/api/interpret` returns these steps as `trace`.
- 198 backend tests (was 161); 39 browser flows (was 31); axe accessibility scan of the new panel: no violations. Service worker cache bumped so phones pick up the new app.

## 2.1.2 (2026-12-08)

- **The shop's language is remembered on the server**, not only in the browser. A refresh, a new phone, or a browser that clears its storage (private tabs, in-app browsers) opens in the shop's language.
- New **App language** setting (Settings › Display). Choosing a language anywhere also sets the shop default. `DEFAULT_LANG` env var is the fallback.
- The welcome shows which language is already selected, and a refresh after choosing a language no longer restarts it.

## 2.1.1 (2026-12-06)

- `UPI_ID` environment variable: the pay button keeps working on hosts that wipe the disk on restart, such as Render's free plan. A UPI ID saved in Settings still wins.

## 2.1.0 (2026-12-06)

Made for shopkeepers who read slowly or not at all.

- **First-run welcome**: pick a language from three big cards (written in all three scripts), hear a spoken welcome, then four picture steps: tap the mic, say it, wait, remind on WhatsApp.
- **Spoken help on every screen**: a "Listen" button reads out what the screen is for, in Hindi, Marathi or English.
- **Large text** setting that scales the whole app.
- **Install to home screen**: PNG and maskable icons, manifest shortcuts to Collect and Customers, and an install button in Settings where the browser allows it.
- **Motion with a purpose**: screens rise in, the mic ripples while it listens, a check pops when an entry is saved, totals count up once. All of it is off when the phone asks for reduced motion.
- Dates use 0-9 digits in Hindi and Marathi, matching amounts.
- Header fits 320px phones.

## 2.0.0 (6 Dec 2026): record, remind, get paid
- **Rebuilt interface** in a professional, fintech-style system: an app shell with a sidebar on laptops and a bottom bar with a raised mic on phones (speak from any screen); KPI cards; status pills; avatars; a proper ledger table. Inter + Noto Sans Devanagari, self-hosted. Warm neutrals, near-black ink, one sindoor red for the mic and brand, red/green only where money moves. Replaces the v1.4 "Signboard" look.
- **Collect** screen: everyone who owes money, most urgent first (broken promises, due today, 30+ days, the rest), filter tabs with counts, a WhatsApp and a Call button per person, and when each was last reminded. Every reminder is logged (`/api/customers/{id}/reminded`); the nav shows how many need chasing.
- **Customer statement page** (`/s/{token}`): what the customer sees from the WhatsApp reminder. Balance, promise, every entry with a running balance, and, when the shop sets a UPI ID, a **Pay by UPI** deep link and a **QR code**. Public but unguessable (128-bit token), resettable, rate-limited, `noindex`, `no-store`, no JavaScript.
- **Reminder messages** now carry the statement link; **polite or firm** tone in Settings.
- **Reports**: 8 weeks of credit vs collected (chart), last-30-day totals, collection rate, money age, largest dues, CSV and backup downloads.
- **Customer page**: running-balance ledger (compact on phones), one-tap *Gave credit* / *Got payment* forms, Remind and Call, promise date, statement link (copy, open, reset), phone, nicknames, rename, merge.
- **Manual entry form** for typing instead of speaking; tappable example sentences that run when tapped (a safe fallback in a noisy demo).
- Customers: search by name or number, filters (owes, overdue, settled), sort (highest due, oldest due, recent, name).
- New settings: UPI ID (validated), reminder tone. New env: `PUBLIC_URL`, `STATEMENT_LIMIT_PER_MIN`. Statement links use `https://` whenever `COOKIE_SECURE=true`.
- New dependency: `segno` (BSD) for QR codes.
- 159 backend tests (was 147); new `e2e/browser_flows.py` (31 checks in real Chrome). Hallmark sloplint: 0 FAIL / 0 REFLEX / 0 WARN static; rendered checks pass on every screen (input borders at 3:1, three type weights, 32px+ controls).

## 1.4.0 (6 Dec 2026): Signboard redesign
- New visual identity, "Signboard": cream paper, brown-black ink and one sindoor-vermilion spot, like a painted shop board or a printed bill book. Adapted from Hallmark's Halftone theme.
- Type: Rozha One (Devanagari + Latin display) paints every amount and heading; Hind sets everything else. Both self-hosted (OFL, Indian Type Foundry), replacing Mukta. Ultra/Chivo were not used because they have no Devanagari.
- The vermilion signboard header with a dot screen fading in from the right; ruled lists (3px ink rule, hairlines between rows); square wells; 3px control radius.
- Stylesheet rewritten around one token block; every spacing value on the 4px grid; disabled states; reduced-motion fallback; balanced headings; meta description; new app icon and theme colour.
- Hallmark's sloplint: 0 FAIL, 0 REFLEX, 0 WARN on the static checks; 0 FAIL on the rendered checks (after fixing the focus ring on the red header and a label that wrapped at 320px).
- Considered and not taken: a React rewrite on Meta's Astryx (Butter theme). A prototype looked generic, its fonts have no Devanagari, and it meant rewriting every voice flow a week before the finale.

## 1.3.0 (6 Dec 2026), for the finale
- **Several entries in one sentence**: "Ramesh ne 200 liya aur Sunita ne 500 jama kiye" → one card, one confirmation, one undo for all. Splits on aur / and / और / आणि / commas only when every piece is a complete entry; an unclear name falls back to asking one at a time.
- **Best-of-N speech readings**: the browser's alternative transcripts go to the server, which keeps the first unless another is clearly more complete.
- **Voice reminders**: "Ramesh ko yaad dilao" / "remind Ramesh" / "रमेशला आठवण करा" prepares the WhatsApp message with a one-tap send button.
- **Collection list**: "Aaj kisse paise lene hain?" (or the button) lists broken promises, today's promises, then 30+ day balances, and reads out the top three.
- **Money age**: FIFO aging buckets (0–7, 8–30, 31–60, 60+ days) on the home screen and "owed for N days" on each customer.
- **Nicknames, rename, merge**: learned from "Is this an existing customer?", added by hand, and created automatically when a duplicate is merged. Audited.
- **Backup**: consistent SQLite snapshot download (sessions stripped).
- **UI**: emoji replaced with one SVG icon set; mic first on phones; two-column layout on laptops; promise dates in the ledger's margin column; live transcript larger.
- **Fix**: pressing Back while a confirmation card was open left the card over the next screen (and could auto-save). Leaving now discards it.
- Optional LLM parser never overrides the rules parser for promise / remind / brief.
- 147 tests (was 108). Service worker cache bumped to v4.
