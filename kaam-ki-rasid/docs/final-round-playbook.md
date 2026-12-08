# Kaam Ki Rasid · Final round playbook (13 Dec 2026)

Offline copy of the team playbook, written 6 Dec 2026 for version 1.3.0 and updated 7 Dec for version 1.4.0. Every spoken line below was run through the app with the date set to Sunday 13 Dec 2026.

## What is new in this build

Version 1.4.0 (7 Dec) builds on 1.3.0, and 303 automated tests pass on it. [CHANGES.md](../CHANGES.md) has the full list.

- **A call keeps its language.** Before, the speech recogniser's guess could turn a Hindi call into Odia halfway through. Now a call stays in the language picked before it starts. Answers in any of the four scripts are still understood. To switch, the worker asks (“Telugu lo matladandi”, “हिंदी में बोलिए”) or the helper uses the language chip on the call bar.
- **Telugu and Kannada, end to end.** The agent's lines, the read-back, the receipt, the PDF, the letters, the check page, the screen's labels and the phone line's language menu. Andhra Pradesh, Telangana and Karnataka are in Settings with their wage rates (₹312, ₹308, ₹382 a day from 1 July 2026) and sample pause dates. No native speaker has checked these lines yet: [native-review-te-kn.md](native-review-te-kn.md) lists every one next to its English.
- **The due-date call asks before drafting anything.** After “नहीं” (no work) the receipt turns red and the agent asks one question: “Shall we prepare an allowance application and a complaint letter for you?” Only “हाँ” drafts them. “नहीं”, “रहने दो”, cancel, silence or hanging up drafts nothing.
- **The stage view** for the projector: a keypad phone on the left, the call's steps across the top, the agent's line in the middle and what was heard on the right, with the receipt taking its place.

From 1.3.0:

- **Receipts anyone can check.** Every receipt is a line in a hash-chained record book. The application, the allowance request and every letter carry a QR code and a fingerprint. The check page says green (unchanged) or red (changed after it was made), and shows no names or numbers. **🧪 Simulate tampering** shows the red case on stage.
- **Every clock in the Act.** After the due date, each receipt shows a timeline: the allowance paid within 15 days, a complaint looked into within 7 working days and resolved within 15, an appeal within 45 days, wages within 15 days. On the due-date call, “नहीं” is followed by one offer; only “हाँ” drafts the allowance request and the complaint letter, which goes to the union. Later check-ins follow each clock and draft the escalation or wage letter when needed. “अब कॉल मत करो” stops the calls.
- **A phone line, built but not live.** The same dialogue answers a Twilio number by speech or keypad, with Odia through Sarvam, and records only after consent. It is tested with simulated, signed Twilio calls. Twilio's free trial can take calls from your verified numbers in Hindi, Telugu and Kannada, without recording, call-backs or Odia (see Still open).
- **A keypad on the call screen.** The ⌨ chip opens it: 1 for yes, 2 for no, and digits for the days, the date and the job card.
- **Demo tools.** With `DEMO_TOOLS` on (the default), a check-in button for a later deadline acts as if today were that day, and says “demo” on it. That is how the 28 December call happens on 13 December. The record book keeps the real time.

The 1.2.0 fixes stay: the spoken “are you sure?” before a delete, a caller ID per browser, no waiting between callers, sample dates that work on 13 Dec, recovery from crashes and restarts, the app open to this computer only, the optional helper PIN and pinned package versions.

## Before you travel (by 12 Dec)

Do everything that needs internet at home. The venue Wi-Fi is the biggest unknown, and the first build downloads about 100 MB of packages.

