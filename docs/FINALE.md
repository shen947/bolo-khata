# Finale runbook (13 Dec, Scaler campus, Electronic City)

## Before leaving Mumbai
- [ ] RSVP form submitted (deadline in the email: 8 Dec)
- [ ] Laptop: `git pull`, `docker compose up`, open http://localhost:8000 in Chrome. `localhost` counts as a secure origin, so the microphone works without HTTPS.
- [ ] Also run it without Docker once (`cd backend && pip install -r requirements.txt && uvicorn app.main:app`), in case Docker misbehaves on venue Wi-Fi.
- [ ] Phone hotspot ready: Chrome's speech recognition needs internet. Venue Wi-Fi is the first thing to fail.
- [ ] Wired or Bluetooth earphones with a mic: a hall full of teams is loud.
- [ ] Charger, and a 30-second screen recording of the full flow on the laptop as the last resort.
- [ ] Chrome → Settings → Languages: Hindi and Marathi added, so the hi-IN / mr-IN voices are installed for spoken replies.

## Morning of the demo
1. Fresh ledger with the sample shop: stop the app, delete `backend/data/khata.db` (or the Docker volume), start again.
2. Language: Hindi. Allow the microphone once. Say one throwaway entry and Undo it, so the permission prompt is not in the demo.
3. Close every other tab. Zoom the page to 110% so the back row can read the amounts.

## The 3-minute demo (one story: Papa's counter, one evening)
| # | Say | Point at |
|---|---|---|
| 1 | *"Ramesh ne 250 ka saman liya, kal dega"* | Read-back, the 5 s bar, it saves itself. "Kal" became a date. |
| 2 | *"Sunita ne 500 jama kiye aur Pappu ne 90 ka doodh liya"* | Two entries from one breath, one confirmation. |
| 3 | Switch to मरा. *"रमेशने 300 रुपयांचे सामान घेतले"* | Marathi, glued case marker split. |
| 4 | *"Ramesh ka kitna baaki hai?"* | Spoken answer. |
| 5 | Tap **आज किससे पैसे लेने हैं?** | Broken promise first, then 30+ day money. The red line: "₹X stuck for over a month". |
| 6 | *"Ramesh ko yaad dilao"* | WhatsApp message with the exact balance and "you had said you would pay by…". |
| 7 | *"Pichli entry cancel karo"* | Nothing is deleted; it's in the audit trail. |

Close: *"Every khata app asks the shopkeeper to fill a form. At the counter, the only input he has free is his voice."*

## If something fails on stage
| Failure | Do this, without apologising |
|---|---|
| Mic hears nothing / Wi-Fi dead | Switch to the phone hotspot. Meanwhile type the same sentence in the box: it is the same parser. |
| Wrong name heard | Tap the right name on "Is this an existing customer?": that is the nickname-learning feature, show it. |
| Wrong credit/payment | "Switch" link under the card. |
| Saved something wrong | Undo on the toast, or say "pichli entry cancel karo". |
| Laptop dies | Open the deployed Render link on the phone (if you deployed one), otherwise play the screen recording. |

## Questions judges are likely to ask
- **Why not Khatabook / OkCredit?** They are forms: pick customer, type amount, pick credit/debit. Here one sentence does all three, and promises ("kal dega") are first-class.
- **Accuracy?** 73-sentence regression set, CI fails under 92%. Honest limit: written by me, not real shop audio; measuring on real recordings is the first pilot task. Chrome's alternative readings are cross-checked server-side.
- **Cost per shop?** ₹0 by default (Chrome speech, browser voices, SQLite). Optional hosted Whisper about ₹0.5 per minute of audio; one entry is about 3 seconds.
- **Privacy?** No audio stored, data on the shop's own machine, PIN lock, backups strip login sessions.
- **What breaks it?** No internet for Chrome's recogniser (typed entries are queued offline), very noisy shops, names Chrome has never heard (nicknames and merging exist for this).
- **Business model?** Free for the shop to start; a small monthly fee for the hosted version with automatic backups and morning reminders. Pilot: my father's store plus 10 nearby shops.
