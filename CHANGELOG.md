# Changelog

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