- [ ] Unzip `kaam-ki-rasid-final-v4.zip` into a new folder and run `docker compose up --build` once on each demo laptop. After that, starting the app needs no download.
- [ ] Save the built image to a USB stick: `docker save kaam-ki-rasid:local -o kkr-image.tar`. At the venue, `docker load -i kkr-image.tar` restores it without internet.
- [ ] Set up a second laptop the same way as a spare: image built, Chrome updated, microphone allowed for http://localhost:8080.
- [ ] Bring a phone hotspot with data. Chrome's speech recognition runs on Google's servers, and Sarvam needs internet too.
- [ ] Bring a headset or clip-on mic. A hall full of teams is loud, and the recogniser hears everyone near the laptop.
- [ ] Check Chrome has a Hindi voice: start a call and listen. If a red note says “No Hindi voice in this browser”, the agent's lines still show on screen; with a Sarvam key the voice comes from Sarvam instead.
- [ ] For a Telugu or Kannada beat: Chrome on a laptop has no Telugu or Kannada voice, so the app shows the line on screen with a note instead of reading it in a Hindi voice. Update Microsoft Edge, open http://localhost:8080 in it, pick తెలుగు and start a call. If you hear the consent line and the mic hears your “అవును”, use Edge for that beat. Otherwise use a Sarvam key, or show the Telugu lines on screen with the sample replies.
- [ ] Sarvam key (optional): run one full call with it on 12 Dec and check the credit left. If it fails at the venue, delete the key from `.env` and run `docker compose up -d`; the app goes back to Chrome's voice.
- [ ] Download the 3-minute YouTube demo as an MP4 onto both laptops, to play if the live demo fails.
- [ ] Print two copies of the application PDF from a rehearsal call. A stamp-ready receipt in a judge's hand makes the “proof” point. Its QR code opens the address the app had when the receipt was made, so a rehearsal printout only checks out on that laptop. For a judge to scan, use the QR code on screen (see “Let a judge scan the QR code”).
- [ ] Decide on the phone line (see Still open). Without a paid account, don't show a ringing phone: show the keypad and say the phone line is built and tested with simulated calls.
- [ ] Optional: install `cloudflared` on the demo laptop and try the judge-scan steps below once at home.
- [ ] Make the deck edits listed below and keep a PDF of the deck on both laptops.
- [ ] Ask the organisers for the Round 3 brief: time limit, judging criteria, projector, power and whether you demo once or at a table.

## Rehearsal checklist

Rehearse with the date frozen at 13 Dec so the agent says exactly what it will say on the day, then remove the freeze before the real demo.

1. In `.env` set `DEMO_TODAY=2026-12-13`, then run `docker compose up -d`. The header shows “Demo date” while it is set. Leave `DEMO_TOOLS` out of `.env`: it is on by default, and the due-date beat needs it.
2. Before each run-through, wipe the data so the first receipt is KKR-0001: `docker compose down -v`, then `docker compose up -d`. The `-v` deletes every receipt, sign-in and the record book, so never run it after a demo whose receipts you want to keep.
3. Open http://localhost:8080 in Chrome and allow the microphone. In the सेटिंग (Settings) tab set “Subtitles under the agent's line” to English. After installing a new version, press Ctrl+Shift+R once so Chrome drops the old page. Keep the zoom at 100% (Ctrl and 0) and press F11 for full screen. At 1024 px and wider the call screen switches to the stage view: a keypad phone on the left, the call's steps across the top, the agent's line in the middle and what was heard on the right. It is sized for a 1366 × 768 projector, so don't zoom in: at 125% in a normal window it drops back to the phone layout.
4. Run the demo script below with a stopwatch: twice by voice, once with typed replies only (the fallback). One person speaks as the caller, the other drives the screen and narrates.
5. Drill a mishear: at the read-back say “ना”, then “जॉब कार्ड गलत है”, then the number again. The agent asks only for the job card and confirms it.
6. Drill the tamper beat until it is quick, and always end on **↩ Undo the change**. A receipt left “tampered” shows red on every check.
7. Drill a keypad call (see “With more time”), so the person at the laptop knows the keys: on the laptop they are on the phone on the left (on a phone screen, behind the ⌨ chip).
8. Drill a restart: during a call run `docker compose restart`. The screen says the call was cut off and whether a receipt was saved; press New call. Sign-ins and the record book survive.
9. On the day, remove `DEMO_TODAY` from `.env` and run `docker compose up -d` again, so receipts carry the real date and time. Check that “Demo date” is gone from the header.

