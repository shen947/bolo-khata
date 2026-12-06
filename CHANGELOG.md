# Changelog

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
