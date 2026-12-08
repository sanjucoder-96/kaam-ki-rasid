# Changes for the final round

## Version 1.4.0 (7 Dec 2026): one language per call, Telugu and Kannada, a check-in that asks first, and a stage view

Built on version 1.3.0 (below). The team asked for three things: a Hindi call must stay in Hindi (it could jump to Odia mid-call), Telugu and Kannada for the final in Bengaluru, and no "no work" allowance PDF when the worker says no or cancels at the due-date check-in. The stage view for the projector, built in parallel, is in the same build. 303 tests pass on Python 3.12 and 3.13 (216 in 1.3.0), and 135 browser checks pass in headless Chrome.

### A call keeps its language

- **Why Hindi calls jumped to Odia.** In 1.3.0 every answer could change the call's language. If the transcript was in Odia script, or Sarvam's language guess said Odia with 60% confidence, the agent switched to Odia; a Devanagari transcript switched it back. Sarvam's speech-to-text ran with language detection on by default, so Hindi speech it took for Odia turned a Hindi call into an Odia one. Where Chrome couldn't recognise Odia, its Hindi fallback wrote Devanagari, which turned Odia calls back into Hindi the same way.
- **Now the language is locked.** A call stays in the language it started in. Answers in Devanagari, Odia, Telugu, Kannada or Latin script are all understood, and the agent goes on in the call's language. Only two things change it: the worker asking ("Telugu lo matladandi", "తెలుగులో మాట్లాడండి", "ಕನ್ನಡದಲ್ಲಿ ಮಾತಾಡಿ", "ଓଡ଼ିଆରେ କୁହନ୍ତୁ", "हिंदी में बोलिए", or just the language's name), or the helper's language menu (`POST /api/calls/{id}/language`). A language word inside an answer ("मेरा गाँव कन्नड़ है") is not a request.
- **Speech follows the call's language.** Sarvam is always asked for the call's language (`hi-IN`, `od-IN`, `te-IN`, `kn-IN`); `SARVAM_STT_AUTODETECT` is gone. The browser recogniser uses the call's language too. Only if a browser can't recognise Odia does it listen with the Hindi model, and it says so; the call stays Odia.
- **No wrong voice.** If the browser has no voice for the call's language (Chrome on a laptop has none for Telugu or Kannada), the line stays on screen with a note to use Microsoft Edge or a Sarvam key. It is never read out in another language's voice.
- **No carry-over.** The language picked for a call doesn't leak into the next one: each call starts in the language chosen on the start screen.

### Telugu and Kannada, end to end

- **Every line the agent says**, the read-back (dates with the weekday, the job card digit by digit in Telugu or Kannada), the receipt, the SMS text, the application and allowance PDFs, all four letters, the public check page and the phone line's extra lines. Each language is one file, `backend/app/lang/te.py` and `kn.py`, so a native speaker can review it in one place.
- **Understanding.** Yes and no, numbers ("పద్నాలుగు", "ಹದಿನಾಲ್ಕು"), dates ("వచ్చే సోమవారం నుండి", "ಡಿಸೆಂಬರ್ 14ರಿಂದ", "రేపటి నుండి", "ನಾಳೆಯಿಂದ"), job-card words, relation words (భార్య, ಹೆಂಡತಿ ...), delete and stop-calling phrases, and language requests.
- **States.** Andhra Pradesh (`AP`), Telangana (`TS` or `TG`) and Karnataka (`KN`) job cards, with sample pause dates, holidays and wage rates in Settings (₹312, ₹308 and ₹382 a day from 1 July 2026). A call with no job card takes its state from its language (Telugu: Andhra Pradesh unless the default state is Telangana; Kannada: Karnataka).
- **The screen.** A four-language picker on the start screen and a language menu on the call bar. Every label on the call screen and the receipt follows the call's (or the receipt's) language, with English next to it (`frontend/js/i18n.js`). Relation words show in the receipt's language. Names in Telugu and Kannada get a Latin spelling for the English subtitles (రమేష్ → Ramesh, రామాపురం → Ramapuram).
- **Fonts.** Noto Sans Telugu and Noto Sans Kannada for the PDFs; Tiro Telugu, Tiro Kannada and the Noto fonts on screen (SIL OFL 1.1). The check page loads the phone's own font first and the app's copy otherwise, so a phone without a Telugu or Kannada font still shows it properly (`font-src 'self'` added to its Content Security Policy). The PDF copy of Noto Sans Kannada Bold has its Latin characters taken out of its character map, so Latin text on a Kannada PDF uses Noto Sans Bold instead of a regular-weight Latin; the font is otherwise unchanged.
- **The phone line.** A language menu ("press 1 for Hindi, 2 for Telugu ...", each line in its own voice) when more than one language is on. `PHONE_LANGUAGES` (default `hi,od,te,kn`) sets the order; Odia appears only with a Sarvam key and the account SID. A number for one language can skip the menu: Voice URL `/phone/voice?lang=te`. Telugu and Kannada use Twilio's `te-IN` and `kn-IN` speech recognition and voices (`PHONE_VOICE_TE`, `PHONE_VOICE_KN`). Not tried on a live call.
- **Names said with pauses.** "రమేష్, సునీత" and "रमेश, सुनीता" are two people, and a name never runs on past a comma or a full stop ("मैं सीता देवी, जॉब कार्ड मुखिया जी के पास है" gives the name सीता देवी only).
- **Native review needed.** None of the Telugu and Kannada lines has been checked by a native speaker. [docs/native-review-te-kn.md](docs/native-review-te-kn.md) lists every one next to its English, with the new screen words in Odia and the new Hindi and Odia lines.

