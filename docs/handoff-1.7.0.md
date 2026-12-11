# Kaam Ki Rasid 1.7.0: handoff note (11 Dec 2026)

`kaam-ki-rasid-final-v7.zip` is `main` as of 10 Dec (commit f66fbfa) plus the fixes below. Nothing was pushed or
deployed. The zip holds the source, tests and docs only: no `.env`, no keys, no receipts or recordings. Every
reproduction used fresh fictional workers (Geeta Kumari JH-04-006-019-003/57, Suresh Paswan BH-02-001-015-002/38,
Kamla Devi BH-07-003-021-004/112), never Sandeep's records.

**Set-up** is unchanged: unzip into a new folder, copy your `.env` in, `docker compose up -d --build --force-recreate`,
then Ctrl+Shift+R in Chrome. **No new configuration names in 1.7.0.** New on `main` since v6.1, and now also in the
README table: `PHONE_TRIAL_KEY_SHA256`, and Groq through `LLM_PROVIDER=openai`,
`LLM_BASE_URL=https://api.groq.com/openai/v1`, `LLM_API_KEY`, `LLM_MODEL`. New API fields: `escalation_sent_on`,
`appeal_filed_on` (case form), `agent_voice` (audio upload). Full list: CHANGES.md, version 1.7.0.

## 1. Stamp date fails to save; 30 Jan vs 1 Feb; red QR

- **Reproduced:** a fresh receipt (call 13 Dec 2026, start 15 Jan 2027) with the tamper demo untouched: 24 Dec
  **saves**, deadline 30 Jan 2027, the original PDF is byte-for-byte the same, the QR check stays green, and the record
  book gains one sealed line. With the tamper demo on, the card shows exactly Sandeep's pair: the database says
  deadline 1 Feb 2027, the sealed original 30 Jan 2027, and the check is red.
- **Cause of the 400:** the only check that refuses a valid date is "stamp before the day the receipt was made", so
  KKR-0002's saved made-at date must have been after 24 Dec. The app's date is the real one unless `DEMO_TODAY` is
  set, so it was most likely made while `DEMO_TODAY` was 23 Dec or later (for example a January date for the wage
  tests). The tamper demo then moved it two more days: that is the red QR and the 1 Feb. The field went blank
  because the page reloaded after the error.
- **Fixed:** a refused save keeps the typed date and shows the reason under the form; a receipt in the tamper demo
  refuses edits, check-ins and letters with "press Undo the change first" (409), and its card shows moved vs sealed
  dates; the card labels the requested start, the official receipt (stamp) date and the allocation deadline; the PDF's
  deadline note now states the current rule.

## 2. Unpaid-wages PDF under the older worker

- **Reproduced?** No: with two fresh cases, "काम मिला लेकिन मज़दूरी नहीं मिली" on the second updates the second case, and
  its Unpaid-wages complaint names that worker, card and receipt. The work-demand PDF stays separately downloadable,
  and the no-work path still drafts the unemployment allowance application.
- **Most likely cause: the older row was opened.** The dashboard sorted by the saved made-at time, which the tamper demo
  moves, so a tampered older receipt could sit above a newer one (a returning caller's receipt was picked the same
  way). **Fixed:** both go by receipt number; the check-in screen and the drafts now name the receipt and worker.
  Unknown wage amounts and dates print blank for the union.

## 3. 14 days became 15; a different job-card number

- **Found and fixed (first point of change: the request turn, before the read-back):** the job-card reader swallowed
  a number said right after the card. "...बटा 112, 15 जनवरी से 14 दिन" became card .../11215 with no start date; the
  same in Odia, Telugu and Kannada. A number followed by a month or by days/weeks now ends the card.
- **Days:** with the rules alone, 14 stays 14 through the read-back, the case and every PDF. The likely sources of 15:
  the LLM (in v6.1 its values won; on `main` it only fills gaps; 1.7.0 also refuses a days value that wasn't said as a
  duration, like the 15 of "15 January"), or the read-back sample chip "ना, पंद्रह दिन" (it sets 15 on purpose). Every
  paper now prints "Days of work asked for" from the confirmed case, the refusal letter included (it printed none),
  and the statutory "15 days" is labelled as the legal deadline.
- The original PDF's deadline and voice-proof sections render once (checked).

## 4. ₹16.74 for 9 days vs ₹18.60 for 10