### Let a judge scan the QR code (optional, needs internet)

A phone can't open `localhost`, so for a judge's phone the QR code needs an internet address. Without this, use the check page on the laptop, which makes the same point.

1. Set a helper PIN first, because a tunnel makes the app reachable from anywhere: put `HELPER_PIN=` and 6 or more digits in `.env`, then run `docker compose up -d`. The check page stays open to everyone; everything else asks for the PIN.
2. Run `cloudflared tunnel --url http://localhost:8080` on the laptop and copy the `https://….trycloudflare.com` address it prints.
3. In सेटिंग (Settings), paste it into **Public address** and save. The “QR codes open” tile shows the new address.
4. The QR code on screen now opens the check page on any phone, for new and earlier receipts alike. PDFs keep the address they were made with.
5. The address changes every time cloudflared restarts, so paste the new one each time. Test the scan on mobile data, not on the laptop's Wi-Fi.

## Live demo script for 13 Dec (about 3 minutes)

“कल से” means Monday 14 Dec, which is outside every sample pause, so the happy path stays clean. The agent's answers are copied from a run of the app on 13 Dec.

| Time | You say or do | The agent answers (English subtitles) | Point at |
|---|---|---|---|
| 0:00 | Opening, to the judges: “Every lean season, crores of rural households ask the panchayat for work out loud and go home with nothing in hand. No record means no 15-day clock. Kaam Ki Rasid turns a three-minute call into dated proof, and keeps every clock in the law running after it.” | — | The start screen |
| 0:15 | Press कॉल करें, then say “हाँ” | “Namaste, I am Kaam Ki Rasid. This call will be recorded as proof of your request for work. Shall we start?”, then “Tell me your name, your job card number, who needs work, from which date, and for how many days.” | Nothing is recorded before “haan” |
| 0:25 | “मैं रमेश हूँ, मेरा जॉब कार्ड नंबर बी एच, शून्य पाँच, शून्य शून्य दो, शून्य एक चार, शून्य शून्य एक, बटा दो चार पाँच है। मुझे और मेरी पत्नी सुनीता को कल से चौदह दिन काम चाहिए।” | “Which is your village?” | The live transcript and the fields filling in; only the missing field is asked |
| 0:45 | “रामपुर” | “I heard: Ramesh and Sunita, village Rampur, from Monday, 14 December, for 14 days. Job card: BH-05-002-014-001/245. Is that right?” | Weekday read back; job card read digit by digit |
| 1:00 | “ना, पंद्रह दिन”, then “हाँ”, then “नहीं” | “Okay, 15 days. Is that right?”, “Is anything else wrong?” | Only the corrected field changes |
| 1:10 | (wait) | “Your request is recorded. Receipt number KKR-0001. Hand this application to the panchayat and get it stamped with the date.”, then “Shall we send a copy to the workers' union?” | Receipt number, exact IST time, the PDF with its stamp box and QR code |
| 1:20 | “हाँ” | “A copy has been sent to the union. You should get work by 28 December. We will remind you.” | The 15-day due date is worked out in code, not by a model |
| 1:30 | Press **जाँचें · Check now** on the receipt | The check page: “Genuine receipt. Nothing has changed since it was made.” | No names or numbers on it. The QR code on the paper copy opens this page |
| 1:40 | Open रसीदें (Receipts), press **🧪 Simulate tampering** on KKR-0001, then reload the check page | “Something was changed after this receipt was made.” | Say: “Someone moved the request two days later in the database. That would buy the panchayat two days. The worker's paper copy catches it.” Then press **↩ Undo the change** |
| 2:00 | Press **📞 Due date** (marked *demo · 28 Dec*), say “नहीं” | “Namaste, this is Kaam Ki Rasid calling about your request, receipt number KKR-0001. Did you get work?”, then “You may be eligible for an unemployment allowance.” and “Shall we prepare an allowance application and a complaint letter for you? The union will submit them with you.” | Say: “This button acts as if today were 28 December. The receipt is red now, but nothing is drafted until the worker says yes.” It never promises money |
| 2:25 | “हाँ” | “The allowance application is ready.”, then “The complaint letter is ready and has been sent to the union. Once it is submitted, the law says it should be looked into within seven working days and resolved within fifteen days. We'll call again on 5 January.” | Open the letter: marked DRAFT, the legal basis in a box, the receipt's QR code. The allowance application is on the receipt too. The timeline shows 5 Jan and 12 Jan |
| 2:45 | Close: “Every date in this law now has a clock and a call. Hindi, Odia, Telugu and Kannada. One command, no keys, 303 tests. Add a Sarvam key for Indian-language speech and voices. The same dialogue is wired to a phone line, and the keypad works when speech fails.” Show the repo URL. | — | github.com/sanjucoder-96/kaam-ki-rasid |

