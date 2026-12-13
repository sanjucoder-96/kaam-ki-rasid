<div align="center">

# काम की रसीद · Kaam Ki Rasid

Voice-first receipts for rural job-guarantee work — in Hindi, Bhojpuri, Magahi, Maithili, Odia, Telugu and Kannada.

Built for *India Runs on Voice* (Scaler × Wispr Flow) · Final round · Theme: Livelihoods and small business · Team Read My Lips

*[▶ Demo video (3 min)](https://youtu.be/KbGw2zaIuYk)* · *[Round 2 pitch deck (PDF)](docs/Kaam-Ki-Rasid-pitch-deck.pdf)* · *[GitHub repository](https://github.com/sanjucoder-96/kaam-ki-rasid)* · *[Run it in one command](#quick-start)*

[![India Runs on Voice](https://img.shields.io/badge/India_Runs_on_Voice-Final_round-FF5722)](https://hackos.scaler.com/wispr/)
[![Tests](https://img.shields.io/badge/tests-1077_passing-2EA44F)](#tests)
[![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![JavaScript](https://img.shields.io/badge/JavaScript-no_build_step-F7DF1E?logo=javascript&logoColor=black)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
[![Web Speech API](https://img.shields.io/badge/Web_Speech_API-hi--IN_%7C_or--IN_%7C_te--IN_%7C_kn--IN-4285F4?logo=googlechrome&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API)
[![Sarvam AI](https://img.shields.io/badge/Sarvam_AI-saaras_v4_%7C_bulbul_v3-6C47FF)](https://www.sarvam.ai/)
[![SQLite](https://img.shields.io/badge/SQLite-storage-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Docker](https://img.shields.io/badge/Docker-compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![fpdf2](https://img.shields.io/badge/fpdf2-HarfBuzz_%2B_Noto-B22222)](https://py-pdf.github.io/fpdf2/)
[![Voice](https://img.shields.io/badge/Voice-Hindi_%7C_Bhojpuri_%7C_Magahi_%7C_Maithili_%7C_Odia_%7C_Telugu_%7C_Kannada-E65100)](#when-things-go-wrong)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](#license)

Kaam Ki Rasid is a voice agent, rules engine and receipts dashboard that turns a spoken request for job-guarantee work into dated, recorded proof. Every recorded request gets a receipt number, an exact IST timestamp and a one-page application in the worker's own script, with a QR code anyone can scan to check it was never changed. Every legal deadline in the Act is worked out in code and followed up with a call, and the same dialogue can answer a real phone line, with the keypad as a fallback.

</div>

> [!IMPORTANT]
> **Judges: please read this before testing by voice.**
>
> Running `docker compose up` with no keys starts **zero-key mode**, where speech recognition uses Chrome's built-in Web Speech service. It is a general-purpose recogniser and may mishear rural Hindi, Bhojpuri, Magahi and Maithili phrasing, names, and long job-card numbers—especially in a noisy room. **A wrong transcript in this mode comes from the browser's recogniser, not from Kaam Ki Rasid.** The live transcript on the call screen shows exactly what the browser heard, and the read-back is there to catch errors. Validation, due dates, receipts and PDFs work the same way in both modes.
>
> - **Best test:** Add a Sarvam AI key (one line in `.env`; see [Sarvam AI Mode](#sarvam-ai-mode-recommended)). Speech-to-text then uses Sarvam's `saaras:v4`, which is built for Indian languages and handles dialects, code-mixing and noisy audio. Replies use Sarvam's `bulbul:v3` voices, and extraction uses `sarvam-105b` with the rules as a backstop.
> - **No key?** Tap the sample replies or type in **Helper & demo controls**. Typed replies go through the same pipeline as speech, so every step can be checked without the browser's recogniser.
> - **Short on time?** Watch the [3-minute demo video](https://youtu.be/KbGw2zaIuYk).

## Contents

[For Judges and Code Auditors](#for-judges-and-code-auditors) · [The Problem](#the-problem) · [The Solution](#the-solution) · [How It Meets the Judging Criteria](#how-it-meets-the-judging-criteria) · [Submission Checklist](#submission-checklist) · [Key Features](#key-features) · [Architecture](#architecture) · [Call Flow](#call-flow) · [Technology](#technology) · [Repository Structure](#repository-structure) · [Quick Start](#quick-start) · [Sarvam AI Mode](#sarvam-ai-mode-recommended) · [Tests](#tests) · [Deployment](#deployment) · [Environment Variables](#environment-variables) · [The Call, Step by Step](#the-call-step-by-step) · [When Things Go Wrong](#when-things-go-wrong) · [Screens](#screens) · [The Rules in the Code](#the-rules-in-the-code) · [Privacy and Safety](#privacy-and-safety) · [API](#api) · [The Demo](#the-demo-3-beats-3-minutes) · [Built by Voice with Wispr Flow](#built-by-voice-with-wispr-flow) · [Known Limitations & What's Next](#known-limitations--whats-next) · [Team](#team) · [License](#license)

---

## For Judges and Code Auditors

| Question | Short answer | Read |
|---|---|---|
| How is it built? | FastAPI + SQLite backend, plain-JS frontend with no build step. A state machine (`dialogue.py`) runs the call; a rule-based extractor works in five scripts with no key; an optional LLM only fills gaps and is re-validated by code; every legal date is computed in `rules.py`; receipts are sealed in a SHA-256 hash chain. | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| What if Sarvam, the LLM, Twilio or the network fails? | Every dependency is optional and time-boxed (Sarvam 6 s web / 2.5 s phone, LLM 8 s / 2 s, whole request incl. retries). Past the limit the browser voice / recogniser, the rules or the keypad carry on; our own speech-to-text failure is never counted against the caller. With no keys the whole flow still works. | [docs/FALLBACKS.md](docs/FALLBACKS.md) |
| How fast is it? | Measured server-side with `backend/tools/bench_turns.py` (rules only, 30 calls): a call turn p50 **4.7 ms** (p95 6.0 ms); making the receipt (save + seal + PDF) p50 **462 ms**. The LLM is called only when the rules left a gap. | [docs/LATENCY.md](docs/LATENCY.md) |
| How is it tested? | `cd backend && python -m pytest -q`: **1,079 tests** (1,077 pass with no setup; 2 need a PostgreSQL URL and skip without one), no keys or network, about 2 minutes, independent of the date they are run. | [docs/TESTING.md](docs/TESTING.md) |
| Can it scale past one laptop? | One setting each: `DATABASE_URL` (PostgreSQL; **the whole test suite passes on PostgreSQL 16**), `REDIS_URL` (PIN lockout and sign-outs shared by every instance), `BACKGROUND_JOBS=rq` (RQ worker with retries), `/metrics` for Prometheus with a provisioned Grafana dashboard, and `TELEPHONY_PROVIDER` (Twilio, or Exotel for Indian numbers). Every one falls back safely, and `docker compose -f docker-compose.yml -f deploy/docker-compose.scale.yml up` starts the whole stack. | [docs/SCALING.md](docs/SCALING.md) |
| Does it hold up under load? | `backend/tools/soak_test.py` against the real server on PostgreSQL + Redis with three workers: **1,000 simultaneous simulated callers for 10 minutes, 21,230 of 21,230 calls completed, every receipt present once and exact, the record book verifying over 21,665 lines**, 1,851 calls a minute. On one shared 4-core machine the callers' p95 was 4.9 s, above the 1 s target (a quiet probe caller saw 0.6 s). | [docs/PRODUCTION-READINESS.md](docs/PRODUCTION-READINESS.md#sustained-load-v1120) |
| What if Redis, PostgreSQL, a worker or a provider dies mid-load? | `backend/tools/chaos_test.py` injects 11 failures under load and audits every receipt afterwards: **latest full pass, on v1.15.0: 54 of 54 checks passed; in every scenario each completed call has exactly one receipt holding what was said, and the record book verifies.** Its findings were fixed and re-run: a database outage mid-turn sending calls to "call back" (45, then 0), an older copy of a call answering around a Redis outage (16 failed calls on v1.13.0, 2 on v1.14.0, 0 of 712 on v1.15.0), turns queuing behind a hanging LLM (29 slow turns, then 6). | [docs/PRODUCTION-READINESS.md](docs/PRODUCTION-READINESS.md#full-pass-on-1150) |
| Where is all the evidence in one place? | Before/after architecture, every bug found and fixed, security scans, database and Redis checks, load and failure results, known limitations and production blockers, deploy and roll back, and a score out of 100 awarded only for verified work. | [docs/ENGINEERING-REPORT.md](docs/ENGINEERING-REPORT.md) |
| Is it safe for real workers' data? | Consent first, nothing stored before a yes, PIN sessions (HMAC, rate-limited), local-only without a PIN, signed phone webhooks, redaction of OTP/bank/Aadhaar, delete with an untraceable tombstone, tamper-evident record book. | [docs/PRODUCTION-READINESS.md](docs/PRODUCTION-READINESS.md) |
| Which real situations does it handle? | 40+ scenarios (card kept by the sarpanch, farm pause, no work by the due date, wages unpaid, confused or silent caller, Sarvam down, forged webhook ...), each with the test that proves it. | [docs/SCENARIOS.md](docs/SCENARIOS.md) |
| How are answers understood? | Token-level word lists in five scripts, plus whole-reply phrases ("go ahead", "who are you?", "I need work", "hello, can you hear me?") matched only at the questions they answer, so "not ready" or "go to the panchayat" can never become a yes. | [docs/PHRASE-MATCHING.md](docs/PHRASE-MATCHING.md) |
| What changed last? | v1.15.0: the last failure-test finding fixed: just after Redis returns, an older copy of a call says "try again" for a few seconds while the newest copy is written back (`STALE_COPY_WAIT_SECONDS`), then answers anyway so no call is stuck; a full failure pass on v1.15.0. v1.14.0: two findings of the failure tests fixed and re-run: with Redis away, an instance holding an older copy of a call answers "try again" instead of answering from it (the call screen sends back a change counter, `seq`); at most `LLM_MAX_INFLIGHT` LLM requests at once, so a hanging LLM no longer queues turns. v1.13.0: failure injection under load (11 scenarios, JSON report); a turn an outage cuts short is undone and answered "try again" (found by it); Prometheus alert rules with unit tests; dependency and static security scans; [engineering report](docs/ENGINEERING-REPORT.md). v1.12.0: measured 1,000 simultaneous simulated callers for 10 minutes (21,230 of 21,230 calls completed, every receipt exact; soak test with a JSON report) and added a failure-injection tool (chaos test); a table-full bug the soak found is fixed; PDFs off the receipt's critical path (`PDF_MODE`), circuit breakers for the LLM and Sarvam, PostgreSQL reconnect, duplicate Twilio webhooks answered once, outages answer 503 "try again". v1.11.0: calls in Redis (shared by instances, survive restarts, never evicted), idempotent turns and one receipt per call. v1.10.0: PostgreSQL option, Redis sign-in state, RQ background jobs, Prometheus metrics and Grafana, Twilio + Exotel telephony seam. v1.9.0: architecture with diagrams, real-world scenarios, production readiness, virtual load test. v1.8.x: whole-reply phrases, mid-call "who are you?" and "hello, can you hear me?", date-independent tests. | [CHANGES.md](CHANGES.md) |

## The Problem

The rural job-guarantee law (VB-G RAM G Act, 2025, which replaced MGNREGA) gives every household up to 125 days of work a year, to be provided within 15 days of asking. But a deadline is only as strong as the proof of when you asked. A worker in rural Bihar, Jharkhand or Odisha has a basic phone and speaks Hindi, Bhojpuri, Magahi, Maithili or Odia. That worker too often asks at the panchayat and leaves with nothing on paper. There is no date and no record, so nothing shows when the 15 days run out and nothing supports an allowance request. A voice call that ends in a dated receipt makes the request itself the evidence. The 15-day clock then starts from a date the worker can prove.

| Figure | What it shows |
|---|---|
| *39%* | of job-card households who wanted work in 2020–21 did not get a single day of it<sup>1</sup> |
| *7%* | of households, on average, ever worked the full 100 days the old law guaranteed<sup>2</sup> |
| *15.99 crore* | households were registered for job-guarantee work in 2024–25<sup>3</sup> |

Official numbers can't show this gap, because they only count the demand that was written down.

<sub>1. Azim Premji University, NREGA Consortium and CORD, survey of 2,000 households in four states (2021). 2. IndiaSpend in The Wire (Jan 2025). 3. PIB factsheet on MGNREGA (Aug 2025).</sub>

## The Solution

Kaam Ki Rasid sits on the worker's side of the counter. The worker speaks, and the agent extracts names, job card, village, start date and days. It reads everything back, with dates spoken with the weekday and the job card read digit by digit. It checks the state's farm-season pause. Only then does it save the request: audio, transcript, fields, exact IST time and a receipt ID that is never reused. It makes a one-page application in the worker's own script with a blank box for the panchayat's dated stamp. It works out the legal due date in plain code, not in a model, and calls back to check. If work never came, it drafts the unemployment-allowance request and never promises money. In this prototype the call runs in a mobile web app, and the same dialogue is wired to a real phone line through Twilio (tested with simulated, signed calls; not yet on a live number). The screen is only for helpers and demos.

## How It Meets the Judging Criteria

### Voice-first experience

•  *The whole request is spoken.* Consent, the request, corrections and check-ins all work by voice, as on a basic phone. The screen is only for helpers and demos.
•  *Every safeguard is spoken.* Nothing is recorded before “haan”. Every field is read back, with dates given their weekday and the job card read digit by digit, and “nahi, pandrah din” changes only the days.
•  *The voice is the proof.* Consent and the caller's own words are stored with the exact IST time, next to the receipt number.
•  *Failures get a spoken next step.* Unclear audio re-asks only that field. Silence, off-topic answers and a spoken OTP each have their own reply.
•  *The keypad when speech fails.* 1 for yes, 2 for no, and the days, start date and job card can be typed, on the call screen and on the phone line.

### India relevance

•  *Built for job-card holders in rural Bihar, Jharkhand and Odisha, and now Andhra Pradesh, Telangana and Karnataka.* Hindi, Bhojpuri, Magahi and Maithili go through the Hindi model with replies in simple Hindi. Odia, Telugu and Kannada work end to end, down to the PDF, the letters and the check page.
•  *A call keeps its language.* An answer in another script is understood but never switches the call. Only the worker asking (“Telugu lo matladandi”, “ಕನ್ನಡದಲ್ಲಿ ಮಾತಾಡಿ”) or the helper's language menu changes it.
•  *Numbers and dates as people say them.* “chaudah”, “fourteen”, “चौदह”, “ଚଉଦ”, “పద్నాలుగు”, “ಹದಿನಾಲ್ಕು” and “14” are all 14. “agle Somvar” and “पहली दिसंबर” become exact dates.
•  *The law's dates in plain code.* 1–125 days, the 15-day due date, each state's farm-season pause and the unemployment-allowance request, then every later clock in the Act (allowance payment, complaint, appeal, wages) on a timeline, with draft letters where the worker needs one.
•  *Paper the panchayat can stamp.* A one-page application in Devanagari, Odia, Telugu or Kannada with a box for the dated stamp. The helper enters the official receipt date to replace the provisional call date.
•  *What happens at the counter.* “पंचायत ने आवेदन नहीं लिया” on a check-in gets the law and, on a yes, the same application for the block Programme Officer plus a refusal complaint. “कार्ड मुखिया जी के पास है” no longer ends the call: the worker leaves with a dated receipt, the helper adds the number later, and a letter asks the block office to return the card. The allowance is said in rupees (“at least 1050 rupees”), worked out from the state's wage rate.

### Working product

•  *One command, no keys.* docker compose up runs the whole app. Sarvam AI and any OpenAI-compatible LLM are optional, with automatic fallback.
•  *1,079 automated tests* cover the extractor, the whole-reply phrases (each tested both ways), every call path in this README (failure paths included), confused and “say again” answers in all four languages, the time limits on Sarvam and the LLM, the PDF generator, the HTTP API, the helper sign-in, the server's safety checks, the record book, every deadline and letter, the phone line, and the language lock in all four languages.
•  *Every outside service fails safely.* A failed Sarvam or LLM call never stops a call: the app carries on with the browser voice and the rules.
•  *Privacy built in.* Consent first, OTP and PIN blanking, opt-in sharing, “मेरा डेटा हटाओ” with a spoken confirmation, and an optional helper PIN for the dashboard.
•  *Proof anyone can check.* Each PDF carries a QR code. The check page it opens turns red if the receipt was changed after it was made, and shows no names or numbers.

### Market, costs and go-to-market

The [pitch deck](docs/Kaam-Ki-Rasid-pitch-deck.pdf) covers the market, the cost and availability risk of each dependency, and the go-to-market plan. In short:

•  *Market:* 15.99 crore registered households.
•  *Cost:* about ₹10 per request, including the phone call, check-ins and SMS (our estimate).
•  *Pilot:* one workers' union in Bihar, about 5,000 job-card households, starting January 2027, before the lean season.
•  *Who pays:* grants and CSR for the pilot, then states and unions.

## Submission Checklist

| Rule | Status |
|---|---|
| Main task done by speaking | ✅ The whole request, read-back, correction and check-in run by voice |
| One working flow, easy to start, no required secret keys | ✅ docker compose up, zero-key mode by default |
| Demo video, 3 minutes or less | ✅ [YouTube demo](https://youtu.be/KbGw2zaIuYk) · script in [docs/demo-script.md](docs/demo-script.md) |
| Pitch deck as a text-readable PDF | ✅ [docs/Kaam-Ki-Rasid-pitch-deck.pdf](docs/Kaam-Ki-Rasid-pitch-deck.pdf) (Round 2 deck; the final-round deck is submitted separately) |
| Public repository | ✅ This repo |

## Key Features

| Feature | What it does |
|---|---|
| 🗣️ *Voice-only by design* | Built for a basic phone. Every step works by voice, and the screen is only for helpers and demos |
| 🌐 *Seven languages, one dialogue* | Hindi, Bhojpuri, Magahi and Maithili go through the Hindi model with replies in simple Hindi. Odia, Telugu and Kannada have every prompt, PDF, letter and check page in their own script. A call keeps the language it started in: an answer in another script is understood but never switches it. Only the worker asking (“తెలుగులో మాట్లాడండి”, “Kannada please”, “हिंदी में बोलिए”) or the helper's language menu changes it |
| 🔢 *Mixed-language numbers and dates* | “chaudah”, “fourteen”, “चौदह”, “ଚଉଦ”, “పద్నాలుగు”, “ಹದಿನಾಲ್ಕು” and “14” are all 14. “agle Somvar”, “kal” and “पहली दिसंबर” become exact dates, always read back with the weekday |
| ✅ *Consent before capture* | Recording starts only after “haan”. “na” ends the call and saves nothing |
| 🔁 *Read-back + one-field correction* | Every field is read back, the job card digit by digit. “nahi, pandrah din” changes only the days |
| 🌾 *Farm-season pause check* | State comes from the job-card prefix (BH / JH / OR / AP / TS / KN), or from the call's language when there is no job card. If the start date falls inside a pause window, the agent offers the day after the pause ends |
| 🧾 *Never-reused receipts* | Audio, transcript, fields, exact IST time and a receipt ID like KKR-0001 that is never reused |
| 📄 *Stamp-ready application* | One-page PDF in Devanagari, Odia, Telugu or Kannada with a blank box for the panchayat's dated stamp, a preview of the page, and an upload for a photo of the stamped copy |
| ⏳ *Legal deadline in plain code* | Allocation deadline = 15 days after the later of the official application receipt date and the requested start date. Until official acknowledgment, use the call date as a provisional substitute. Computed in rules.py, never by a model |
| 📞 *Check-in calls* | Calls 5 days before and on the due date, then at each later deadline (simulated in the browser, or real ones on the phone line). On “haan” the days worked are logged (green) |
| ⚖️ *Allowance draft, only on a yes* | No work by the due date → the receipt turns red and the agent asks once: “Kya hum aapke liye bhatte ka aavedan aur shikayat ki chitthi bana dein?” Only “haan” drafts them. “Na”, “rehne do”, cancel, silence or hanging up drafts nothing, and the agent gives the union and block-office numbers. The agent says only what the worker may be entitled to |
| ⏰ *Every clock in the Act* | After the due date the app keeps time on the rest of the law: the allowance is paid within 15 days of falling due (Sec. 11), a complaint is looked into within 7 working days and resolved within 15 or goes up a level by itself (Sch. I para 28), an appeal is filed within 45 days and decided within 30, and wages are paid within 15 days of the muster roll closing, with 0.05% a day compensation after day 16 (Sch. II para 6). The complaint and wage clocks each get a check-in call, and every date shows on the receipt's timeline. A complaint letter is drafted only if the worker says “haan” to it. “No” at the 15-day check drafts a letter to the district level, “no” at the wage check drafts a wage claim, and an appeal can be drafted from the dashboard. Every letter is marked DRAFT for the union to check, with the legal basis printed on it |
| 🔏 *Receipts anyone can check* | Every receipt, recording, check-in answer and complaint date is a line in a hash-chained record book. The PDF carries a QR code and a short fingerprint. Scanning it opens a public check page that says green (unchanged) or red (changed after it was made), and shows no names or numbers. **Simulate tampering** on the dashboard shows the red case |
| ☎️ *A real phone line (optional)* | With Twilio settings, the same dialogue answers a real phone number: Hindi, Telugu and Kannada through Twilio's speech recognition or the keypad, Odia through Sarvam, with a “press 1 for Hindi …” menu when the line takes more than one language. The call is recorded only after consent, kept with the receipt, fingerprinted and deleted from Twilio. Helpers can call a worker back and place real check-in calls, and a live panel shows each call as it happens. Every webhook's Twilio signature is checked |
| ⌨️ *Keypad fallback* | On the phone line and on the call screen: 1 for yes, 2 for no, and the days, the start date (1 4 1 2 # is 14 December) and the job card (a * between groups) can be typed. Names and the village still need speech |
| 🧭 *Graceful failure* | Unclear audio re-asks only that field. After two failed tries the request is saved as incomplete and a union volunteer's callback is offered |
| 🤔 *“Samajh nahi aaya” is never a no* | “समझ नहीं आया”, “फिर से बोलिए”, “అర్థం కాలేదు”, “ಅರ್ಥ ಆಗಲಿಲ್ಲ”, “ବୁଝିପାରିଲି ନାହିଁ” and the like get the question again in simpler words. They are never taken as a “no”, a name or a village. Confused twice at consent: nothing is saved and the union's number is given. Confused twice at a check-in: nothing on the receipt changes and a volunteer is asked to call |
| ⏱️ *Nothing hangs* | Sarvam's speech gets 6 seconds, then the browser's own voice or recogniser carries on and the question is asked again at once. The LLM is asked only when the rules miss, for 8 seconds (2 on the phone line). On a Twilio trial the agent ends the call politely before Twilio's 10-step cut-off, saves what it has and reads the receipt number twice |
| ⏸️ *Hold key for live demos* | Press **H** (or the ⏸ chip on the call bar) and the call stops listening while the presenter talks to the room; time on hold never counts as silence. **H** again, or the mic, goes on |
| 🔒 *OTP / PIN / bank redaction* | Never asked for. If spoken, the caller is warned and the digits are blanked in the stored transcript |
| 🗑️ *“मेरा डेटा हटाओ”* | Asks “are you sure?” first, because a delete can't be undone. On “haan” it deletes every request, recording, file and SMS for that phone number, then ends the call. On “na”, or if the answer is unclear twice, nothing is deleted |
| 🔐 *Helper PIN* | Set `HELPER_PIN` and the dashboard, call screen, files and settings ask for it first. Leave it empty and only this computer and the local network can use the app: anyone who comes in through a tunnel or a public server sees a locked page. Receipt check pages and the phone line work either way |
| 🗺️ *Village-level dashboard* | Receipts in green / amber / red / grey, a per-village summary showing which villages' requests are being ignored, and the SMS outbox (texts the app would send; the prototype sends none) |
| 🔑 *Zero-key mode* | No API keys needed: Chrome speech + rule-based extractor. Sarvam AI (recommended) and any OpenAI-compatible LLM are optional, with automatic fallback |

## Architecture

```mermaid
flowchart LR
    Worker["Worker<br/>(basic phone)"] -->|speech| Voice["voice.js<br/>mic · endpointing · recording"]
    Voice -->|audio| STT["Speech-to-text<br/>Chrome hi · or · te · kn<br/>or Sarvam saaras:v4"]
    STT -->|transcript| Dialogue["dialogue.py<br/>call state machine"]
    Dialogue <--> NLU["Extractor<br/>nlu/ rules + optional LLM"]
    Dialogue <--> Rules["rules.py<br/>validation · due date · pauses"]
    Dialogue --> PDF["pdfgen.py · letters.py<br/>PDFs in four scripts"]
    Dialogue --> Store[("SQLite + media<br/>kkr-data volume")]
    PDF --> Store
    Store --> Dashboard["Receipts dashboard<br/>villages · check-ins"]
    Dialogue -->|reply text| TTS["Text-to-speech<br/>browser voice<br/>or Sarvam bulbul:v3"]
    TTS -->|spoken reply| Worker
    Phone["Phone line (optional)<br/>Twilio webhooks · phone.py<br/>speech + keypad"] <-->|same turns| Dialogue
    Store --> Book["Record book<br/>seal.py hash chain"]
    Book --> Check["Public check page<br/>/v/KKR-… via QR"]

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
    R-->>B: due = later of (official receipt, requested start) + 15 days
    opt start date inside a farm-season pause
        B-->>W: offer the day after the pause ends
        W->>B: haan
    end
    B->>S: audio, transcript, fields, IST time, KKR-0001, PDF
    B-->>W: rasid number · Copy mazdoor union ko bhejein?
    W->>B: haan
    B->>U: copy of the application
    B-->>W: due date · Na mile, to union ke saathi ko bataiye
    Note over W,B: check-in calls 5 days before and on the due date

```


## Technology

| Layer | Choice |
|---|---|
| Frontend | Plain HTML/CSS/JS mobile web app with no build step. 1.5 s endpointing, 8 s no-speech timeout, call recording |
| Backend | Python + FastAPI. Call state machine, routes, file serving, Sarvam proxy |
| Speech-to-text | Web Speech API hi-IN / or-IN / te-IN / kn-IN, always the call's language (Chrome → Google's speech service) · with a key: *Sarvam AI* saaras:v4, built for 22 Indian languages plus English; the app asks it for the call's language (hi-IN, od-IN, te-IN, kn-IN) |
| Text-to-speech | Browser speechSynthesis voice for the call's language (Chrome on a laptop usually has none for Telugu or Kannada; Microsoft Edge does) · with a key: *Sarvam AI* bulbul:v3 Hindi, Odia, Telugu and Kannada voices |
| Field extraction | Rule-based extractor (backend/app/nlu/) · with a key: *Sarvam-105B* or any OpenAI-compatible model, with rules filling the gaps |
| Validation | Plain code (rules.py): job card = two letters + digit groups · start date within the next 60 days · 1–125 days · at least one name |
| Documents | fpdf2 + HarfBuzz shaping + bundled Noto fonts (Devanagari, Odia, Telugu, Kannada) · PDF thumbnails with pypdfium2 · QR codes with segno |
| Proof | SHA-256 hash chain over every receipt, recording, check-in and complaint date (seal.py), checked by a public page that shows no personal data |
| Phone line (optional) | Twilio Programmable Voice webhooks: `<Gather>` speech and keypad in Hindi, Telugu and Kannada, Sarvam for Odia, REST API for recordings and calls out. Signatures checked like Twilio's own SDK |
| Storage | SQLite + files in the kkr-data Docker volume |
| Deployment | Docker Compose locally · any Docker host with HTTPS |

If a Sarvam or LLM call fails, the app falls back to the browser voice and the rules for that call.

## Repository Structure

```text
kaam-ki-rasid/
├── docker-compose.yml       One command: docker compose up
├── Dockerfile
├── .env.example             Optional keys and settings
├── CHANGES.md               What changed for the final round
├── backend/
│   ├── requirements.txt
│   ├── constraints.txt      Exact version of every package, so a rebuild gets the tested set
│   ├── tests/               Extractor, every call path, confusion phrases, time caps, PDFs, HTTP API, sign-in, the locked page, server safety, record book, clocks, phone line
│   ├── tools/phone_sim.py   Rehearse the phone line without a phone: plays Twilio's part
│   ├── tools/twilio_check.py  Check the phone line without a call: token, Voice URL, a request signed like Twilio's
│   └── app/
│       ├── main.py          FastAPI routes, helper sign-in, file serving, Sarvam proxy
│       ├── dialogue.py      Call state machine: consent → request → read-back → pause → proof → deadline; check-ins
│       ├── prompts.py       Every agent line in Devanagari, Hinglish, English and Odia
│       ├── lang/            Telugu (te.py) and Kannada (kn.py): every line, PDF, letter and check-page word, one file each
│       ├── rules.py         Validation, due date, pause windows and every later deadline in the Act (plain code)
│       ├── nlu/             Rule-based extractor: normalise, numbers, dates, job card, names, village, transliteration
│       ├── llm.py           Optional LLM extraction (Sarvam-105B / OpenAI-compatible)
│       ├── speech.py        Optional Sarvam STT / TTS
│       ├── pdfgen.py        Application + allowance PDFs (Devanagari, Odia, Telugu, Kannada) and thumbnails
│       ├── letters.py       Complaint, escalation, appeal and wage-claim letters (drafts, with the legal basis)
│       ├── seal.py          The record book: a hash chain, fingerprints and QR codes
│       ├── verify_page.py   The public check page a receipt's QR code opens
│       ├── phone.py         The phone line: Twilio signatures, speech + keypad, Odia via Sarvam, recordings
│       └── store.py         SQLite + media files
├── frontend/                Plain HTML/CSS/JS web app, no build step: a phone layout and a stage view for laptops and projectors
│   └── js/
│       ├── voice.js         Speech in/out, 1.5 s endpointing, 8 s no-speech, an 8 s cap on Sarvam, call recording
│       ├── i18n.js          On-screen words in Hindi, Odia, Telugu and Kannada
│       └── app.js           Call screen, read-back, receipt, dashboard, settings
└── docs/
    ├── demo-script.md       3-minute video script
    ├── final-round-playbook.md  Live demo on 13 Dec: what to say, rehearsal checklist, backup plan
    ├── native-review-te-kn.md   Every Telugu and Kannada line with its English, for a native speaker to check
    ├── phone-line-403-fix.md    Twilio's "403 bad signature": the causes, and steps to get a live call working
    └── Kaam-Ki-Rasid-pitch-deck.pdf

```


## Quick Start

```bash
# 1. Boot (no API keys, no .env file needed)
docker compose up

# 2. Open Chrome on the same computer → http://localhost:8080
#    allow the microphone → press  कॉल करें · Call

# 3. Port 8080 busy? Pick another
PORT=8090 docker compose up              # → http://localhost:8090
                                         # Windows PowerShell: $env:PORT=8090; docker compose up

# 4. Recommended: switch on Sarvam AI speech, voices and extraction
cp .env.example .env                     # Windows: copy .env.example .env
                                         # then set SARVAM_API_KEY in .env
docker compose up

# 5. Opening it to other devices (BIND_ADDRESS=0.0.0.0) or a public URL? Set a helper PIN first
#    (without one, anyone coming through a tunnel or a public URL only sees a locked page)
HELPER_PIN=482913 docker compose up      # or put HELPER_PIN=... in .env
                                         # Windows PowerShell: $env:HELPER_PIN="482913"; docker compose up

```


•  *Zero-key mode* uses the browser's built-in speech recognition and voice in the call's language, plus a rule-based extractor written for Hindi, Hinglish, Bhojpuri-style phrasing, Odia, Telugu and Kannada. Chrome on a laptop usually has no Telugu or Kannada voice: the app then shows the line on screen instead of reading it in another language's voice. Open the app in Microsoft Edge for those voices, or add a Sarvam key. Recognition quality in this mode is the browser's, not the app's (see the note at the top).
•  *Needs internet.* Chrome's speech recognition runs on Google's servers.
•  *Use localhost.* Browsers only allow the microphone on https:// or http://localhost. To try it on a phone, deploy it behind HTTPS (see [Deployment](#deployment)). The app only answers on this computer unless you set `BIND_ADDRESS=0.0.0.0`.
•  *No microphone?* Type or tap every reply in the *Helper & demo controls* panel. Typed replies go through the same pipeline as speech.

## Sarvam AI Mode (recommended)

Zero-key mode is enough to see every step. Sarvam mode is closer to how this would run in the field. Sarvam's saaras:v4 speech-to-text is built for 22 Indian languages plus English and handles code-mixing, dialects and noisy audio. The app asks it for the call's language, so a Hindi call is never transcribed as Odia. With a key, the app also uses Sarvam's bulbul:v3 voices in Hindi, Odia, Telugu and Kannada, and sarvam-105b for extraction with the rules as a backstop.

### Set-up

1. Get a Sarvam AI API key from [sarvam.ai](https://www.sarvam.ai/).
2. Run `cp .env.example .env` and set `SARVAM_API_KEY`.
3. Run docker compose up. Speech-to-text switches to saaras:v4, text-to-speech to bulbul:v3 (voice priya) and extraction to sarvam-105b.
4. Optional: to extract with another model instead, set LLM_API_KEY and LLM_MODEL. Also set LLM_BASE_URL for any OpenAI-compatible API other than OpenAI. For Groq: `LLM_PROVIDER=openai`, `LLM_BASE_URL=https://api.groq.com/openai/v1`, your Groq key in `LLM_API_KEY` and a model your Groq account has in `LLM_MODEL`.

*The call recording.* With Sarvam's voice the recording of a web call holds both sides: the page mixes the microphone and the agent's lines into it (since 1.7.0). The browser's own voice (no Sarvam key, or a line Sarvam was too slow for) cannot be recorded by any web page, so those parts hold the worker's side only, and the receipt says so under each part; the agent's words are saved as text with the call either way. A phone call's recording (Twilio) holds both sides.

*Design invariant.* The model only proposes fields. Validation, due dates and pause windows are plain code in `rules.py`, and the rules fill any gaps the model leaves. Nothing is guessed: only what was said is filled in, and the read-back lets the worker correct any single field. The LLM is asked only when the rules didn't get the answer, and gets 8 seconds (`LLM_TIMEOUT_SECONDS`; 2 on the phone line) before the rules take over. Sarvam's speech gets 6 seconds (`SARVAM_TIMEOUT_SECONDS`): past that the browser's own voice or recogniser carries on, so a slow network never leaves the caller in silence.

## Tests

586 tests cover the extractor, every call path in this README, confused and “say again” answers in all four languages, the time limits on Sarvam and the LLM, the Twilio trial's step limit, the locked page without a PIN, the PDF generator, the HTTP API, the helper sign-in, the server's safety checks, the record book and check page, every deadline and letter, the phone line (driven by webhooks signed the way Twilio signs them, checked against Twilio's own SDK), and the four languages: the language lock, whole Telugu and Kannada calls, their papers and check page, and the phone line's language menu. They pass on Python 3.12 (the Docker image) and 3.13.

```bash
cd backend
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt -c constraints.txt pytest

# Extractor: numbers, dates, job cards, names, villages, yes/no in Hindi · Bhojpuri · Odia · Telugu · Kannada
# Dialogue: every call path in this README, failure paths included
# PDF generator + HTTP API + sign-in + server safety
pytest -q                                      # 586 tests

```


## Deployment

Any Docker host with HTTPS works, because the browser microphone needs HTTPS.

| Component | Host | Why |
|---|---|---|
| App (FastAPI + web app, one container) | **Render** / any Docker host | Single Dockerfile, and HTTPS is built in, which the browser mic requires |
| Receipts, recordings, PDFs | Persistent disk at `/data` | Without one, data resets when the service restarts |
| API keys | Host environment variables | All optional. The app runs without them |

Render: **New → Web Service** → this repo → **Docker** runtime → port `8000` → add any keys as environment variables. With `SARVAM_API_KEY` set there, visitors get Sarvam mode without a key of their own, and the key stays on the server. Set `HELPER_PIN` there too and give it to the people trying the app: without a PIN, a public server shows only a locked page (since 1.5.0), so nobody can read the receipts or spend the Sarvam key.

## Environment Variables

All optional. Put them in a `.env` file next to `docker-compose.yml` (see `.env.example`) or export them in your shell.

| Variable | Default | What it does |
|---|---|---|
| `PORT` | `8080` | Host port |
| `BIND_ADDRESS` | `127.0.0.1` | Who can open the app: only this computer by default, so nobody else on a shared Wi-Fi can. `0.0.0.0` lets every device on the network in (set `HELPER_PIN` too) |
| `SARVAM_API_KEY` | — | Turns on Sarvam STT and TTS, and Sarvam-105B extraction unless `LLM_API_KEY` is set |
| `SARVAM_STT_MODEL` | `saaras:v4` | Sarvam speech-to-text model |
| `SARVAM_TTS_MODEL` | `bulbul:v3` | Sarvam text-to-speech model |
| `SARVAM_TTS_SPEAKER` | `priya` | Sarvam voice (falls back to the model's default if not valid) |
| `SARVAM_LLM_MODEL` | `sarvam-105b` | Sarvam chat model used for extraction |
| `LLM_PROVIDER` | `auto` | `auto`, `sarvam`, `openai` (any OpenAI-compatible API) or `none` |
| `LLM_API_KEY` | — | Key for an OpenAI-compatible API |
| `LLM_BASE_URL` | `https://api.openai.com/v1` | Base URL of that API |
| `LLM_MODEL` | — | Model name (required with `LLM_API_KEY`) |
| `DATABASE_URL` | — | `postgresql://user:pass@host:5432/db`: keep receipts and the record book in PostgreSQL instead of the SQLite file, shared by every app instance (needs `requirements-scale.txt`; see [docs/SCALING.md](docs/SCALING.md)) |
| `REDIS_URL` | — | `redis://host:6379/0`: wrong-PIN lockout and signed-out sessions shared by every instance; falls back to the instance's memory if Redis is away |
| `CALL_STATE` | `memory` | `redis` (with `REDIS_URL`): calls in progress live in Redis, shared by every instance and kept across restarts. Calls are never pushed out to make room: a full table answers new calls "busy" (503) |
| `MAX_LIVE_CALLS` · `CALL_TTL_SECONDS` · `ENDED_CALL_TTL_SECONDS` | `5000` · `7200` · `1800` | Calls one instance holds; how long a silent call and an ended call are kept. A full table first lets finished calls go (and, with `CALL_STATE=redis`, any call already saved in Redis); only a table full of calls in progress answers "busy" |
| `PDF_MODE` | `inline` | When the application PDF is made: `inline` (as the receipt is sealed), `lazy` (on its first download) or `background` (by a background job at once). `lazy`/`background` keep ~0.4 s of rendering off the receipt step; the receipt itself is always sealed first |
| `CIRCUIT_FAILURES` · `CIRCUIT_COOLDOWN_SECONDS` | `3` · `30` | After this many failures in a row, the LLM / Sarvam speech-to-text / Sarvam text-to-speech is skipped (rules, browser voice) for the cool-down, then one trial request decides. `0` turns the breakers off |
| `BACKGROUND_JOBS` | `thread` | `rq`: Twilio recording jobs go to an RQ worker (`rq worker kkr`) with retries; needs `REDIS_URL`. If Redis is away the job runs on a thread |
| `METRICS_TOKEN` | — | If set, `/metrics` (Prometheus format) needs `Authorization: Bearer <token>`; if empty, only this computer and its local network may read it |
| `TELEPHONY_PROVIDER` | `twilio` | `exotel`: calls the app places go through Exotel (Indian ExoPhone numbers). Needs `EXOTEL_SID`, `EXOTEL_API_KEY`, `EXOTEL_API_TOKEN`, `EXOTEL_CALLER_ID`, `EXOTEL_APP_ID` |
| `HELPER_PIN` | — | If set, helpers must enter this PIN before the app shows receipts, starts calls or changes settings. A sign-in lasts 12 hours and survives a restart; changing the PIN signs everyone out. Five wrong PINs from one address lock sign-in there for five minutes. If empty, only this computer and the local network can use the app; a request that came through a tunnel or proxy gets a locked page (`403 helper_pin_needed` from the API) |
| `SEED_SAMPLE_DATA` | `true` in `docker-compose.yml` and `.env.example`; `false` when run without them (`config.py`) | Adds three labelled SAMPLE receipts (green / amber / red) on first start |
| `DEMO_TODAY` | — | Freezes “today” (`YYYY-MM-DD`) for a demo recording |
| `TIMEZONE` | `Asia/Kolkata` | Time zone for receipts |
| `SARVAM_BASE_URL` | `https://api.sarvam.ai` | Sarvam API address (advanced) |
| `SARVAM_STT_MODE` | `transcribe` | Sarvam speech-to-text mode (advanced) |
| `STALE_COPY_WAIT_SECONDS` | `10` | With `CALL_STATE=redis`: how long a copy of a call older than what the caller's side has seen says "try again" while the newest copy is written back after a Redis outage; then it answers anyway, so no call is stuck (v1.15.0, advanced) |
| `LLM_MAX_INFLIGHT` | `4` | LLM requests at once per process (v1.14.0); a turn that finds them all busy goes to the rules at once, so a hanging LLM cannot queue turns behind it (advanced) |
| `LLM_TIMEOUT_SECONDS` | `8` | Seconds to wait for the LLM's whole answer, retries included, before the rules take over. The LLM is asked only when the rules miss (advanced) |
| `SARVAM_TIMEOUT_SECONDS` | `6` | Seconds to wait for Sarvam speech before the browser's own voice or recogniser takes over (advanced) |
| `PUBLIC_URL` | — | The https address phones use to reach the app (a tunnel or host). Receipt QR codes open `<PUBLIC_URL>/v/<receipt>`. Can also be set in Settings. The phone line works out the address Twilio called from Twilio's signature, so an old address here doesn't break it |
| `DEMO_TOOLS` | `true` | Demo buttons: **Simulate tampering**, and check-in calls that act as if today were the step's deadline (their answers are marked as demo dates; the record book keeps the real time). Set `false` for real use |
| `TWILIO_AUTH_TOKEN` | — | Turns the phone line on. Every webhook must carry Twilio's signature made with this token: the primary Auth Token from Twilio Console > Account Info, not a secondary token or an API key secret. Check it without a call: `docker compose exec app python tools/twilio_check.py`. New tunnel address? `twilio_check.py --fix https://<tunnel>` points the number at it (asks first, needs the Account SID) |
| `TWILIO_ACCOUNT_SID` | — | Needed to record calls, call workers back and place check-in calls (Twilio's REST API), and for Odia calls |
| `TWILIO_NUMBER` | — | Your Twilio number in +E.164 form, used as the caller ID when the app calls out |
| `PHONE_VOICE` | `Google.hi-IN-Neural2-A` | Twilio's Hindi voice on the phone line |
| `PHONE_VOICE_TE` · `PHONE_VOICE_KN` | `Google.te-IN-Standard-A` · `Google.kn-IN-Standard-A` | Twilio's Telugu and Kannada voices |
| `PHONE_LANGUAGES` | `hi,od,te,kn` | The phone line's language menu, in key order (1 = the first). Odia appears only with a Sarvam key and `TWILIO_ACCOUNT_SID`, and not on a trial account. A number set up for one language can skip the menu: Voice URL `/phone/voice?lang=te` |
| `PHONE_TTS` | `twilio` | `twilio` or `sarvam`: which voice speaks Hindi, Telugu and Kannada on the phone. Odia always uses Sarvam's |
| `PHONE_RECORD` | `true` | Record the rest of a phone call after the caller says “haan” to consent |
| `PHONE_TRIAL_KEY_SHA256` | — | Only for a Twilio trial console that leaves out `X-Twilio-Signature`, with `PHONE_TRIAL=true`, `TWILIO_ACCOUNT_SID` and an https `PUBLIC_URL`: the SHA-256 hex digest of a separate random key. The key itself goes only in the saved inbound webhook address (`/phone/voice?trial_key=...`); keep that address private. Each later step of such a call carries its own short-lived ticket |
| `PHONE_TRIAL` | `auto` | Is the Twilio account a free trial? `auto` asks Twilio at start-up (needs `TWILIO_ACCOUNT_SID`; with no SID it counts as a trial). On a trial the agent ends a call politely by step `PHONE_MAX_STEPS`, before Twilio cuts it off at step 10, and Odia is not offered. `true` or `false` overrides |
| `PHONE_MAX_STEPS` | `8` | On a trial, the step at which the agent ends the call with what it has: it saves an incomplete request (or keeps the receipt) and reads the receipt number twice. 3 to 9. A clean Hindi call takes 6 (one more with the language menu) |
| `PHONE_LLM_TIMEOUT_SECONDS` · `PHONE_SARVAM_TIMEOUT_SECONDS` | `2` · `2.5` | On the phone line, Twilio waits only 5 seconds for each step of a trial call, so the LLM and Sarvam's voice get this long there (Odia speech-to-text twice Sarvam's); then the rules or Twilio's own voice carry on (advanced) |
| `DATA_DIR` | `/data` | Where receipts and recordings are stored. Set in the Docker image; change only when running without Docker |
| `FRONTEND_DIR` | `/app/frontend` | Where the web app's files are. Set in the Docker image; change only when running without Docker |

## The Call, Step by Step

Agent lines are spoken in the call's language (Hindi below; Odia, Telugu and Kannada have the same lines), with Hinglish/English subtitles on screen.

| # | Step | What the agent says | What the code does |
|---|---|---|---|
| 1 | **Consent** | “Namaste, main Kaam Ki Rasid hoon. Yeh baat aapki kaam ki maang ke saboot ke liye record hogi. Shuru karein?” | “na” ends the call and saves nothing. The call recording starts only after “haan”. |
| 2 | **Request** | “Apna naam, job card number, kin logon ko, kis tareekh se aur kitne din kaam chahiye, bataiye.” | Shows the live transcript and extracts names (with relations such as पत्नी), job card, village, start date and days. The phone number comes from caller ID. Missing fields are asked one at a time, e.g. “Aapka gaon kaunsa hai?” |
| 3 | **Read-back** | “Maine suna: Ramesh aur Sunita, gaon Rampur, 1 December, Mangalvar, se 14 din.” The job card is read one group at a time, digit by digit, then “Sahi hai?” | Each field is shown with an icon, and the job card is drawn as form boxes. On “na” the agent asks “Kya galat hai?” and re-asks only that field. “nahi, pandrah din” changes only the days and reads them back. |
| 4 | **Farm-season check** | “… ko kheti ke mausam ki rok hai. Yeh rok … ko khatam hogi. Kya … se maang darj kar doon?” | If the start date falls in the state's pause window (state comes from the job-card prefix: `BH` / `JH` / `OR` / `AP` / `TS` / `KN`), the agent offers the day after the pause ends. |
| 5 | **Proof** | “Maang record ho gayi, rasid number KKR-0001. Yeh aavedan panchayat mein dein aur tareekh wali mohar lagwayein.” then “Copy mazdoor union ko bhejein?” | Saves the audio, transcript, fields, exact IST time and a receipt ID that is never reused. Makes a one-page PDF in the call's script with a blank stamp box, shows a preview of the page (with Share/Download) and an upload button for a photo of the stamped copy. The copy goes to the union only on “haan”. |
| 6 | **Deadline** | “8 December tak kaam milna chahiye. Na mile, to union ke saathi ko bataiye.” | Due date = 15 days after the later of the request date and the start date asked for (`rules.py`). A countdown is shown. |
| 7 | **Check-ins** | “Kaam mila?” | Dashboard buttons start the call 5 days before the due date and on it. On “haan” it asks and logs the days worked (green). On “na” on the due date it says “Aapko berozgari bhatta mil sakta hai” (red) and asks once: “Kya hum aapke liye bhatte ka aavedan aur shikayat ki chitthi bana dein?” Only “haan” drafts the allowance request and the complaint letter. “Na”, “rehne do”, cancel, silence, two unclear answers or hanging up draft nothing, and the agent gives the union and block-office numbers. It never promises money. |
| 8 | **The rest of the law** | “Shikayat ki chitthi taiyaar hai aur union ko bhej di gayi. … Hum … ko phir call karenge.” | On that “haan”, the complaint letter is drafted with the allowance request and sent to the union, and the agent names the next clocks (looked into within 7 working days, resolved within 15). If a complaint is already under way, only the allowance request is offered. Later check-ins follow each clock; a “nahi” at the 15-day check drafts a letter to the District Programme Coordinator. Wage check-ins follow the 15-day wage clock. “ab call mat karo” stops every check-in call for that receipt. |

## When Things Go Wrong

| Situation | Behaviour |
|---|---|
| **Noise / too quiet / unclear transcript** | “Aawaz saaf nahi aayi, thoda paas aakar dobara boliye” and that field alone is asked again. After two failed tries the request is saved as **incomplete** and a union volunteer's callback is offered. |
| **Job card not understood twice** | Offers a photo of the job card before giving up. The photo is attached to the application, marked “to be checked”. On the phone line, which has no camera, the digits can be typed instead. |
| **Accents and dialects** | Bhojpuri, Magahi and Maithili go through the Hindi model, and the reply is in simple Hindi. The extractor knows forms like “हमार नाम … ह”, “हम … बानी” and “काम चाहीं”. The read-back catches errors. |
| **Language** | A call stays in the language picked before it started (Hindi, Odia, Telugu or Kannada). Answers in any of the four scripts are understood, but the agent never switches by itself: not on an Odia word in a Hindi call, and not on the speech recogniser's guess (before 1.4.0 that guess could turn a Hindi call into Odia). The worker can ask (“Telugu lo matladandi”, “ಕನ್ನಡದಲ್ಲಿ ಮಾತಾಡಿ”, “ଓଡ଼ିଆରେ କୁହନ୍ତୁ”, “हिंदी में बोलिए”), or the helper can use the language menu on the call bar. Recognition always uses the call's language; if Chrome can't recognise Odia it listens with the Hindi model and says so. With no voice for the language in the browser, the line stays on screen and a notice says to use Edge or a Sarvam key. |
| **No, cancel or silence at an offer** | “Na”, “rehne do”, “cancel”, “ବାଦ୍ ଦିଅ”, “వద్దు”, “ಬೇಡ”, silence or hanging up at the due-date offer drafts nothing. The “no work” answer itself is kept and the receipt is red. |
| **Mixed languages and numbers** | “chaudah”, “fourteen”, “चौदह”, “ଚଉଦ”, “పద్నాలుగు”, “ಹದಿನಾಲ್ಕು” and “14” are all 14. “ek tareekh”, “1st December”, “पहली दिसंबर”, “agle Somvar”, “kal”, “ଡିସେମ୍ବର 1 ରୁ”, “వచ్చే సోమవారం నుండి” and “ಡಿಸೆಂಬರ್ 14ರಿಂದ” become exact dates. When the month is unclear the next matching date is chosen, and it is always read back with the weekday. |
| **Misheard input** | Nothing is guessed. Only what was said is filled in, and a correction changes only that field. |
| **Silence** | After 8 s with no speech the question is repeated once. After a second silence the call ends and nothing is saved; the agent asks the caller to call again. A “call us back” text is noted in the SMS outbox for the helper (the prototype sends no SMS). The presenter's **Hold** key (H) stops the 8 s clock while they talk to the room. |
| **“Samajh nahi aaya” / “phir se boliye”** | Never a “no”, a name or a village, in any of the four languages or in Hinglish. The agent says “Koi baat nahi, aasaan shabdon mein poochhte hain” and asks again more simply, or repeats the question. Confused twice at consent: “Abhi kuch bhi save nahi hua”, with the union's number. Confused twice at a check-in: nothing on the receipt changes and the helper sees a callback request. |
| **“Kaam mila par paisa nahi mila”** | The check-in records work and asks how many days were worked. It creates a separate unpaid-wages draft and asks for helper follow-up. The helper can add the actual muster closure and confirmed unpaid balance. A compensation estimate also requires a dated nonpayment report. “Paisa nahi mila” alone prompts “kya aapko kaam mila?” |
| **Slow Sarvam or LLM** | Sarvam's speech gets 6 s; then the browser's voice reads the line, or the question is asked again at once if a recording couldn't be transcribed (it used to wait 25 s). The LLM runs only when the rules miss, for at most 8 s (2 s on the phone). |
| **Twilio trial's 10-step limit** | Twilio cuts a trial call off at its 10th step. A clean Hindi call takes 6. By step 8 (`PHONE_MAX_STEPS`) the agent says the call has to end, saves an incomplete request with a callback for the helper (or keeps the receipt it already made), and reads the receipt number twice. Before consent nothing is saved. |
| **Off-topic or unsupported language** | Explains what the service does and gives the union's number. |
| **OTP / PIN / bank details** | Never asked for. If the caller says them, the agent warns them and the digits are blanked out in the stored transcript. |
| **“मेरा डेटा हटाओ”** | Asks “Kya aap sach mein … hatana chahte hain?” first. On “haan” it deletes every request, recording, file and SMS for that phone number and ends the call. On “na”, or two unclear answers, nothing is deleted and the call carries on. |
| **A bug or a failed PDF mid-call** | The caller hears “Maaf kijiye, samajh nahi aaya” and the last question again, instead of the call dropping. If the PDF can't be made, the receipt is still saved. |
| **The app restarts mid-call** | The call screen says the call was cut off and whether a receipt was already saved. Saved receipts and helper sign-ins are kept. |

## Screens

| Screen | What's on it |
|---|---|
| 📱 **Call** | On a laptop or projector (1024 px and wider), a stage view: a keypad phone on the left mirrors the call (its screen, mic, hang-up and keys all work), the call's five steps run across the top, the agent's line with subtitles and the caller's words sit in the middle, and what was heard fills tiles on the right until the dated receipt with its QR code takes their place. On a phone, one column: a big tap-to-talk mic (stops after 1.5 s of silence), a keypad behind the ⌨ chip, the read-back panel and the receipt. On both, the language picker (हिंदी · ଓଡ଼ିଆ · తెలుగు · ಕನ್ನಡ) sets the call's language before it starts, the language chip on the call bar changes it mid-call, and the screen's labels follow the call's language |
| 🧾 **Receipts** | Per-village summary (which villages' requests are being ignored). Each receipt is green (work given), amber (waiting), red (overdue) or grey (incomplete), with its timeline of deadlines, check-in buttons, letters, PDFs, recordings and a link to its check page. Also the record book line, the phone line panel (live calls, call a worker back) and the SMS outbox |
| ⚙️ **Settings** | For each of the six states, its farm-season pause dates (labelled sample dates), wage rate and holidays (for the working-day clock), union and block-office contacts, the public address for QR codes, sample caller ID, auto-listen, subtitles and voice speed |

## The Rules in the Code

| Rule | Value | Source |
|---|---|---|
| Work per household per year | up to **125 days** | VB-G RAM G Act, 2025 (replaced MGNREGA) |
| Deadline to provide work | **15 days** | VB-G RAM G Act, 2025 |
| Farm-season pause | up to **60 days** a year | Notified by each state |
| Unemployment allowance | at least ¼ of the wage rate for the first 30 days, paid within **15 days** of falling due | Sec. 11 |
| Complaint | looked into within **7 working days**, resolved within **15 days**, else it goes up a level by itself | Sch. I para 28 |
| Appeal | filed within **45 days** of the order, decided within **30 days** | Sch. I para 28 |
| Wages | within **15 days** of the muster roll closing; **0.05% a day** of the unpaid wages after the 16th day | Sch. II para 6 |

In code, the due date is the later of (request date + 15 days) and the start date.

The pause windows below are *sample dates*, labelled as such in **Settings**. Replace them with each state's notification.

| State | Job-card prefix | Sample pause windows |
|---|---|---|
| Bihar | `BH` | 1–31 Jul · 15 Dec–5 Jan |
| Jharkhand | `JH` | 5–31 Jul · 20 Dec–10 Jan |
| Odisha | `OR` | 25 Jun–20 Jul · 10–31 Dec |
| Andhra Pradesh | `AP` | 1 Jul–15 Aug · 15 Mar–15 Apr |
| Telangana | `TS` (or `TG`) | 1 Jul–15 Aug · 15 Mar–15 Apr |
| Karnataka | `KN` | 15 Jun–31 Jul · 15 Oct–15 Nov |

The agent says only what a worker *may* be entitled to. The allowance PDF states that the allowance depends on the rules and on officials' decisions. States fill in details (forms, who hears appeals, holidays), so every letter is a labelled draft for the union to check. The wage rate (from 1 July 2026: ₹300 a day in Bihar, Jharkhand and Odisha, ₹312 in Andhra Pradesh, ₹308 in Telangana, ₹382 in Karnataka) and holidays are editable in Settings.

## Privacy and Safety

Built into every call:

- **Consent first.** Nothing is recorded before “haan”. On “na”, nothing is stored.
- **Sharing is opt-in.** A copy goes to the union only on an explicit “haan”.
- **No secrets.** OTPs, PINs and bank details are never requested, and are blanked out if spoken.
- **Right to delete.** “mera data hatao” deletes everything for that phone number, after a spoken “are you sure?”. The dashboard can delete single receipts.
- **One number per device.** In the browser prototype each device gets its own sample caller ID, so a delete on one device never touches receipts made on another.
- **No location leaks.** Uploaded photos are re-encoded, which strips location metadata.
- **Uploads stay what they are.** A recording is only ever served back as audio, and a job-card photo sent before consent or after the receipt is not stored. Every response says `nosniff` and can't be framed, and personal data is sent with `no-store`.
- **No free voice.** `/api/tts` voices only lines the agent itself said, so nobody can use the app to spend its Sarvam credit.
- **Checks without personal data.** The check page a QR code opens, and the record book download, show fingerprints, dates and yes/no results only, never names, numbers or villages. A deleted receipt leaves a line saying it was deleted, with nothing that can be traced back.
- **Phone line.** Every Twilio webhook must carry Twilio's signature, and one call's webhooks can't drive another. Recordings are fetched only from Twilio's own API and deleted there once copied. Only signed-in helpers can place calls (at most 30 an hour, never the same number twice in 90 seconds), and check-in calls only go to numbers that came from the phone network, never to a typed sample caller ID.
- **Stored locally.** Receipts, recordings and files stay in the Docker volume on the machine running the app. Speech recognition itself runs on Google's servers in browser mode, or on Sarvam's with a key.

> [!WARNING]
> Set `HELPER_PIN` before letting anyone else open the app. Without it, anyone on this computer or the local network can use it (a tunnel or a public server gets only a locked page). A single shared PIN is a first step; per-helper accounts come before a field pilot.

## API

| Route | What it does |
|---|---|
| `GET /api/config` | App version, voice and extractor mode, whether sign-in is needed, the four languages (speech codes, month names, phone line) and the six states |
| `POST /api/login` · `POST /api/logout` | Helper sign-in with `HELPER_PIN` (a signed, HTTP-only cookie for 12 hours) · sign out |
| `POST /api/calls` | Start a call |
| `POST /api/calls/{id}/turn` | One turn: `{transcript, confidence, peak, event}`, or `{keys}` from the keypad |
| `/api/calls/{id}/language` · `/photo` · `/hangup` | The helper's language menu (`hi`, `od`, `te`, `kn`; a call never switches by itself) · job-card photo · hang up |
| `GET /api/requests` | Receipts with the village summary and the SMS outbox |
| `GET /api/requests/{id}/files/{file}` | `application.pdf`, `application.png`, `allowance.pdf`, `stamped`, `jobcard`, `audio-N` |
| `POST /api/requests/{id}/audio` · `/stamped` | Call recording, with an optional form field `agent_voice` (`recorded`, `partly` or `not_recorded`: is the agent's voice in this part; the receipt lists it as `audio_agent`) · stamped-copy photo |
| `GET` · `PUT /api/settings` | Pause dates, contacts, caller ID, voice options |
| `POST /api/stt` · `POST /api/tts` | Sarvam proxy (TTS voices only the agent's own lines) |
| `GET /v/{id}` · `GET /api/verify/{id}` · `GET /api/book` | The public check page a QR code opens · the same check as JSON · the whole record book (fingerprints only) |
| `GET /api/requests/{id}/qr.svg` · `POST /api/requests/{id}/tamper` | The receipt's QR code · demo only (`DEMO_TOOLS`): change the stored dates and change them back |
| `PUT /api/requests/{id}/case` · `POST /api/requests/{id}/letters/{kind}` | Stamp or refusal date, complaint dates, registration number, district letter sent on (`escalation_sent_on`), order, appeal filed on (`appeal_filed_on`), muster roll date, wages, calls on/off (each change is sealed; a refused date comes back as a sentence saying why; `409` while the receipt is in the tamper demo) · draft a letter: `grievance`, `escalation`, `appeal`, `wages` and more |
| `POST /phone/voice` · `/phone/lang` · `/phone/turn` · `/phone/status` · `/phone/recording` | Twilio's webhooks (signature checked, no sign-in). `/phone/voice?lang=te` skips the language menu |
| `POST /api/phone/call` · `POST /api/requests/{id}/phone-call` · `GET /api/phone/live` | Call a worker back · a real check-in call · the live call panel |
| `GET /api/health` | Health check |

With `HELPER_PIN` set, every `/api/` route except health, config, login, logout and the receipt check needs the sign-in cookie. Without it, those routes answer only this computer and the local network: a request that came through a tunnel or proxy (it carries `X-Forwarded-For`, `Cf-Connecting-Ip` or the like) gets `403 helper_pin_needed`. Twilio's `/phone/` webhooks are checked by their signature instead.

## The Demo (3 Beats, ~3 minutes)

1. **Happy path.** Press **कॉल करें · Call**, say “haan”, then speak a request (or tap a sample reply in **Helper & demo controls**). The agent reads it back with the weekday and records it as `KKR-000N`. It shows the one-page application with its stamp box and the countdown to the due date.
2. **Farm-season pause.** Give a start date inside a sample pause window, e.g. “20 दिसंबर से” with a Bihar `BH` job card (the helper panel suggests one). The agent names the pause and offers the day after it ends.
3. **Due-date check-in.** Open **Receipts**, press **📞 Due date** on a receipt and answer “नहीं”. The receipt turns red and the agent asks once whether to prepare the allowance request and a complaint letter. “नहीं”, cancel or hanging up drafts nothing; “हाँ” drafts both, with union and block-office numbers. Answer “हाँ … 10 दिन” to the first question instead and it turns green with the days logged.

With two more minutes:

4. **Proof nobody can quietly change.** Press **🔍 Check** on the receipt (or scan the PDF's QR code with a phone, once a public address is set): green. Press **🧪 Simulate tampering** and check again: red, “changed after it was made”. Press **↩ Undo the change**.
5. **The rest of the law.** On the receipt press **📞 Due date** (marked *demo*: the call acts as if today were the due date), answer “नहीं”, then “हाँ” to the offer. The allowance request and the complaint letter open as drafts with their legal basis, and the receipt's timeline shows the next clocks (7 working days, 15 days).
6. **Telugu and Kannada.** Pick **తెలుగు** or **ಕನ್ನಡ** on the call screen before pressing Call (or say “Telugu lo matladandi” mid-call). The lines, read-back, receipt, PDF, letters and check page follow, and the call stays in that language. For spoken replies on a laptop use Microsoft Edge or a Sarvam key: Chrome has no Telugu or Kannada voice.

On stage, press **H** (or the ⏸ chip) before you talk to the room and **H** again to go on: the call stops listening and the 8-second silence clock stops too.

**Helper & demo controls** also has *Simulate unclear audio*, *Simulate 8 s silence*, “मेरा डेटा हटाओ” and a job-card photo upload. On a laptop the keypad phone on the left has working keys; on a phone, the ⌨ chip on the call bar opens the keypad. Sample replies always carry valid dates and go through the same pipeline as speech. Set `DEMO_TODAY` to freeze “today” for a recording. [`docs/demo-script.md`](docs/demo-script.md) has the full 3-minute script, and [`docs/final-round-playbook.md`](docs/final-round-playbook.md) has the live demo for 13 December, with the spoken dates that work on that day.

## Built by Voice with Wispr Flow

India Runs on Voice is about building by talking, not typing.

- **During ideation and development:** We used Wispr Flow to dictate prompts to AI coding tools, brainstorm ideas, explore additional features, and research practical implementation choices—including free APIs, cost trade-offs, and efficient ways to integrate text processing and speech-to-text.
- **Across team communication:** We also used Wispr Flow for day-to-day communication between teammates, including messages shared through WhatsApp.
- **How much we used it:** Approximately **60–70% of our development workflow** involved Wispr Flow, from early ideation through implementation and collaboration.
- **In the product:** Kaam Ki Rasid does not use Wispr Flow at runtime yet. Its API remains a possible future speech-engine integration, if access becomes available.

## Known Limitations & What's Next

| Today (prototype) | Next |
|---|---|
| The phone line is built for Twilio and tested against simulated, signed Twilio webhooks, but not yet on a live number. Twilio's free trial can take incoming calls from up to five verified numbers in Hindi, Telugu and Kannada (leave `TWILIO_ACCOUNT_SID` empty), but blocks recording, calling workers back and Odia, and cuts a call off at its 10th step (the agent ends it politely by step 8). Twilio's Telugu and Kannada speech recognition is untested on a live call. Indian numbers need an Indian provider with business KYC | A live Indian number through a KYC'd Indian provider (the adapter is one file, `phone.py`), a missed-call-and-call-back number, and real SMS and WhatsApp delivery |
| Zero-key mode relies on the browser's speech recognition, which often mishears rural Hindi, dialects, names and digits | Sarvam mode as the default, which is closer to how this would run in the field |
| Prompts in Hindi, Odia, Telugu and Kannada; Bhojpuri, Magahi and Maithili go through the Hindi model | Every language Sarvam supports: speech-to-text in all 22 Indian languages `saaras:v4` covers (Maithili among them), and spoken replies in every language `bulbul` voices cover (10 Indian languages today), with on-screen text where no voice exists yet |
| Odia, Telugu and Kannada lines drafted for this prototype (every Telugu and Kannada line is listed with its English in [docs/native-review-te-kn.md](docs/native-review-te-kn.md)) | Review by native speakers before any field use, and the same review for every new language |
| Job-card photos are attached for a person to check | Reading the job card from the photo automatically |
| Pause dates, union and block-office numbers are samples | Each state's notified pause dates and real contacts, and a check that requests reach official records |
| One shared helper PIN (`HELPER_PIN`) | Separate accounts for each union and helper, with each one seeing only their own villages |
| Calls in progress live in the app's memory, so a restart cuts them (the screen says so; saved receipts stay) | Call state in the database, so a restart or a second server doesn't drop a caller |
| With the browser's own voice (no Sarvam key), a web call's recording holds only the worker's side: no web page can record that voice. The agent's words are kept as text, and the receipt says which parts have both voices | Sarvam's voice (both sides recorded) wherever there is a key |
| Wispr Flow is not used at runtime | Wispr Flow's API as another speech engine, if we get access |

## Team

**Team Read My Lips**

| Name | Role |
|---|---|
| **Sanjay Utchula** | Team Leader |
| **Umesh Yenugula** | Team Member |
| **Sandeep Thummala** | Team Member |

## License

MIT for the code. The fonts (Noto Sans, Noto Sans Devanagari, Noto Sans Oriya, Noto Sans Telugu, Noto Sans Kannada, Tiro Devanagari Hindi, Tiro Telugu, Tiro Kannada, IBM Plex Mono) are under the SIL Open Font License 1.1. The copy of Noto Sans Kannada Bold used for PDFs (`backend/app/fonts/`) is modified: its Latin and other non-Kannada characters were taken out of its character map, so Latin text on a Kannada PDF uses Noto Sans Bold. The font is otherwise unchanged and stays under the same licence.

Kaam Ki Rasid is an independent project built for India Runs on Voice. It is not made or endorsed by Scaler or Wispr Flow.

<div align="center">

Built with ❤ by Team Read My Lips for India Runs on Voice (Scaler × Wispr Flow) · Livelihoods and small business · [sarvam.ai](https://www.sarvam.ai) · [Noto fonts](https://fonts.google.com/noto)

</div>
