<div align="center">

# काम की रसीद · Kaam Ki Rasid

*Voice-first receipts for rural job-guarantee work — in Hindi, Bhojpuri, Magahi, Maithili and Odia.*

Wispr × Scaler Hackathon, Round 2 · Theme: Livelihoods and small business · Team Read My Lips

[![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![JavaScript](https://img.shields.io/badge/JavaScript-no_build_step-F7DF1E?logo=javascript&logoColor=black)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
[![Web Speech API](https://img.shields.io/badge/Web_Speech_API-hi--IN_%7C_or--IN-4285F4?logo=googlechrome&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API)
[![Sarvam AI](https://img.shields.io/badge/Sarvam_AI-saaras_v4_%7C_bulbul_v3-6C47FF)](https://www.sarvam.ai/)
[![SQLite](https://img.shields.io/badge/SQLite-storage-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Docker](https://img.shields.io/badge/Docker-compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![fpdf2](https://img.shields.io/badge/fpdf2-HarfBuzz_%2B_Noto-B22222)](https://py-pdf.github.io/fpdf2/)
[![Voice](https://img.shields.io/badge/Voice-Hindi_%7C_Bhojpuri_%7C_Magahi_%7C_Maithili_%7C_Odia-E65100)](#when-things-go-wrong)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](#license)

Kaam Ki Rasid is a voice agent, rules engine and receipts dashboard that turns a spoken request for job-guarantee work into *dated, recorded proof*. Every recorded request gets a receipt number, an exact IST timestamp and a one-page application in the worker's own script. Every legal deadline is worked out in code and followed up with a call.

</div>

---

## The Problem

The rural job-guarantee law (VB-G RAM G Act, 2025, which replaced MGNREGA) gives every household up to 125 days of work a year, to be provided within 15 days of asking. But a deadline is only as strong as the proof of when you asked. A worker in rural Bihar, Jharkhand or Odisha has a basic phone and speaks Hindi, Bhojpuri, Magahi, Maithili or Odia. That worker too often asks at the panchayat and leaves with nothing on paper. There is no date and no record, so nothing shows when the 15 days run out and nothing supports an allowance request. *A voice call that ends in a dated receipt* makes the request itself the evidence. The 15-day clock then starts from a date the worker can prove.

## The Solution

Kaam Ki Rasid sits on the worker's side of the counter. The worker speaks, and the agent extracts names, job card, village, start date and days. It reads everything back, with dates spoken with the weekday and the job card read digit by digit. It checks the state's farm-season pause. Only then does it save the request: audio, transcript, fields, exact IST time and a receipt ID that is never reused. It makes a one-page application in the worker's own script with a blank box for the panchayat's dated stamp. It works out the legal due date *in plain code, not in a model*, and calls back to check. If work never came, it drafts the unemployment-allowance request and never promises money. This prototype simulates the phone call in a mobile web app. The screen is only for helpers and demos.

## Key Features

| | |
|---|---|
| 🗣️ *Voice-only by design* | Built for a basic phone. Every step works by voice, and the screen is only for helpers and demos |
| 🌐 *Five languages, one dialogue* | Hindi, Bhojpuri, Magahi and Maithili go through the Hindi model with replies in simple Hindi. Odia switches every prompt and the PDF to Odia script |
| 🔢 *Mixed-language numbers and dates* | “chaudah”, “fourteen”, “चौदह”, “ଚଉଦ” and “14” are all 14. “agle Somvar”, “kal” and “पहली दिसंबर” become exact dates, always read back with the weekday |
| ✅ *Consent before capture* | Recording starts only after “haan”. “na” ends the call and saves nothing |
| 🔁 *Read-back + one-field correction* | Every field is read back, the job card digit by digit. “nahi, pandrah din” changes only the days |
| 🌾 *Farm-season pause check* | State comes from the job-card prefix (BH / JH / OR). If the start date falls inside a pause window, the agent offers the day after the pause ends |
| 🧾 *Never-reused receipts* | Audio, transcript, fields, exact IST time and a receipt ID like KKR-0001 that is never reused |
| 📄 *Stamp-ready application* | One-page PDF in Devanagari or Odia with a blank box for the panchayat's dated stamp, a WhatsApp-style preview, and an upload for a photo of the stamped copy |
| ⏳ *Legal deadline in plain code* | Due date = the later of (request date + 15 days) and the start date, with a countdown. Computed in rules.py, never by a model |
| 📞 *Check-in calls* | Simulated calls 5 days before and on the due date. On “haan” the days worked are logged (green) |
| ⚖️ *Allowance draft, no promises* | No work by the due date → an unemployment-allowance request PDF plus union and block-office numbers. The agent says only what the worker may be entitled to |
| 🧭 *Graceful failure* | Unclear audio re-asks only that field. After two failed tries the request is saved as incomplete and a union volunteer's callback is offered |
| 🔒 *OTP / PIN / bank redaction* | Never asked for. If spoken, the caller is warned and the digits are blanked in the stored transcript |
| 🗑️ *“मेरा डेटा हटाओ”* | Deletes every request, recording, file and SMS for that phone number, then ends the call |
| 🗺️ *Village-level dashboard* | Receipts in green / amber / red / grey, a per-village summary showing which villages' requests are being ignored, and the SMS outbox |
| 🔑 *Zero-key mode* | No API keys needed: Chrome speech + rule-based extractor. Sarvam AI and any OpenAI-compatible LLM are optional, with automatic fallback |

## Architecture

```mermaid
flowchart LR
    Worker["Worker<br/>(basic phone)"] -->|speech| Voice["voice.js<br/>mic · endpointing · recording"]
    Voice -->|audio| STT["Speech-to-text<br/>Chrome hi-IN · or-IN<br/>or Sarvam saaras:v4"]
    STT -->|transcript| Dialogue["dialogue.py<br/>call state machine"]
    Dialogue <--> NLU["Extractor<br/>nlu/ rules + optional LLM"]
    Dialogue <--> Rules["rules.py<br/>validation · due date · pauses"]
    Dialogue --> PDF["pdfgen.py<br/>Devanagari / Odia PDFs"]
    Dialogue --> Store[("SQLite + media<br/>kkr-data volume")]
    PDF --> Store
    Store --> Dashboard["Receipts dashboard<br/>villages · check-ins"]
    Dialogue -->|reply text| TTS["Text-to-speech<br/>browser voice<br/>or Sarvam bulbul:v3"]
    TTS -->|spoken reply| Worker
```


## Call Flow

```mermaid
sequenceDiagram
    autonumber
    participant W as Worker (phone)
    participant B as Backend (FastAPI)
    participant N as Extractor
    participant R as rules.py
    participant S as SQLite + media
    participant U as Union

    W->>B: Call · POST /api/calls
    B-->>W: consent prompt · Shuru karein?
    W->>B: haan
    B-->>W: naam, job card, kab se, kitne din?
    W->>B: spoken request (STT transcript)
    B->>N: extract fields
    N-->>B: names, job card, village, start date, days
    B-->>W: read-back with weekday · Sahi hai?
    W->>B: haan
    B->>R: validate · pause window · due date
    R-->>B: due = later of (request + 15 days, start)
    opt start date inside a farm-season pause
        B-->>W: offer the day after the pause ends
        W->>B: haan
    end
    B->>S: audio, transcript, fields, IST time, KKR-0001, PDF
    B-->>W: rasid number · Copy mazdoor union ko bhejein?
    W->>B: haan
    B->>U: copy of the application
    B-->>W: due date · Hum yaad dilayenge
    Note over W,B: check-in calls 5 days before and on the due date
```

## Technology

| Layer | Choice |
|---|---|
| Frontend | Plain HTML/CSS/JS mobile web app with no build step. 1.5 s endpointing, 8 s no-speech timeout, call recording |
| Backend | Python + FastAPI. Call state machine, routes, file serving, Sarvam proxy |
| Speech-to-text | Web Speech API hi-IN / or-IN (Chrome → Google's speech service) · with a key: *Sarvam AI* saaras:v4, auto-detects Odia |
| Text-to-speech | Browser speechSynthesis Hindi voice · with a key: *Sarvam AI* bulbul:v3 Hindi and Odia voices |
| Field extraction | Rule-based extractor (backend/app/nlu/) · with a key: *Sarvam-105B* or any OpenAI-compatible model, with rules filling the gaps |
| Validation | Plain code (rules.py): job card = two letters + digit groups · start date within the next 60 days · 1–125 days · at least one name |
| Documents | fpdf2 + HarfBuzz shaping + bundled Noto fonts (Devanagari, Odia) · PDF thumbnails with pypdfium2 |
| Storage | SQLite + files in the kkr-data Docker volume |
| Deployment | Docker Compose locally · any Docker host with HTTPS |

If a Sarvam or LLM call fails, the app falls back to the browser voice and the rules for that call.

## Repository Structure


kaam-ki-rasid/
├── docker-compose.yml       One command: docker compose up
├── Dockerfile
├── .env.example             Optional keys and settings
├── backend/
│   ├── requirements.txt
│   └── app/
│       ├── main.py          FastAPI routes, file serving, Sarvam proxy
│       ├── dialogue.py      Call state machine: consent → request → read-back → pause → proof → deadline; check-ins
│       ├── prompts.py       Every agent line in Devanagari, Hinglish, English and Odia
│       ├── rules.py         Validation, due date, farm-season pause windows (plain code)
│       ├── nlu/             Rule-based extractor: normalise, numbers, dates, job card, names, village, transliteration
│       ├── llm.py           Optional LLM extraction (Sarvam-105B / OpenAI-compatible)
│       ├── speech.py        Optional Sarvam STT / TTS
│       ├── pdfgen.py        Application + allowance PDFs (Devanagari / Odia) and thumbnails
│       └── store.py         SQLite + media files
├── frontend/                Plain HTML/CSS/JS mobile web app (no build step)
│   └── js/
│       ├── voice.js         Speech in/out, 1.5 s endpointing, 8 s no-speech, call recording
│       └── app.js           Call screen, read-back, receipt, dashboard, settings
└── docs/
    └── demo-script.md       3-minute video script


## Quick Start

```bash
# 1. Boot (no API keys, no .env file needed)
docker compose up

# 2. Open Chrome (laptop or Android) → http://localhost:8080
#    allow the microphone → press  कॉल करें · Call

# 3. Port 8080 busy? Pick another
PORT=8090 docker compose up              # → http://localhost:8090

# 4. Optional: switch on Sarvam AI voices + extraction
cp .env.example .env                     # set SARVAM_API_KEY
docker compose up


- **Zero-key mode** uses Chrome's built-in Hindi speech recognition and voice. It also uses a rule-based extractor written for Hindi, Hinglish, Bhojpuri-style phrasing and Odia.
- **Needs internet.** Chrome's speech recognition runs on Google's servers.
- **Use `localhost`.** Browsers only allow the microphone on `https://` or `http://localhost`.
- **No microphone?** Type or tap every reply in the **Helper & demo controls** panel. Typed replies go through the same pipeline as speech.

## Tests

95 tests cover the extractor, every call path in this README, the PDF generator and the HTTP API.

```bash
cd backend
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt pytest

# Extractor: numbers, dates, job cards, names, villages, yes/no in Hindi · Bhojpuri · Odia
# Dialogue: every call path in this README, failure paths included
# PDF generator + HTTP API
pytest -q                                                    # 95 tests


## Deployment

Any Docker host with HTTPS works, because the browser microphone needs HTTPS.

| Component | Host | Why |
|---|---|---|
| App (FastAPI + web app, one container) | *Render* / any Docker host | Single Dockerfile, and HTTPS is built in, which the browser mic requires |
| Receipts, recordings, PDFs | Persistent disk at /data | Without one, data resets when the service restarts |
| API keys | Host environment variables | All optional. The app runs without them |

Render: *New → Web Service* → this repo → *Docker* runtime → port 8000 → add any keys as environment variables.

## Environment Variables

All optional. Put them in a .env file next to docker-compose.yml (see .env.example) or export them in your shell.

| Variable | Default | What it does |
|---|---|---|
| PORT | 8080 | Host port |
| SARVAM_API_KEY | — | Turns on Sarvam STT and TTS, and Sarvam-105B extraction unless LLM_API_KEY is set |
| SARVAM_STT_MODEL | saaras:v4 | Sarvam speech-to-text model |
| SARVAM_TTS_MODEL | bulbul:v3 | Sarvam text-to-speech model |
| SARVAM_TTS_SPEAKER | priya | Sarvam voice (falls back to the model's default if not valid) |
| SARVAM_LLM_MODEL | sarvam-105b | Sarvam chat model used for extraction |
| LLM_PROVIDER | auto | auto, sarvam, openai (any OpenAI-compatible API) or none |
| LLM_API_KEY | — | Key for an OpenAI-compatible API |
| LLM_BASE_URL | https://api.openai.com/v1 | Base URL of that API |
| LLM_MODEL | — | Model name (required with LLM_API_KEY) |
| SEED_SAMPLE_DATA | true | Adds three labelled SAMPLE receipts (green / amber / red) on first start |
| DEMO_TODAY | — | Freezes “today” (YYYY-MM-DD) for a demo recording |
| TIMEZONE | Asia/Kolkata | Time zone for receipts |
| SARVAM_BASE_URL | https://api.sarvam.ai | Sarvam API address (advanced) |
| SARVAM_STT_MODE | transcribe | Sarvam speech-to-text mode (advanced) |
| SARVAM_STT_AUTODETECT | true | Let Sarvam detect Hindi or Odia speech (advanced) |
| LLM_TIMEOUT_SECONDS | 8 | Seconds to wait for the LLM before the rules take over (advanced) |
| DATA_DIR | /data | Where receipts and recordings are stored. Set in the Docker image; change only when running without Docker |
| FRONTEND_DIR | /app/frontend | Where the web app's files are. Set in the Docker image; change only when running without Docker |

## Sarvam AI Mode (optional)

Zero-key mode is enough for a demo. Sarvam mode is closer to how this would run in the field. It adds server-side speech-to-text that auto-detects Odia, Hindi and Odia voices, and LLM extraction with the rules as a backstop.

### Set-up

1. Get a Sarvam AI API key.
2. cp .env.example .env and set SARVAM_API_KEY.
3. docker compose up. Speech-to-text switches to saaras:v4, text-to-speech to bulbul:v3 (voice priya) and extraction to sarvam-105b.
4. Optional: to extract with another model instead, set LLM_API_KEY and LLM_MODEL. Also set LLM_BASE_URL for any OpenAI-compatible API other than OpenAI.

*Design invariant.* The model only proposes fields. Validation, due dates and pause windows are plain code in rules.py, and the rules fill any gaps the model leaves. Nothing is guessed: only what was said is filled in, and the read-back lets the worker correct any single field. The LLM gets 8 s (LLM_TIMEOUT_SECONDS) before the rules take over.

## The Call, Step by Step

Agent lines are spoken in Devanagari, with Hinglish/English subtitles on screen.

| # | Step | What the agent says | What the code does |
|---|---|---|---|
| 1 | *Consent* | “Namaste, main Kaam Ki Rasid hoon. Yeh baat aapki kaam ki maang ke saboot ke liye record hogi. Shuru karein?” | “na” ends the call and saves nothing. The call recording starts only after “haan”. |
| 2 | *Request* | “Apna naam, job card number, kin logon ko, kis tareekh se aur kitne din kaam chahiye, bataiye.” | Shows the live transcript and extracts names (with relations such as पत्नी), job card, village, start date and days. The phone number comes from caller ID. Missing fields are asked one at a time, e.g. “Aapka gaon kaunsa hai?” |
| 3 | *Read-back* | “Maine suna: Ramesh aur Sunita, gaon Rampur, 1 December, Mangalvar, se 14 din.” The job card is read one group at a time, digit by digit, then “Sahi hai?” | Each field is shown with an icon, and the job card is drawn as form boxes. On “na” the agent asks “Kya galat hai?” and re-asks only that field. “nahi, pandrah din” changes only the days and reads them back. |
| 4 | *Farm-season check* | “… ko kheti ke mausam ki rok hai. Yeh rok … ko khatam hogi. Kya … se maang darj kar doon?” | If the start date falls in the state's pause window (state comes from the job card prefix: BH / JH / OR), the agent offers the day after the pause ends. |
| 5 | *Proof* | “Maang record ho gayi, rasid number KKR-0001. Yeh aavedan panchayat mein dein aur tareekh wali mohar lagwayein.” then “Copy mazdoor union ko bhejein?” | Saves the audio, transcript, fields, exact IST time and a receipt ID that is never reused. Makes a one-page PDF in Devanagari or Odia with a blank stamp box, shows a WhatsApp-style preview (with Share/Download) and an upload button for a photo of the stamped copy. The copy goes to the union only on “haan”. |
| 6 | *Deadline* | “8 December tak kaam milna chahiye. Hum yaad dilayenge.” | Due date = the later of (request date + 15 days) and the start date. A countdown is shown. |
| 7 | *Check-ins* | “Kaam mila?” | Dashboard buttons simulate the call 5 days before the due date and on it. On “haan” it asks and logs the days worked (green). On “na” on the due date it says “Aapko berozgari bhatta mil sakta hai”, drafts an allowance-request PDF and gives the union and block-office numbers. It never promises money (red). |

## When Things Go Wrong

| Situation | Behaviour |
|---|---|
| *Noise / too quiet / unclear transcript* | “Aawaz saaf nahi aayi, thoda paas aakar dobara boliye” and that field alone is asked again. After two failed tries the request is saved as *incomplete* and a union volunteer's callback is offered. |
| *Job card not understood twice* | Offers a photo of the job card before giving up. The photo is attached to the application, marked “to be checked”. |
| *Accents and dialects* | Bhojpuri, Magahi and Maithili go through the Hindi model, and the reply is in simple Hindi. The extractor knows forms like “हमार नाम … ह”, “हम … बानी” and “काम चाहीं”. The read-back catches errors. |
| *Odia* | When the transcript is in Odia script, every prompt switches to Odia and the PDF is printed in Odia script. Sarvam mode auto-detects Odia speech. In browser mode, tap the language chip, which also switches recognition to or-IN (or falls back to Hindi if Chrome lacks it). |
| *Mixed languages and numbers* | “chaudah”, “fourteen”, “चौदह”, “ଚଉଦ” and “14” are all 14. “ek tareekh”, “1st December”, “पहली दिसंबर”, “agle Somvar”, “kal” and “ଡିସେମ୍ବର 1 ରୁ” become exact dates. When the month is unclear the next matching date is chosen, and it is always read back with the weekday. |
| *Misheard input* | Nothing is guessed. Only what was said is filled in, and a correction changes only that field. |
| *Silence* | After 8 s with no speech the question is repeated once. After a second silence the call ends, a “call us back” SMS is sent (simulated; see the SMS outbox) and nothing is saved. |
| *Off-topic or unsupported language* | Explains what the service does and gives the union's number. |
| *OTP / PIN / bank details* | Never asked for. If the caller says them, the agent warns them and the digits are blanked out in the stored transcript. |
| *“मेरा डेटा हटाओ”* | Deletes every request, recording, file and SMS for that phone number and ends the call. |

## Screens

| Screen | What's on it |
|---|---|
| 📱 *Call* | Phone-style call bar, the agent's line with subtitles, the caller's live transcript, a big tap-to-talk mic (stops after 1.5 s of silence), the read-back panel and the receipt |
| 🧾 *Receipts* | Per-village summary (which villages' requests are being ignored). Each receipt is green (work given), amber (waiting), red (overdue) or grey (incomplete). Also check-in call buttons, PDFs, recordings and the SMS outbox |
| ⚙️ *Settings* | Each state's farm-season pause dates (labelled sample dates), union and block-office contacts, sample caller ID, auto-listen, subtitles and voice speed |

## The Rules in the Code

| Rule | Value | Source |
|---|---|---|
| Work per household per year | up to *125 days* | VB-G RAM G Act, 2025 (replaced MGNREGA) |
| Deadline to provide work | *15 days* | VB-G RAM G Act, 2025 |
| Farm-season pause | up to *60 days* a year | Notified by each state |

In code, the due date is the later of (request date + 15 days) and the start date.

The pause windows below are *sample dates, labelled as such in **Settings*. Replace them with each state's notification.

| State | Job-card prefix | Sample pause windows |
|---|---|---|
| Bihar | BH | 1–31 Jul · 15 Dec–5 Jan |
| Jharkhand | JH | 5–31 Jul · 20 Dec–10 Jan |
| Odisha | OR | 25 Jun–20 Jul · 10–31 Dec |

The agent says only what a worker *may* be entitled to. The allowance PDF states that the allowance depends on the rules and on officials' decisions.

## Privacy and Safety

Built into every call:

•  *Consent first.* Nothing is recorded before “haan”. On “na”, nothing is stored.
•  *Sharing is opt-in.* A copy goes to the union only on an explicit “haan”.
•  *No secrets.* OTPs, PINs and bank details are never requested, and are blanked out if spoken.
•  *Right to delete.* “mera data hatao” deletes everything for that phone number. The dashboard can delete single receipts.
•  *No location leaks.* Uploaded photos are re-encoded, which strips location metadata.
•  *Stored locally.* Receipts, recordings and files stay in the Docker volume on the machine running the app. Speech recognition itself runs on Google's servers in browser mode, or on Sarvam's with a key.

▎ ⚠️ This prototype has *no login*. Put authentication in front of it before using it with real workers.

## API

| Route | What it does |
|---|---|
| POST /api/calls | Start a call |
| POST /api/calls/{id}/turn | One turn: {transcript, confidence, peak, event} |
| /api/calls/{id}/language · /photo · /hangup | Language chip · job-card photo · hang up |
| GET /api/requests | Receipts with the village summary and the SMS outbox |
| GET /api/requests/{id}/files/{file} | application.pdf, application.png, allowance.pdf, stamped, jobcard, audio-N |
| POST /api/requests/{id}/audio · /stamped | Call recording · stamped-copy photo |
| GET / PUT /api/settings | Pause dates, contacts, caller ID, voice options |
| POST /api/stt · POST /api/tts | Sarvam proxy |
| GET /api/health | Health check |

## The Demo (3 Beats, ~3 minutes)

1. *Happy path.* Press *कॉल करें · Call, say “haan”, then speak a request (or tap a sample reply in **Helper & demo controls*). The agent reads it back with the weekday and records it as KKR-000N. It shows the one-page application with its stamp box and the countdown to the due date.
2. *Farm-season pause.* Give a start date inside a sample pause window, e.g. “20 दिसंबर से” with a Bihar BH job card (the helper panel suggests one). The agent names the pause and offers the day after it ends.
3. *Due-date check-in.* Open *Receipts, press **📞 Due date* on a receipt and answer “नहीं”. The receipt turns red, and the allowance-request PDF appears with union and block-office numbers. Answer “हाँ … 10 दिन” instead and it turns green with the days logged.

*Helper & demo controls* also has Simulate unclear audio, Simulate 8 s silence, “मेरा डेटा हटाओ” and a job-card photo upload. Sample replies always carry valid dates and go through the same pipeline as speech. Set DEMO_TODAY to freeze “today” for a recording. docs/demo-script.md has the full 3-minute script.

## Known Limitations & What's Next

| Today (prototype) | Next |
|---|---|
| A *simulated* phone call in the browser, not telephony | The same dialogue behind an IVR or a voice-agent number |
| Browser speech recognition varies by device and accent | Sarvam mode, which is closer to how this would run in the field |
| Odia prompts drafted for this prototype | Review by a native Odia speaker |
| Pause dates, union and block-office numbers are samples | Each state's notified pause dates and real contacts |
| No authentication or multi-user access control | Login and access control before use with real workers |

## License

MIT for the code. The fonts (Noto Sans, Noto Sans Devanagari, Noto Sans Oriya, Tiro Devanagari Hindi, IBM Plex Mono) are under the SIL Open Font License 1.1.

<div align="center">

Built with ❤ by Team Read My Lips for the Wispr × Scaler Hackathon · Livelihoods and small business · [sarvam.ai](https://www.sarvam.ai) · [Noto fonts](https://fonts.google.com/noto)

</div>
