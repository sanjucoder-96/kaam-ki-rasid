# Production readiness

Kaam Ki Rasid holds evidence a worker may one day put in front of a Programme Officer, an Ombudsperson or a court. This
page lists the controls that protect that evidence, the people who give it, and the service itself, each with the code
that implements it and the test or measurement that proves it.

## Security and access

| Control | Implementation | Proof |
|---|---|---|
| Helper sign-in | `HELPER_PIN`; a successful sign-in gets an HMAC-SHA256 signed, 12-hour session cookie; the key lives in the data volume (mode 0600) and includes the PIN, so changing the PIN signs everyone out | `test_auth.py`: `test_pin_locks_the_api`, `test_changing_the_pin_signs_everyone_out`, `test_forged_or_expired_cookies_are_refused` |
| Brute-force protection | 5 wrong PINs in 5 minutes from one address → 429; constant-time PIN comparison | `test_wrong_pin_is_rate_limited` |
| Safe by default with no PIN | the dashboard and its API answer only this computer and its local network; any request that arrives through a tunnel or proxy (forwarding headers) gets a locked page | `test_no_pin_a_visitor_through_a_tunnel_sees_nothing`, `test_no_pin_an_internet_address_without_a_tunnel_sees_nothing` |
| Phone line authenticity | every Twilio webhook must carry Twilio's HMAC signature for its exact URL (constant-time compare); a forged, missing or junk header is 403; a body over 64 KB is 413 | `test_unsigned_or_forged_webhooks_are_refused`, `test_a_junk_signature_header_is_a_403_not_a_crash`, `test_a_huge_webhook_body_is_refused` |
| Voice endpoint cannot be abused | `/api/tts` voices only lines the agent itself said in a live call | `main._spoken` |
| Browser hardening | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin` on every response; `Cache-Control: no-store` on every API response; a strict Content-Security-Policy on the public check page | `main.guard`, `verify_page.py`, `test_the_check_page_shows_no_personal_data_and_is_locked_down` |
| Upload limits | 25 MB recording, 4 MB utterance, 12 MB image | `test_stt_refuses_a_huge_upload` |
| Input validation | Pydantic models with length limits on the JSON request bodies; settings with the wrong shape are refused with a reason | `test_settings_with_the_wrong_shape_are_refused` |
| Secrets | API keys only from the environment; the Twilio token is never logged (only what is wrong with its shape) | `config.py`, `main.lifespan` |

### Sign-in across many instances (v1.10.0)

- With `REDIS_URL`, the wrong-PIN lockout is one counter for the whole fleet, so guesses cannot be spread across
  instances, and signing out revokes the session on every instance until it would have expired.
- Without Redis, or while Redis is away, the same rules hold per instance from memory; no helper is ever locked out
  by an infrastructure fault.
- `/metrics` answers only the local network, or a bearer token (`METRICS_TOKEN`), compared in constant time.

## Privacy and consent

| Control | Proof |
|---|---|
| Consent is the first question; nothing is recorded or stored before a yes, and a hang-up before consent leaves nothing behind | `test_before_consent_the_last_step_saves_nothing`, `test_hangup_mid_call_saves_nothing_and_the_live_panel_shows_no_words`, `test_a_photo_before_consent_is_not_stored` |
| Data minimisation: the durable record begins at the confirmed read-back | `dialogue.Call` |
| OTP, PIN, bank, Aadhaar and password mentions are redacted from the transcript | `SENSITIVE` in `nlu/lexicon.py` |
| Delete on request after a spoken yes; the record book keeps a salted tombstone that cannot be traced back | `test_delete_my_data_needs_a_yes`, `test_a_deleted_receipts_fingerprint_cannot_be_traced_back` |
| The public check page shows whether a receipt is genuine, never who it belongs to | `test_the_check_page_shows_no_personal_data_and_is_locked_down` |
| Phone recordings are copied to the receipt and deleted from Twilio | `test_the_recording_is_kept_with_the_receipt_and_deleted_from_twilio` |

## Data integrity

| Guarantee | Proof |
|---|---|
| Every receipt, recording, photo and check-in answer is a line in a SHA-256 hash chain | `test_recordings_photos_and_checkins_are_sealed` |
| Any change to a sealed detail is detected; editing an old line breaks every later line | `test_any_sealed_detail_or_word_counts`, `test_editing_an_old_line_breaks_every_later_check` |
| A tampered record cannot gain new stamps, check-ins or letters (409) | `main.py`, `test_v170_fixes.py` |
| Receipt numbers are never reused | `counters` table, `store.py` |
| Concurrent sealing keeps one unbroken chain | `test_sealing_from_many_calls_at_once_keeps_the_book_linked`, load test below |

## Reliability

| Mechanism | Proof |
|---|---|
| Every external call is capped for the whole request, retries included (Sarvam 6 s / 2.5 s phone, LLM 8 s / 2 s phone) with a defined fallback | [FALLBACKS.md](FALLBACKS.md), `test_slow_sarvam_voice_is_cut_off_retries_included`, `test_a_slow_llm_is_dropped_at_its_limit` |
| Our own speech-to-text failure is never counted against the caller | `test_api_stt_answers_502_quickly_when_sarvam_hangs`, browser check: question asked again 2.1 s after a hung Sarvam |
| One lock per call, so one slow caller never delays another | `test_calls_do_not_share_a_lock` |
| Bounded memory without dropping calls: ended calls leave after 30 min, silent ones after 2 h, a full table answers new calls 503 (v1.11.0); bounded voice cache | `callstate.py`, `main._tts_cache` |
| Pinned dependency versions for a reproducible build | `backend/constraints.txt`, `Dockerfile` |
| Health endpoint for probes | `GET /api/health` |

## Measured load test

`backend/tools/load_test.py` starts the real server (uvicorn, one process, exactly as `docker compose up` runs it) with a
fresh database and no keys, runs N virtual workers in parallel, each making whole calls through the HTTP API
(consent → details → village → read-back yes → receipt sealed and PDF rendered → share? no → PDF download), then
stops the server and audits the database it wrote.

```
cd backend && python tools/load_test.py 20 5     # 20 simultaneous callers x 5 whole calls = 100 calls
```

Measured 13 Dec 2026 on a 4-core x86-64 container, Python 3.12:

| Run | Calls | Errors | Receipts correct | Record book | Throughput |
|---|---|---|---|---|---|
| 20 simultaneous callers × 5 calls | 100 | **0** | **100 / 100** (village, days, phone exactly as each caller said) | **100 lines, verifies from line 1** | **121 whole calls / minute** |
| 5 simultaneous callers × 10 calls | 50 | **0** | **50 / 50** | **50 lines, verifies** | **127 whole calls / minute** |

Server-side latency per step (milliseconds):

| Step | p50 (20 callers) | p95 (20 callers) | p50 (5 callers) | p95 (5 callers) |
|---|---|---|---|---|
| Start a call | 31.5 | 80.7 | 28.4 | 46.4 |
| Consent answer | 28.0 | 78.0 | 26.8 | 63.9 |
| Details answer (extraction) | 30.4 | 200.7 | 27.8 | 63.5 |
| Village answer | 31.0 | 195.2 | 30.0 | 65.2 |
| Read-back yes: receipt saved, sealed, application PDF rendered | 9,285 | 9,742 | 2,046 | 2,126 |
| Application PDF download | 79.1 | 116.0 | 71.2 | 112.8 |

Reading the numbers: the conversation itself stays fast under load (p95 at or below about 200 ms with 20 people
talking at once). The receipt step is where the heavy, worth-it work happens (a shaped, multi-script PDF with a QR
and a sealed record-book line, about 0.46 s of CPU each, see [LATENCY.md](LATENCY.md)); one process renders about
two receipts a second, so simultaneous receipts queue behind each other. That makes the capacity of one container
about 120 complete calls a minute, roughly 7,000 an hour, and the scale lever is clear: render receipts on a worker
pool or more processes (see the scale-out path in [ARCHITECTURE.md](ARCHITECTURE.md#scale-out-path)).

## Scale-out backends (v1.10.0)

PostgreSQL (`DATABASE_URL`), Redis (`REDIS_URL`), RQ workers (`BACKGROUND_JOBS=rq`), Prometheus and Grafana, and the
Twilio/Exotel telephony seam are described, with why each was chosen and how each scales, in
[SCALING.md](SCALING.md). The whole automated test suite passes on PostgreSQL 16 as well as SQLite.

## Operations

| Need | How |
|---|---|
| Start | `docker compose up` (no `.env` needed); Windows: `Start-KaamKiRasid.ps1` |
| Configure | environment variables, all optional, documented in `.env.example` and the README |
| Persist | one volume `/data`: the SQLite database, media files and the session key |
| Back up | copy the `/data` volume; the record book makes any later change to a restored copy detectable |
| Check | `GET /api/health`; the start-up log states the voice, extractor, PIN and phone-line mode in one line |
| Phone line | `tools/twilio_check.py` checks a live Twilio set-up; `tools/phone_sim.py` drives a whole signed call locally |
| Regression | `python -m pytest -q` (966 tests, about 2 minutes, no keys or network) |