- If you have less than 3 minutes, drop the correction at 1:00 (answer “हाँ” to the read-back), then the tamper beat.
- Never answer “हाँ” to the delete question on the demo laptop: it deletes every receipt made in that browser, including KKR-0001.
- If the mic or recogniser fails, tap the sample replies under the phone on the left, or type the lines in Helper & demo controls. They go through the same pipeline; say so out loud.

### With more time

Add these after the core script, in this order.

| Beat | You say or do | The agent answers (English subtitles) |
|---|---|---|
| Farm-season pause | New call, the same request but “बीस दिसंबर से”, then “रामपुर”, “हाँ” | “20 December falls in the farm-season pause. The pause ends on 5 January. Shall I record your request from Wednesday, 6 January?” Say “हाँ”: “Okay, from Wednesday, 6 January, for 14 days.” |
| Keypad | New call. Open the ⌨ chip and press 1. Say “मैं रमेश हूँ, गाँव रामपुर, चौदह दिन काम चाहिए”. Type `05*002*014*001*245#`, then `1412#`, then press 1 | “Say your job card number, one part at a time.”, “From which date do you need work?”, then “I heard: Ramesh, village Rampur, from Monday, 14 December, for 14 days. Job card: BH-05-002-014-001/245. Is that right?” The keypad hint shows what each question expects |
| The complaint clocks | On KKR-0001 press **📞 Complaint · 7 working days** (*demo · 5 Jan 2027*), say “नहीं” | “Namaste, this is Kaam Ki Rasid calling about the complaint for receipt number KKR-0001. Did you get work or the unemployment allowance?”, then “The law says a complaint should be looked into within seven working days. We've noted that this didn't happen. If it isn't resolved by 12 January, the complaint goes to the next higher officer by itself. We'll call again that day.” |
| Escalation | Press **📞 Complaint · 15 days** (*demo · 12 Jan 2027*), say “नहीं” | “It wasn't resolved in fifteen days, so under the law the complaint should go up to the district level. We've drafted a letter to the District Programme Coordinator; the union will help you send it. You can also complain to the district Ombudsperson.” |
| Delete, with a safety net | New call, “हाँ”, press “मेरा डेटा हटाओ”, then say “ना” | “Do you really want to delete all data for this number? Receipts and recordings cannot be brought back. Yes or no?”, then “Okay, nothing has been deleted.” |
| Telugu (or Kannada) | New call. Pick **తెలుగు** before pressing Call (use Edge or a Sarvam key for the voice). Say “అవును”, then “నా పేరు రమేష్, నా భార్య సునీత కూడా. జాబ్ కార్డు నంబర్ AP 03 021 007 015 స్లాష్ 428. మా ఊరు రామాపురం. రేపటి నుండి 14 రోజులు పని కావాలి.”, then “అవును”, then “లేదు” | “నేను విన్నది: రమేష్ మరియు సునీత, ఊరు రామాపురం, 14 డిసెంబర్, సోమవారం నుండి 14 రోజులు. జాబ్ కార్డు: AP-03-021-007-015/428. సరైనదేనా?” (subtitle: “I heard: Ramesh and Sunita, village Ramapuram, from Monday, 14 December, for 14 days …”), then the receipt and a Telugu PDF. Kannada: pick **ಕನ್ನಡ**, “ಹೌದು”, then “ನನ್ನ ಹೆಸರು ರಮೇಶ್, ನನ್ನ ಹೆಂಡತಿ ಸುನೀತಾ ಕೂಡ. ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆ KN 05 012 004 008 ಸ್ಲ್ಯಾಶ್ 317. ನಮ್ಮ ಊರು ರಾಮಪುರ. ನಾಳೆಯಿಂದ 14 ದಿನ ಕೆಲಸ ಬೇಕು.” |
| Switching on request | New Hindi call, “हाँ”, then “Telugu lo matladandi” | “సరే, తెలుగులో మాట్లాడుకుందాం.” (“Okay, let's continue in this language.”), then the request question in Telugu. A Hindi answer after that is still understood, and the call stays Telugu |
| Saying no to the offer | On another receipt press **📞 Due date** (*demo*), say “नहीं”, then “नहीं” again | “Okay, nothing has been prepared or sent. For help, contact the union at 1800 123 0000 or the block office at 1800 456 0000.” The receipt is red, and no allowance PDF or letter appears |

## If the demo slips to 14 Dec or later

From 14 Dec, “कल से” with the Bihar card lands on 15 Dec, the first day of Bihar's sample pause, so the agent adds the pause question. Either answer “हाँ” and present it as the law check, or switch to the Jharkhand card below.

| Demo day | Bihar card (BH) + “कल से” | Jharkhand card (JH) + “कल से” | Any card + “बीस दिसंबर से” |
|---|---|---|---|
| Sun 13 Dec | Mon 14 Dec, due 28 Dec, no pause | Mon 14 Dec, due 28 Dec, no pause | Pause question, moves to 6 Jan (BH) or 11 Jan (JH) |
| Mon 14 Dec | Pause question, moves to 6 Jan | Tue 15 Dec, due 29 Dec, no pause | Pause question, as above |

The Jharkhand line: “मैं रमेश हूँ, मेरा जॉब कार्ड नंबर जे एच, शून्य तीन, शून्य शून्य पाँच, शून्य एक दो, शून्य शून्य एक, बटा तीन एक है। मुझे और मेरी पत्नी सुनीता को कल से चौदह दिन काम चाहिए।” The agent reads it back as JH-03-005-012-001/31.

The dates the agent names later move with the day: on 14 Dec with the Jharkhand card the due date is 29 Dec, and the complaint checks come a day later too. The beats work the same. Avoid “परसों से” with the Bihar card on 13 Dec: it lands on 15 Dec, inside the pause. The sample replies always pick a date outside every pause, whatever the day.

## Venue backup plan

The live demo has one hard dependency, internet for speech recognition. Everything else runs on the laptop, including the check page.

| What goes wrong | What you see | What to do |
|---|---|---|
| The recogniser mishears a name or the job card | Wrong words in the live transcript or the read-back | Say “ना”, name the field (“जॉब कार्ड गलत है”) and repeat it. Tell the judges the read-back exists for exactly this. |
| No internet, or Chrome speech stops | The mic hears nothing or shows an error | Switch to the phone hotspot. Meanwhile tap the sample replies, type the lines in Helper & demo controls, or press the keys on the phone on the left: same pipeline. |
| Microphone blocked | Chrome blocks the mic, or nothing happens on Tap to talk | Lock icon in the address bar, Microphone, Allow, then reload. Always use http://localhost:8080: the mic only works on localhost or https. |
| Loud hall | The agent keeps saying it couldn't hear clearly | Use the headset mic and speak close. After two failed tries the app saves the request as incomplete and offers a callback, which is a feature to show. |
| No Hindi voice | Red note: “No Hindi voice in this browser” | Carry on: the agent's lines and subtitles are on screen. Read them aloud if needed. |
| No Telugu or Kannada voice | Note: “No Telugu voice in this browser — read the screen, open the app in Microsoft Edge …” | Expected in Chrome. Carry on with the lines on screen, or switch to Edge or a Sarvam key before the next call. |
| The agent answers in the wrong language | — | It can't switch by itself any more. Check the language picker before pressing Call, or tap the language chip on the call bar to change it. |
| Sarvam fails or runs out of credit | Note: “Sarvam voice failed — using the browser voice” | Nothing to do mid-call. Before the next demo, remove the key from `.env` and run `docker compose up -d`. |
| The check page is red when it should be green | “Something was changed after this receipt was made.” | The tamper demo was left on: the receipt's button says **↩ Undo the change**. Press it and reload the check page. |
| The due-date button has no “demo” on it | After “नहीं” the agent says “Okay. You should get work by 28 December. We'll call again that day.” and no allowance PDF appears | `DEMO_TOOLS=false` is set somewhere. Remove it from `.env`, run `docker compose up -d`, then press the button again. |
| A judge's phone can't open the QR code | The phone shows “localhost” or can't connect | Show the check page on the laptop instead. For phones, set up the tunnel and public address (“Let a judge scan the QR code”). |
| The tunnel stopped | QR codes open an address that no longer works | Run cloudflared again and paste the new address into Settings. QR codes on screen update; PDFs made earlier keep the old address. |
| The app crashes or restarts | “Call cut off” on screen | Run `docker compose up -d` if it is down, then press New call. Receipts, sign-ins and the record book are kept. |
| Old rehearsal receipts on screen | The new receipt is KKR-0007, not KKR-0001 | Before your slot: `docker compose down -v`, then `docker compose up -d`. This deletes all data. |
| Docker won't start the app | Compose tries to build and download | Start Docker Desktop. If the image is missing, `docker load -i kkr-image.tar`, then `docker compose up -d --no-build`. |
| Port 8080 already in use | “port is already allocated” | `PORT=8090 docker compose up -d`, then open http://localhost:8090. |
| Locked out of the PIN | “Too many wrong PINs” | Run `docker compose restart` (it clears the lock), or wait five minutes. Sign in before going on stage: a sign-in lasts 12 hours. |
| A judge wants to try it on their own phone | The phone can't reach the app | Hand them the laptop and headset. A phone needs the app on an HTTPS address (the tunnel), and the microphone then works there too. |
| The laptop dies | — | Switch to the spare laptop: same image, same script. |
| Nothing works | — | Play the MP4 of the 3-minute video, then pass round the printed application PDF. |

## Questions judges may ask

Each answer matches what the code does today; anything not built yet is said as “next”.

| Question | Answer |
|---|---|
| Is this a real phone call? | The call you saw runs in the browser. The phone line itself is built: the same dialogue answers a Twilio number, by speech or the keypad, in Hindi, Telugu and Kannada, with Odia through Sarvam and recording only after consent. It is tested with simulated calls signed the way Twilio signs them. It isn't on a live Indian number yet: Twilio's free trial only takes calls from a few verified numbers and blocks recording, and an Indian number needs an Indian provider with business KYC. |
| Why Telugu and Kannada? | The pilot is in Bihar, but the law is national and the dialogue isn't tied to one language. Each language is one file of lines (`lang/te.py`, `lang/kn.py`) plus the words the extractor knows, and a call keeps the language it started in. The Telugu and Kannada lines still need a native speaker's review before any field use. |
| What if the AI gets a date or a number wrong? | The model only proposes fields. Dates, the 15-day deadline, pause windows and every later deadline are plain code, and every field is read back with the weekday. The caller corrects one field at a time. |
| Can a receipt be faked or changed later? | Every receipt, recording and check-in answer is a line in a record book where each line's fingerprint covers the one before. The QR code on the paper copy opens a check page that turns red if anything was changed after the receipt was made, even if someone rewrote the whole book. It shows whether something changed, not who changed it; it is tamper-evident, not a legal signature. |
| What happens after the 15 days? | The app keeps time on the rest of the Act: the allowance paid within 15 days of falling due, a complaint looked into within 7 working days and resolved within 15 (or it goes up a level), an appeal within 45 days, wages within 15 days with compensation after day 16. A check-in call follows the complaint and wage clocks, and the letters are drafted for the union to check. |
| Is the letter legal advice? | No. Each letter is marked DRAFT, prints the section it relies on, and goes to the union, which checks it and submits it with the worker. States fill in details such as forms and who hears appeals. |
| Does it work offline? | No. Speech recognition needs internet: Google's in zero-key mode, Sarvam's with a key. Receipts, PDFs, deadlines and the check page run on our own server. |
| Is the receipt legally valid? | It is dated evidence of when the worker asked: the recording, the exact time and an application ready for the panchayat's stamp. The stamped copy is the official acknowledgement; the receipt helps the worker get it and shows the date if they don't. |
| How do you stop fake requests? | Today: consent on record, the caller's number, a job-card format check and every detail read back. On the phone line the number comes from the phone network. Next: union helpers reviewing requests with their own accounts. |
| What about privacy? | Nothing is recorded before “haan”. OTP, PIN and bank digits are blanked. The union gets a copy only on “haan”. “Mera data hatao” deletes everything after a spoken “are you sure?”. The check page shows no names or numbers. A helper PIN guards the dashboard. |
| What does it cost? | About ₹10 per request, including the call, check-ins and SMS (our estimate, in the deck), at Indian telephony rates. On Twilio's list prices a 3-minute call with speech recognition is roughly ₹30 (our estimate), which is why the launch plan uses an Indian provider. |
| How solid is it? | 303 automated tests, failure paths included, and it starts with one command and no keys. The phone-line tests check signatures against Twilio's own library. |

## Deck text edits

The GitHub, YouTube and Wispr Flow lines are already filled in [the deck PDF](Kaam-Ki-Rasid-pitch-deck.pdf). These lines no longer match the build; slide numbers are from that PDF. If you get a live phone number working, say so on slides 9 and 16 instead of “simulated calls”.

| Slide | Now says | Change to |
|---|---|---|
| 1 (title) | WISPR × SCALER HACKATHON · ROUND 2 · LIVELIHOODS | WISPR × SCALER HACKATHON · FINAL ROUND · LIVELIHOODS |
| 6 (Solution) | 07 Check-ins: 5 days before and on the due date: “Kaam mila?” No work: an allowance request. | Keep it, and add a step: 08 Every clock: complaint, appeal and wage deadlines, each followed by a call, with draft letters for the union. |
| 8 (Proof) | Receipts by village, coloured by status, with check-in calls, recordings and PDFs. | Add: A QR code on every receipt opens a page that shows whether anything changed after it was made. |
| 8 (Proof) | A one-page application in Devanagari or Odia, | A one-page application in the worker's script (Devanagari, Odia, Telugu or Kannada), |
| 9 (Why voice) | Odia callers hear Odia and get an Odia PDF: | Odia, Telugu and Kannada callers hear their language and get a PDF in its script. A call keeps its language unless the caller asks to switch. |
| 9 (Why voice) | The prototype runs the same call in a browser, and a real phone number comes next. | The prototype runs the call in a browser, and the same dialogue is wired to a phone line, tested with simulated calls. A live number comes next. |
| 10 (When things go wrong) | “मेरा डेटा हटाओ”: Deletes every request, recording, file and SMS for that phone number. | Asks “are you sure?” first. On “haan” it deletes every request, recording, file and SMS for that phone number. |
| 10 (When things go wrong) | Each of these paths is covered by the prototype's 95 automated tests. | Each of these paths is covered by the prototype's 303 automated tests. Add a row: Speech fails on a number → the keypad: 1 for yes, 2 for no, digits for days, dates and the job card. |
| 11 (What it runs on) | Speech recognition: Hindi or Odia · Sarvam AI saaras:v4, which detects Odia · voices: Chrome's Hindi voice · bulbul:v3, Hindi and Odia · Understanding: rules for Hindi, Bhojpuri and Odia | Speech recognition: Hindi, Odia, Telugu or Kannada (always the call's language) · Sarvam AI saaras:v4 in the call's language · voices: the browser's voice for the call's language · bulbul:v3 in all four · Understanding: rules for Hindi, Bhojpuri, Odia, Telugu and Kannada |
| 11 (What it runs on) | (no phone row) | Add a row: Phone line (optional) · Default: the call in the browser · With keys: Twilio, speech and keypad, Odia through Sarvam · If it fails: the browser call |
| 14 (Go to market, Dec 2026) | Phone number and SMS, helper login, Odia review, one union partner. | Live phone number and SMS, separate helper accounts, Odia review, one union partner. |
| 15 (Risks, Privacy) | Consent comes first, OTP and PIN digits are blanked, and data stays on our server. Login before real use. | Consent comes first, OTP and PIN digits are blanked, data stays on our server, and a helper PIN guards the dashboard. Separate helper accounts before real use. |
| 16 (Status, Works today) | 15-day due date, check-in calls and an allowance-request PDF | 15-day due date, check-in calls and an allowance-request PDF, then every later deadline in the Act with draft letters. Add: A QR code on every receipt that shows whether it was changed. Add: A keypad fallback, and a phone line tested with simulated calls |
| 16 (Status, Works today) | Starts with docker compose up and no keys; 95 automated tests | Starts with docker compose up and no keys; 303 automated tests. Add: Helper PIN for the dashboard, and a spoken “are you sure?” before any delete |
| 16 (Status, Works today) | A full voice call in Hindi or Odia; Bhojpuri-style phrasing understood · Farm-season pause check for Bihar, Jharkhand and Odisha | A full voice call in Hindi, Odia, Telugu or Kannada; Bhojpuri-style phrasing understood · Farm-season pause check for six states (sample dates) |
| 16 (Status, Next) | A real phone number, with SMS and WhatsApp delivery | A live Indian phone number, with SMS and WhatsApp delivery |
| 16 (Status, Next) | More languages, and the Odia lines reviewed by a native speaker | More languages, and the Odia, Telugu and Kannada lines reviewed by native speakers |
| 16 (Status, Next) | Login and access control for unions and helpers | Separate accounts and access control for each union and helper |
| 17 (footer) | Team Read My Lips · Wispr × Scaler Hackathon, Round 2 | Team Read My Lips · Wispr × Scaler Hackathon, Final round |

