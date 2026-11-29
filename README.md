# काम की रसीद · Kaam Ki Rasid

**A rural worker asks for job-guarantee work by voice and gets dated, recorded proof.**

Wispr × Scaler Hackathon, Round 2 · Theme: **Livelihoods and small business** · Team **Read My Lips**

A worker on a basic phone in rural Bihar, Jharkhand or Odisha speaks a request in Hindi, Bhojpuri, Magahi,
Maithili or Odia. Kaam Ki Rasid reads it back, records it with a receipt number and exact time, makes a
one-page application in the worker's script with a box for the panchayat's dated stamp, works out the date
work is legally due (15 days), and calls back to check. The prototype simulates that phone call in a
mobile web app. The screen is only for helpers and demos — every step works by voice.

---

## Run it

```bash
docker compose up
```

Open **http://localhost:8080** in **Chrome** (laptop or Android), allow the microphone, press **कॉल करें · Call**.

- No API keys and no `.env` file are needed. With no keys the app uses Chrome's built-in Hindi speech
  recognition and voice, and a rule-based extractor written for Hindi, Hinglish, Bhojpuri-style phrasing and Odia.
- Chrome's speech recognition runs on Google's servers, so the browser needs internet.
- Use `localhost`: browsers only allow the microphone on `https://` or `http://localhost`.
- No microphone? Every reply can be typed or tapped in the **Helper & demo controls** panel. Typed replies go
  through the same pipeline as speech.
- Port busy? Run `PORT=8090 docker compose up` and open http://localhost:8090.

## What happens on a call

| # | Step | What the agent says (spoken in Devanagari; Hinglish/English subtitles on screen) | What the code does |
|---|------|------|------|
| 1 | Consent | “Namaste, main Kaam Ki Rasid hoon. Yeh baat aapki kaam ki maang ke saboot ke liye record hogi. Shuru karein?” | “na” ends the call and saves nothing. The call recording starts only after “haan”. |
| 2 | Request | “Apna naam, job card number, kin logon ko, kis tareekh se aur kitne din kaam chahiye, bataiye.” | Shows the live transcript and extracts names (with relations such as पत्नी), job card, village, start date and days. The phone number comes from caller ID. Missing fields are asked one at a time, e.g. “Aapka gaon kaunsa hai?” |
| 3 | Read-back | “Maine suna: Ramesh aur Sunita, gaon Rampur, 1 December, Mangalvar, se 14 din.” The job card is read one group at a time, digit by digit, then “Sahi hai?” | Each field is shown with an icon, and the job card is drawn as form boxes. On “na” the agent asks “Kya galat hai?” and re-asks only that field. “nahi, pandrah din” changes only the days and reads them back. |
| 4 | Farm-season check | “… ko kheti ke mausam ki rok hai. Yeh rok … ko khatam hogi. Kya … se maang darj kar doon?” | If the start date falls in the state's pause window (state comes from the job card prefix: BH/JH/OR), the agent offers the day after the pause ends. |
| 5 | Proof | “Maang record ho gayi, rasid number KKR-0001. Yeh aavedan panchayat mein dein aur tareekh wali mohar lagwayein.” then “Copy mazdoor union ko bhejein?” | Saves the audio, transcript, fields, exact IST time and a receipt ID that is never reused. Makes a one-page PDF in Devanagari or Odia with a blank stamp box, shows a WhatsApp-style preview (with Share/Download) and an upload button for a photo of the stamped copy. The copy goes to the union only on “haan”. |
| 6 | Deadline | “8 December tak kaam milna chahiye. Hum yaad dilayenge.” | Due date = the later of (request date + 15 days) and the start date. A countdown is shown. |
| 7 | Check-ins | “Kaam mila?” | Dashboard buttons simulate the call 5 days before the due date and on it. On “haan” it asks and logs the days worked (green). On “na” on the due date it says “Aapko berozgari bhatta mil sakta hai”, drafts an allowance-request PDF and gives the union and block-office numbers. It never promises money (red). |

### When things go wrong