### The due-date check-in asks before drafting anything

- **The bug.** In 1.3.0 a "नहीं" (no work) on the due date drafted the allowance application at once, before anything else was asked, so a worker who then said no or cancelled still got a "no work" PDF.
- **Now.** The "no work" answer is saved and the receipt turns red, then the agent asks one question: "Shall we prepare an allowance application and a complaint letter for you? The union will submit them with you." (If a complaint is already under way, only the allowance application is offered.) Only a yes drafts them. A no, "रहने दो", "cancel", silence, two unclear answers or hanging up drafts nothing, and the agent says "Okay, nothing has been prepared or sent" with the union and block-office numbers.
- **A polite no.** "Leave it" and "cancel" now count as no wherever a yes or no is expected, in all four languages ("रहने दो", "छोड़ो", "ବାଦ୍ ଦିଅ", "వదిలేయండి", "ಬಿಟ್ಟುಬಿಡಿ", "cancel").

### A stage view for the final (front end)

- **Two layouts, one page.** On a phone the call screen is one column, as before. On a laptop or projector (1024 px and wider, sized for 1366 × 768 at 100% zoom) it becomes a stage view: a keypad feature phone on a dark rail mirrors the call (its screen shows the timer, listening state and keypad entry; its mic, hang-up, green key and number keys all work), the call's five steps (consent, details, read-back, receipt, union copy) run across the top, the agent's line and the caller's words sit in the middle, and what was heard fills tiles on the right.
- **The receipt takes the read-back's place** the moment it exists, with its QR code and fingerprint. After the call the whole receipt, its timeline, the PDF page preview and the Share, Download and Stamped copy buttons fit on one 1366 × 768 screen.
- **Check-in calls show the case** live: the receipt, its due date and the Act's timeline next to the conversation.
- **Receipts and Settings** put the totals, the record book and the per-village table (or the status cards) on the rail, and the cards or the form on the desk.
- **Cleaner screen.** SVG icons instead of emoji, clearer status labels ("Browser voice", "Rule-based fields", "Demo date 13 Dec"), sample replies under the phone, recordings folded away, and a preview of the PDF page instead of a WhatsApp-style bubble (sending to WhatsApp isn't built).
- **Telugu and Kannada screen fonts** (Tiro Telugu, Tiro Kannada, Noto Sans Telugu, Noto Sans Kannada, all SIL OFL 1.1), and a language picker laid out for four languages.
- **Present at 100% zoom with F11.** Zooming in to 125% or more drops a laptop window back to the phone layout; the playbook says so.
- Checked by 69 browser checks (see Docs and tests below).

### Docs and tests

- 87 new tests (303 in all): the language lock (answers in other scripts, the recogniser's guess, explicit requests and back, the helper's menu), whole Telugu and Kannada calls, their check-ins, PDFs and check page, every line present in all six text variants with the same blanks, the phone line's menu and a Telugu phone call to a receipt, the opt-in check-in (yes, no, cancel, silence, unclear twice, hang-up), comma-separated names, "leave it" phrases, Latin spellings of Telugu and Kannada names, wage rates and the config the screen reads.
- Browser checks in headless Chrome: the stage-view suite (69 checks: a full call with a correction, the keypad, a due-date check-in with the offer and the complaint letter, tamper and undo, the farm-season pause, the job-card photo, a delete answered "na", a server restart mid-call, settings, the helper PIN and the phone layout) and a language suite (66 checks: Telugu, Kannada and Odia calls, the in-call menu, no carry-over, screen labels and receipts in each language, a declined and an accepted due-date offer).
- README, `.env.example`, `docker-compose.yml`, the playbook (new beats checked with the date set to 13 Dec) and the demo script are updated. The README's Twilio free-trial line was too strong: the trial can take incoming calls from verified numbers (no recording, no call-backs, no Odia).
- `/api/config` reports version 1.4.0, the four languages (speech code, month names, phone line) and the six states.

### Not checked here

- Telugu and Kannada with a native speaker, with a real microphone, or with a Sarvam key.
- Telugu and Kannada voices in Microsoft Edge (Chrome has none on a laptop), and a live phone call in any language.

## Version 1.3.0 (6 Dec 2026): three new features

Built on version 1.2.0 (below), in the order the team chose: receipts anyone can check, every clock in the Act, and a real phone line with the keypad as a fallback. 216 tests pass on Python 3.12 and 3.13 (128 in 1.2.0).

### Receipts anyone can check

- **A record book.** Every receipt gets a SHA-256 fingerprint, written as a new line in a record book (`seal.py`). Each line's fingerprint also covers the line before it, like the numbered pages of a bound register. Recordings, the stamped copy, the job-card photo, each check-in answer and each complaint date get lines of their own.
- **A QR code on every PDF.** The application, the allowance request and every letter carry the receipt's QR code, its fingerprint and its line number, so the worker's paper copy holds its own proof.
- **A public check page.** The QR code opens `/v/<receipt>`: plain HTML with no JavaScript, in Hindi or Odia first with English under it. Green says “Genuine receipt. Nothing has changed since it was made.” Red says “Something was changed after this receipt was made” and tells the worker to trust the paper copy. The page shows no names, phone numbers or village, works without the helper PIN, and is rate-limited. The fingerprint can also be typed in by hand.
- **What it catches.** A changed receipt, file or check-in answer; an edited or removed older line (every later line stops matching); lines cut off the end; and even a rewrite of the whole book, because the paper copy carries its own fingerprint. It shows *whether* something changed, not *who* changed it. It is not a legal digital signature.
- **Deletes stay private.** “मेरा डेटा हटाओ” leaves a line saying the receipt was deleted at the worker's request, with no personal data. Each receipt has a random salt, so a deleted receipt's fingerprint can't be traced back to anyone.
- **On the dashboard.** A record book line (“all linked ✓”), the QR code and fingerprint on each receipt, a **🔍 Check** button, and with `DEMO_TOOLS` a **🧪 Simulate tampering** button that changes the stored dates (and **↩ Undo the change** puts them back). `GET /api/book` downloads the fingerprints only.
- **The public address.** Set it in Settings, or `PUBLIC_URL`, and QR codes open that address. Without it they use the address the app was opened at, so a receipt made on `localhost` has a QR code that only works on that laptop.

### Every clock in the Act

- **Every deadline after the due date**, worked out in `rules.py` with the section it comes from: the allowance is paid within 15 days of falling due (Sec. 11(5)); a complaint is looked into within 7 working days and resolved within 15 days (Sch. I para 28); an appeal is filed within 45 days of an order and decided within 30; wages are paid within 15 days of the muster roll closing, with 0.05% a day compensation after the 16th day (Sch. II para 6(1)). Working days skip Sundays and the holidays listed in Settings.
- **A timeline on each receipt** marks each step done, missed, next or later.
- **Check-in calls follow the clocks.** On the due date, a “no” drafts the allowance request as before and then offers a complaint letter. The letter is drafted only on “haan” and goes to the union, which submits it with the worker. At 7 working days a “no” is noted and the worker is told when the 15-day check is. At 15 days a “no” drafts a letter to the District Programme Coordinator and mentions the district Ombudsperson. At the wage deadline a “no” drafts a wage claim with the compensation worked out from the wage rate in Settings. An appeal letter can be drafted from the dashboard once a helper enters the order date.
- **Nothing early.** A “no” before a deadline has passed is noted, and the agent says the law still gives time until that date.
- **“ab call mat karo”** on any check-in stops every check-in call for that receipt. Nothing else changes.
- **Letters are drafts.** Each one is in Hindi or Odia, marked DRAFT for the union to check, with the legal basis printed in a box. States fill in details (forms, who hears appeals, holidays), so a person checks every letter before it goes anywhere.
- **Helper forms** for the complaint's filing date and registration number, an order, and the muster roll's closing date. Each change is a line in the record book.
- **Settings** has the wage rate per state (₹300 a day in Bihar, Jharkhand and Odisha from 1 July 2026) and the holiday list.
- **For a demo**, with `DEMO_TOOLS` on (the default), a check-in button for a later deadline acts as if today were that deadline. Those answers are marked as demo dates, and the record book keeps the real time. Set `DEMO_TOOLS=false` for real use.
- **PDF fix.** fpdf2 2.9 lost the font on a wrapped line that began with a fallback glyph. `pdfgen._Doc.font` works around it.

### A real phone line (optional), with the keypad as a fallback

- **The same dialogue on a phone number.** `phone.py` and the `/phone/` webhooks connect Twilio Programmable Voice to the call state machine the browser uses. Hindi uses Twilio's `<Gather>` with Hindi speech recognition and the keypad. Odia uses Sarvam: the caller's answer is recorded, sent to Sarvam's speech-to-text, and answered in Sarvam's Odia voice. After one miss on a number question, an Odia caller is asked for keys first.
- **The keypad.** 1 is yes and 2 is no. The days, the start date (1 4 1 2 # is 14 December) and the job card (a * between groups, the state from Settings) can be typed. Names and the village still need speech. The call screen has the same keypad (the ⌨ chip), with the same meanings.
- **Checked like Twilio checks it.** Every webhook must carry Twilio's signature. The check matches Twilio's own Python SDK on 43 signed requests, including ports and tunnels. One call's webhooks can't drive another call, and request bodies over 64 KB are refused.
- **Consent before recording.** The call is recorded only after “haan”. The recording is fetched only from Twilio's API, kept with the receipt, added to the record book and deleted at Twilio.
- **Phone-only wording.** The phone line sends no SMS, so silence or an unclear consent ends with “please call again”. With no screen, the receipt line asks the caller to write down the receipt number.
- **For helpers.** A “call a worker back” form, **☎ Call their phone** check-in buttons on receipts that came from the phone line (never to a typed sample caller ID), and a live panel that shows each call as it happens. At most 30 calls an hour, never the same number twice in 90 seconds. Only signed-in helpers can place calls.
- **`backend/tools/phone_sim.py`** plays Twilio's part with correctly signed webhooks, so the phone line can be rehearsed without a phone or an account.
- **Settings** shows whether the phone line is on. `.env.example` and `docker-compose.yml` have the new settings.
- **What it needs.** A Twilio account that has been upgraded from the free trial. The trial blocks call recording, only allows calls to verified numbers, and limits custom TwiML. Indian numbers need an Indian provider and business KYC. The adapter is one file, so another provider means changing `phone.py`.

### Docs and tests

- README: new features, rules, routes, settings, privacy notes and demo beats. `docs/final-round-playbook.md`: what's new, rehearsal steps, the new demo beats with the lines the agent says on 13 December, and new judge questions.
- 88 new tests: 23 for the record book and check page, 28 for the clocks and letters, 37 for the phone line (driven by webhooks signed the way Twilio signs them).
- The Docker image was rebuilt and run here. In headless Chrome against it: the receipt's QR code, the check page, tampering and undo, the public address, a due-date demo call ending in a complaint letter and the timeline, the keypad on the call screen, the live phone panel driven by simulated, signed Twilio calls, and the full 1.2.0 run (including a restart mid-call).
- `/api/config` reports version 1.3.0.

### Not checked here

- A live phone call. There is no Twilio account here, and the free trial can't run the phone line.
- The Odia phone line with a real Sarvam key.
- Scanning a QR code with a phone camera. The QR codes were read back with a barcode decoder here.
- The new Hindi and Odia lines (phone hints, complaint, escalation and wage lines, letters) need a native speaker's check, and the letters need the union to check the legal wording before real use.

## Version 1.2.0 (6 Dec 2026): a safer live demo

Built on the GitHub version (commit `2623f86`, which is newer than the 29 Nov zip: it has the deck PDF and demo overlays). Everything below is new since that commit.

### A safer live demo

- **"मेरा डेटा हटाओ" asks first.** The agent says: "Kya aap sach mein is number ka saara data hatana chahte hain? Rasidein aur recording wapas nahi aayengi. Haan ya na?"
  - On "haan" it deletes, as before. On "na" or on two unclear answers, nothing is deleted and the call carries on from where it was. If the caller goes silent, nothing is deleted either.
  - It also works from a check-in call, and after a switch to Odia. The Hindi and Odia lines are new (the Odia line should be checked by a native speaker, like the others).
- **Each device gets its own sample caller ID.** Before, every call used +91 90000 00001, so one "mera data hatao" wiped every receipt, including the ones made earlier in your demo. Now each browser picks its own `+91 90000 NNNNN` number and keeps it. It can still be typed over on the call screen.
- **Callers no longer wait on each other.** Each call has its own lock. Before, one shared lock meant a slow LLM reply (up to 8 s) held up every other caller.
- **Two receipts at the same moment can't crash the PDF step.** The PDF library is not safe to use from two threads at once, so PDFs are now made one at a time.
- **Sample replies work on 13 December.** The helper panel's sample dates used to land inside Bihar's sample farm-season pause (15 Dec to 5 Jan) on demo day, which turned the happy path into the pause question. Sample dates now skip every pause window, and the "date in farm pause" sample only appears when a pause is coming up.
- **A bug in one turn no longer drops the call.** The caller hears "Maaf kijiye, samajh nahi aaya" and the last question again.
- **A failed PDF no longer loses the request.** The receipt is saved anyway.
- **A server restart mid-call is handled.** The call screen says the call was cut off and whether a receipt was already saved, instead of leaving the mic stuck.
- **Photos at the wrong moment are ignored.** A job-card photo sent before consent or after the receipt is not stored, does not skip consent and does not make a second receipt.
- **A check-in on a deleted receipt ends politely** instead of failing.

### Helper PIN (optional)

- Set `HELPER_PIN` in `.env` (6 or more digits, for example `HELPER_PIN=482913`) and the app asks for it before showing receipts, starting calls, serving files or changing settings.
- A sign-in lasts 12 hours and survives a restart of the app (the signing key is kept in the data volume). Changing the PIN signs everyone out.
- The sign-in cookie is HTTP-only and same-site, and HTTPS-only when the app runs behind an HTTPS host such as Render.
- Five wrong PINs from one address lock sign-in there for five minutes.
- Leave it empty and the app is open, exactly as in round 2, so `docker compose up` still needs no keys.
- Settings has a "Sign out" button and says whether a PIN is set.

### Server safety

- `docker compose up` now opens the app to this computer only. Before, anyone on the same Wi-Fi (a venue's, say) could open the dashboard and delete receipts. Set `BIND_ADDRESS=0.0.0.0` to let other devices in, together with `HELPER_PIN`.
- A recording is only ever served back as audio, so a web page uploaded as a "recording" can't run in a browser. Files outside the data folder are never served.
- Every response says `nosniff` and can't be put in a frame. Personal data from `/api/` is sent with `no-store`, so it isn't left in a browser cache.
- `/api/tts` voices only lines the agent itself said, so nobody can use the app to spend the Sarvam credit.
- Uploads for speech-to-text are capped at 4 MB, and text fields have length limits.
- Settings are checked for the right shape before they are saved, so a bad value can't break a live call. Pause dates are stored as `MM-DD`.
- Saving uploads and re-encoding photos runs off the main loop, so one slow upload doesn't stall other callers.
- "Reset to samples" in Settings no longer brings removed sample receipts back on the next restart.

### Build

- `backend/constraints.txt` pins every package, including indirect ones, to the versions tested here. The Dockerfile uses it, so a rebuild on demo day installs the same set.
- The Docker image was built and run here (Python 3.12): it runs as a non-root user, the health check passes, and receipts and sign-ins survive `docker compose restart`.

### Docs and tests

- README: test count, final-round badge, helper PIN quick start, sign-in routes in the API table, new failure cases, privacy notes, repository layout (the deck file name now matches) and a new known limitation (a restart cuts calls in progress).
- `docs/final-round-playbook.md`: what to say on 13 December (dates checked against that day), a rehearsal checklist and a venue backup plan.
- `.env.example`: PIN advice, and when to use `DEMO_TODAY`.
- 128 tests pass on Python 3.12 and 3.13 (95 on GitHub). New tests cover the delete confirmation, photos at the wrong moment, a failing PDF, a crash inside a turn, sample dates on 13 December, the sign-in (restart, PIN change, forged and expired cookies, rate limit), upload types, security headers, the TTS guard, settings checks, PDFs from several threads and two calls running side by side.
- Checked in headless Chrome against the Docker container: PIN screen and wrong PIN, a full call by typed replies with a correction, the receipt and its PDF preview, a due-date check-in that ends in the allowance PDF, "mera data hatao" then "na" (receipt kept), a restart mid-call, a second device getting its own caller ID, and sign out.

### Not checked here

- Real speech through a microphone, and a Hindi browser voice (the headless browser has neither).
- Sarvam mode with a real key.
