# 3-minute demo video script

Rules from the dashboard: the video can be **public or unlisted**, must be **at most 3:00**, and must show the
product working. Record the screen in **Chrome**, with the mic close and other tabs closed. Set subtitles to
**English** (the `Aa` chip) so judges who don't read Devanagari can follow. Do one practice run first.

| Time | Screen | What you say / do |
|---|---|---|
| 0:00–0:15 | Start screen | Voice-over: “Every lean season, crores of rural households ask the panchayat for job-guarantee work out loud — and go home with nothing in hand. No record means no 15-day clock, no allowance, nothing to complain with. Kaam Ki Rasid turns a three-minute call into dated proof.” |
| 0:15–0:22 | Terminal → browser | Run `docker compose up` and open `localhost:8080`. “No keys, one command.” |
| 0:22–0:30 | Press **कॉल करें** | Agent: consent line. Say **“हाँ”**. |
| 0:30–0:50 | Request | Say: **“मैं रमेश हूँ, मेरा जॉब कार्ड नंबर बी एच, शून्य पाँच, शून्य शून्य दो, शून्य एक चार, शून्य शून्य एक, बटा दो चार पाँच है। मुझे और मेरी पत्नी सुनीता को <a date 2–3 days ahead> से चौदह दिन काम चाहिए।”** Point at the live transcript and at the fields filling in. |
| 0:50–0:58 | Village asked alone | Agent: “आपका गाँव कौन-सा है?” Say **“रामपुर”**. |
| 0:58–1:15 | Read-back | Agent reads it back, with the job card digit by digit. Say **“ना, पंद्रह दिन”** → “ठीक है, 15 दिन। सही है?” → **“हाँ”** → “और कुछ ग़लत है?” → **“नहीं”**. “Only the field you correct changes.” |
| 1:15–1:35 | Proof | The receipt stamps itself: KKR number, IST time, WhatsApp-style PDF preview. Agent: “कॉपी मज़दूर यूनियन को भेजें?” → **“हाँ”** → “… तक काम मिलना चाहिए। न मिले, तो यूनियन के साथी को बताइए।” |
| 1:35–1:50 | Open the PDF | One-page application in Devanagari with the blank box for the panchayat's dated stamp. Show the **📷 Stamped copy** upload. |
| 1:50–2:20 | **Receipts** tab | Village summary (“which villages are being ignored”) and the green/amber/red receipts. Press **📞 Due date** on your new receipt → “काम मिला?” → **“नहीं”** → “आपको बेरोज़गारी भत्ता मिल सकता है। क्या हम आपके लिए भत्ते का आवेदन और शिकायत की चिट्ठी बना दें?” → **“हाँ”** → the card turns red and the allowance PDF and complaint letter open. “It never promises money, and drafts nothing without a yes.” |
| 2:20–2:45 | Robustness, fast | New call → in **Helper & demo controls** press *Simulate unclear audio* (“आवाज़ साफ़ नहीं आई…”). Tap the language chip → Odia (or Telugu, Kannada) prompts. Optionally say a date inside the farm-season pause to show the offer. |
| 2:45–3:00 | Close | “Works on any Chrome with no keys. Add a Sarvam key for Indic speech-to-text, an Odia voice and LLM extraction. Built by voice with Wispr Flow.” Show the repo URL. |

If the recogniser mishears the job card, keep recording: say **“ना”** → **“जॉब कार्ड गलत है”** and repeat it. That
shows the read-back doing its job. If the live mic fails on the day, tap the sample replies under the phone on the left:
they go through the same pipeline. Say on camera that you are doing this.

To make the deadline match the Round 1 example (request on 23 November → work due 8 December), start the app with
`DEMO_TODAY=2026-11-23 docker compose up`, and say 1 December as the start date.

For the live final on 13 December, use [final-round-playbook.md](final-round-playbook.md) instead: it has the lines to
say on that day (“कल से” lands on Monday 14 December, outside every sample pause), a rehearsal checklist and a backup
plan for the venue.

Since version 1.4.0 the due-date call drafts nothing until the worker agrees. After **“नहीं”** (no work) the card
turns red and the agent asks once: “क्या हम आपके लिए भत्ते का आवेदन और शिकायत की चिट्ठी बना दें?” Answer **“हाँ”** to
show the allowance application and the complaint letter, or **“नहीं”** to end the call with nothing drafted.

The language chip no longer switches by itself: pick the language (हिंदी, ଓଡ଼ିଆ, తెలుగు, ಕನ್ನಡ) before pressing
**कॉल करें**, or tap the chip during a call. For a Telugu or Kannada take in Chrome without a key, the lines show on
screen with a note; record that take in Microsoft Edge, or with a Sarvam key, to hear them.