| Situation | Behaviour |
|---|---|
| Noise / too quiet / unclear transcript | “Aawaz saaf nahi aayi, thoda paas aakar dobara boliye” and that field alone is asked again. After two failed tries the request is saved as **incomplete** and a union volunteer's callback is offered. |
| Job card not understood twice | Offers a photo of the job card before giving up. The photo is attached to the application, marked “to be checked”. |
| Accents and dialects | Bhojpuri, Magahi and Maithili go through the Hindi model, and the reply is in simple Hindi. The extractor knows forms like “हमार नाम … ह”, “हम … बानी” and “काम चाहीं”. The read-back catches errors. |
| Odia | When the transcript is in Odia script, every prompt switches to Odia and the PDF is printed in Odia script. Sarvam mode auto-detects Odia speech. In browser mode, tap the language chip, which also switches recognition to `or-IN` (or falls back to Hindi if Chrome lacks it). |
| Mixed languages and numbers | “chaudah”, “fourteen”, “चौदह”, “ଚଉଦ” and “14” are all 14. “ek tareekh”, “1st December”, “पहली दिसंबर”, “agle Somvar”, “kal” and “ଡିସେମ୍ବର 1 ରୁ” become exact dates. When the month is unclear the next matching date is chosen, and it is always read back with the weekday. |
| Misheard input | Nothing is guessed. Only what was said is filled in, and a correction changes only that field. |
| Silence | After 8 s with no speech the question is repeated once. After a second silence the call ends, a “call us back” SMS is sent (simulated, see the SMS outbox) and nothing is saved. |
| Off-topic or unsupported language | Explains what the service does and gives the union's number. |
| OTP / PIN / bank details | Never asked for. If the caller says them, the agent warns them and the digits are blanked out in the stored transcript. |
| “मेरा डेटा हटाओ” | Deletes every request, recording, file and SMS for that phone number and ends the call. |

### Screens

- **Call**: phone-style call bar, the agent's line with subtitles, the caller's live transcript, a big tap-to-talk
  mic (it stops after 1.5 s of silence), the read-back panel and the receipt.
- **Receipts**: per-village summary (which villages' requests are being ignored), each receipt coloured green (work
  given), amber (waiting), red (overdue) or grey (incomplete), check-in call buttons, PDFs, recordings, and the SMS outbox.
- **Settings**: each state's farm-season pause dates (labelled sample dates), union and block-office contacts, sample
  caller ID, auto-listen, subtitles and voice speed.

## Voice and AI stack (downstream dependencies)

| Layer | Default (no keys) | With keys |
|---|---|---|
| Speech-to-text | Browser Web Speech API, `hi-IN` / `or-IN` (Chrome → Google speech service) | **Sarvam AI** `saaras:v4` (`/speech-to-text`, auto-detects Odia) |
| Text-to-speech | Browser `speechSynthesis` Hindi voice | **Sarvam AI** `bulbul:v3` (Hindi and Odia voices) |
| Field extraction | Rule-based extractor (`backend/app/nlu/`) | LLM: **Sarvam-105B**, or any OpenAI-compatible model. Rules fill any gaps. |
| Validation | Plain code (`backend/app/rules.py`): job card is two letters plus digit groups; start date within the next 60 days; 1–125 days; at least one name | same |
| Documents | fpdf2 + HarfBuzz shaping + bundled Noto fonts (Devanagari, Odia), PDF thumbnails with pypdfium2 | same |
| Storage | SQLite and files in the `kkr-data` Docker volume | same |

If a Sarvam or LLM call fails, the app falls back to the browser voice and the rules for that call.

## Environment variables

All optional. List them in a `.env` file next to `docker-compose.yml` (see `.env.example`) or export them in your shell.