- **Dates used:** muster roll closed 31 Dec 2026, reported unpaid 25 Jan 2027. **Rule:** Sch. II para 6(1), 0.05% of
  the unpaid wages per day of delay "beyond the sixteenth day of closure of muster roll" = 17 to 25 Jan = 9 days =
  ₹16.74. ₹18.60 would also count 16 Jan. **Kept**, now labelled "Estimated compensation (so far)" with its working
  and dates. Tell me if your lawyer reads it differently and I'll change one line.
- **Spoken deadlines:** a check-in before a deadline names it (give work, pay wages, look into the complaint, resolve
  it), and the wages line says the wage deadline is separate from the work deadline.

## 5. Status, dates and labels

- **District letter:** "Draft prepared, not sent yet" until *District letter sent on* is entered; then "Sent".
- **Appeal dated before its order:** most likely the letter took its date from the last demo call (9 Feb) and the
  order was typed as 10 Feb, a day after that demo day. Now a letter is never dated before a date it quotes; with demo tools off a future order date is refused;
  an order before the complaint is refused. Filing deadline (45 days, 28(j)) and decision deadline (30 days from
  *Appeal filed on*, 28(k)) are labelled apart.
- **"Plough":** the label was "हल" (resolve, and also plough); Chrome's page translation turned it into "Plough". Now
  "समाधान" (and Kannada "ಇತ್ಯರ್ಥ"), marked not to be translated.
- **Registration number:** the office issues it when the complaint is filed (Grievance Rules r. 4(4)); the union types
  it in. It printed blank on letters drafted before it was entered: those are now drafted again once it is saved.

## Audio: the agent's voice was not in the recording

- **Cause:** the web call recorded the mic alone. The agent's audio played outside the recording, and the mic's echo
  cancellation removes the speaker on purpose. **Fixed for Sarvam's voice:** mic and agent are mixed into the
  recording (still played on the speaker). **Not fixable for Chrome's own voice:** no web page can record
  `speechSynthesis`; those parts are labelled "worker's voice only" on the receipt. **Phone (Twilio):** recordings
  already held both sides; the app now asks for track "both" by name.

## Tested

- pytest **586/586** on Python 3.12 and 3.13 from a fresh unzip (30 new tests in `test_v170_fixes.py` and
  `test_v170_audio.py`; `test_clocks.py` updated for draft vs sent).
- Headless Chrome, one suite at a time: e2e 69/69, e2e-lang 66/66, e2e-v5 21/21, e2e-v6 19/19 and e2e-v61 10/10 (the
  `-main` copies in v7-tools, with `main`'s demo dates; the old copies fail 1 and 3 checks on unchanged `main` too),
  and two new ones: the dashboard (stamp save and refusal, tamper, order) 17/17, and the recording (played back and
  searched for the agent) 13/13, which also shows the agent missing on `main`.
- PDF text read back with pypdfium2 for the application, block-office application, refusal, wage, district and
  appeal letters.

## Differences between `main` and the v6.1 zip (before my changes)

- 10 Dec "Twilio Calling Functionality": the trial-console key (`PHONE_TRIAL_KEY_SHA256`), `Start-KaamKiRasid.ps1`,
  `tools/phone_sim.py`, `docker-compose.yml`, README and `.env.example`.
- 10 Dec "Fix allocation deadlines...": deadline = 15 days from the later of the receipt (stamp) date and the requested
  start; helper-confirmed wage amounts and dates; the LLM only fills gaps and never job cards; new labels.
- **What that changes on stage:** the demo's "कल से" request on 13 Dec is due **29 Dec** (was 28); complaint calls 6
  and 13 Jan (were 5 and 12). A date kept inside the farm pause is due 15 days after it, inside the sample pause (4 Jan;
  v6.1 gave 6 Jan), and the agent no longer says the date counts from the pause's end. The playbook's dates are
  updated; two old browser checks expected the v6.1 dates (unchanged `main` fails them the same way).

## Still open

- Not tested here: a live Twilio call, live Sarvam and Groq (stand-ins only), the recording on a real mic and speaker.
- KKR-0002 itself: confirm on Sandeep's laptop whether its card shows "Tamper demo on" and when it was made.
- Days 14→15 was not reproduced with the rules alone. If it recurs, note whether an LLM was on and whether the
  read-back chip was tapped; the receipt's `extractor` field shows which extractor filled it.
- A date kept inside the farm pause gets a deadline inside the pause: `main`'s rule, kept. Say if you want v6.1's.
- New Odia, Telugu and Kannada lines need a native speaker (docs/native-review-te-kn.md, section 0).