Keep the Wispr Flow line only if it is true for your team: graders read the deck text, so every line should match the code.

## Still open

- **Round 3 brief.** The format, time limit and judging criteria are not public; the hackathon page says each round's criteria come when it opens. Fit the script and deck to them once you have it.
- **A live phone number.** The code is done and tested with simulated Twilio calls. Twilio's free trial can run it for incoming calls from up to five verified numbers (75 minutes in all; a call ends after 10 minutes or 10 webhook steps, so keep a demo call short): set `TWILIO_AUTH_TOKEN` and `PUBLIC_URL`, leave `TWILIO_ACCOUNT_SID` empty, and point the number's Voice URL at `/phone/voice` (or `/phone/voice?lang=te` for a Telugu-only number, which skips the language menu and saves one step). Recording, calling workers back and Odia need an account upgraded from the trial (identity details, a card and a starting balance). Either way the tunnel must run at the venue. Twilio's Telugu and Kannada speech recognition hasn't been tried on a live call. Twilio's list prices: about $1.15 a month for a US number and about $0.05 a minute to an Indian mobile, plus speech recognition. Whether to spend on it is your call; the demo works without it.
- **Telugu and Kannada lines.** Drafted for the prototype, not by native speakers. Give [native-review-te-kn.md](native-review-te-kn.md) to a Telugu speaker and a Kannada speaker; it lists every line with its English, plus the new Hindi and Odia lines.
- **New Hindi and Odia lines.** The phone hints, the complaint, escalation and wage lines, the new offer lines and the letters are new, and the Odia ones in particular need a native speaker's check. The union should check the letters' legal wording before real use.
- **Sarvam mode.** Not tested with a real key. Run one full call with your key on 12 Dec if you plan to use it.
- **Real microphone and a phone camera.** Tested with typed replies, and the QR codes were read back with a barcode decoder, not a phone. Your rehearsals cover both.