| Variable | Default | Purpose |
|---|---|---|
| `PORT` | `8080` | Host port |
| `SARVAM_API_KEY` | — | Turns on Sarvam STT and TTS, and Sarvam-105B extraction unless `LLM_API_KEY` is set |
| `SARVAM_STT_MODEL` | `saaras:v4` | Sarvam speech-to-text model |
| `SARVAM_TTS_MODEL` | `bulbul:v3` | Sarvam text-to-speech model |
| `SARVAM_TTS_SPEAKER` | `priya` | Sarvam voice (falls back to the model's default if not valid) |
| `SARVAM_LLM_MODEL` | `sarvam-105b` | Sarvam chat model used for extraction |
| `LLM_PROVIDER` | `auto` | `auto`, `sarvam`, `openai` (any OpenAI-compatible API) or `none` |
| `LLM_API_KEY` | — | Key for an OpenAI-compatible API |
| `LLM_BASE_URL` | `https://api.openai.com/v1` | Base URL of that API |
| `LLM_MODEL` | — | Model name (required with `LLM_API_KEY`) |
| `SEED_SAMPLE_DATA` | `true` | Adds three labelled SAMPLE receipts (green / amber / red) on first start |
| `DEMO_TODAY` | — | Freezes “today” (YYYY-MM-DD) for a demo recording |
| `TIMEZONE` | `Asia/Kolkata` | Time zone for receipts |
| `SARVAM_BASE_URL` | `https://api.sarvam.ai` | Sarvam API address (advanced) |
| `SARVAM_STT_MODE` | `transcribe` | Sarvam speech-to-text mode (advanced) |
| `SARVAM_STT_AUTODETECT` | `true` | Let Sarvam detect Hindi or Odia speech (advanced) |
| `LLM_TIMEOUT_SECONDS` | `8` | Seconds to wait for the LLM before the rules take over (advanced) |
| `DATA_DIR` | `/data` | Where receipts and recordings are stored. Set in the Docker image; change only when running without Docker |
| `FRONTEND_DIR` | `/app/frontend` | Where the web app's files are. Set in the Docker image; change only when running without Docker |

## The rules in the code

- Up to **125 days** of work per household per year and a **15-day** deadline for providing work, from the
  rural employment guarantee law (VB-G RAM G Act, 2025, which replaced MGNREGA).
- States notify **farm-season pauses** of up to 60 days a year. The dates in Settings are **samples labelled as such**:
  Bihar 1–31 Jul and 15 Dec–5 Jan, Jharkhand 5–31 Jul and 20 Dec–10 Jan, Odisha 25 Jun–20 Jul and 10–31 Dec.
  Replace them with the state's notification.
- The agent says only what a worker **may** be entitled to, and the allowance PDF states that the allowance depends on
  the rules and on officials' decisions.

## Privacy and safety

- Consent comes before anything is recorded. On “na”, nothing is stored.
- Copies are shared with the union only on an explicit “haan”.
- OTPs, PINs and bank details are never requested, and are blanked out if spoken.
- “mera data hatao” deletes everything for that phone number. The dashboard can delete single receipts.
- Uploaded photos are re-encoded, which strips location metadata.
- Data stays in the Docker volume on the machine running the app. This prototype has no login, so put
  authentication in front of it before using it with real workers.

## Demo tips

- **Helper & demo controls** has tap-to-send sample replies for every step. Their dates are always valid and they go
  through the same pipeline as speech. There are also buttons for “Simulate unclear audio”, “Simulate 8 s silence”,
  “मेरा डेटा हटाओ” and a job-card photo upload.
- To show the farm-season check, say a start date inside a sample pause window (e.g. “20 दिसंबर से” for a Bihar `BH`
  job card). The helper panel suggests one.
- To show check-ins, open **Receipts** and press **📞 Due date** on a receipt, then answer “नहीं” (red, allowance
  PDF) or “हाँ … 10 दिन” (green).
- `docs/demo-script.md` has a 3-minute video script.

## API (for the curious)

`POST /api/calls` starts a call. `POST /api/calls/{id}/turn` takes `{transcript, confidence, peak, event}`.
`/language`, `/photo` and `/hangup` are also available. `GET /api/requests` returns receipts with a village summary
and the SMS outbox. Other routes: `GET /api/requests/{id}/files/{application.pdf|application.png|allowance.pdf|stamped|jobcard|audio-N}`,
`POST /api/requests/{id}/audio|stamped`, `GET|PUT /api/settings`, `POST /api/stt`, `POST /api/tts` (Sarvam proxy) and
`GET /api/health`.

## Tests

```bash
cd backend
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt pytest
pytest -q
```

95 tests cover the extractor (numbers, dates, job cards, names, villages, yes/no in Hindi, Bhojpuri and Odia), every
call path above, the PDF generator and the HTTP API.

## Project layout

```
docker-compose.yml   Dockerfile   .env.example
backend/app/
  main.py         FastAPI routes, file serving, Sarvam proxy
  dialogue.py     the call state machine (consent → request → read-back → pause → proof → deadline; check-ins)
  prompts.py      every agent line in Devanagari, Hinglish, English and Odia
  rules.py        validation, due date, farm-season pause windows (plain code)
  nlu/            rule-based extractor: normalise, numbers, dates, job card, names, village, transliteration
  llm.py          optional LLM extraction (Sarvam-105B / OpenAI-compatible)
  speech.py       optional Sarvam STT/TTS
  pdfgen.py       application and allowance PDFs (Devanagari/Odia) and thumbnails
  store.py        SQLite + media files
frontend/          plain HTML/CSS/JS mobile web app (no build step)
  js/voice.js     speech in/out, 1.5 s endpointing, 8 s no-speech, call recording
  js/app.js       call screen, read-back, receipt, dashboard, settings
```

## Known limitations

- This is a **simulated** phone call in a browser, not telephony. A real launch would put the same dialogue behind an
  IVR or a voice-agent number.
- Browser speech recognition quality varies by device and accent. Sarvam mode is closer to how this would run in the field.
- The Odia prompts were drafted for this prototype and need review by a native speaker.
- Pause dates, union and block-office numbers are samples.
- There is no authentication or multi-user access control.

## Deploy (optional)

Any Docker host with HTTPS works (the microphone needs HTTPS). On Render, for example: New → Web Service → this repo →
Docker runtime → port 8000 → add any keys as environment variables. Without a persistent disk, data resets when the
service restarts.

## Licence

MIT for the code. The fonts (Noto Sans, Noto Sans Devanagari, Noto Sans Oriya, Tiro Devanagari Hindi, IBM Plex Mono)
are under the SIL Open Font License 1.1.
