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

## Sustained load (v1.12.0)

`backend/tools/soak_test.py` starts the real server, brings in simulated callers over a ramp, keeps each stage at its
level, finishes every call under way at the end (never cuts one off), then audits the database the server wrote. A
session is a simulated caller over HTTP running complete web conversations (start, consent, details, village,
read-back "yes" which seals the receipt, "no" to sharing) with 2 to 6 s of think time per turn, one call after
another. It is **not** a phone (PSTN) call and uses no speech or AI provider: the numbers measure this code, its
database and Redis, not Twilio, Sarvam or an LLM. A call counts as completed only if every step answered as expected
and its receipt held what the caller said; 2% of receipts' application PDFs are downloaded and opened.

Measured 13 Dec 2026 on one 4-core x86-64 container (Python 3.12), the load generator on the same 4 cores: three
uvicorn workers, live calls in Redis 7 (`CALL_STATE=redis`), PostgreSQL 16.2, `PDF_MODE=lazy`, rules-only
extraction. Ladder: each stage ramped over 60 s and held 60 s.

| Sessions | Calls completed / started | Failed | Requests / s | All requests p50 / p95 / p99 (ms) | Receipt step p95 (ms) | PDFs opened | Server CPU avg / max (% of one core) | Server memory max (MB) |
|---|---|---|---|---|---|---|---|---|
| 10 | 50 / 50 | 0 | 2.1 | 10.1 / 17.4 / 26.4 | 20.7 | 0 / 0 | 2 / 6 | 317 |
| 50 | 237 / 237 | 0 | 9.9 | 9.2 / 15.8 / 18.6 | 18.6 | 5 / 5 | 8 / 52 | 354 |
| 100 | 472 / 472 | 0 | 19.3 | 9.6 / 19.3 / 67.1 | 25.2 | 13 / 13 | 17 / 90 | 407 |
| 250 | 1,185 / 1,185 | 0 | 48.9 | 8.3 / 15.5 / 23.7 | 20.6 | 15 / 15 | 33 / 99 | 485 |
| 500 | 2,368 / 2,368 | 0 | 97.6 | 9.3 / 22.2 / 67.2 | 30.1 | 38 / 38 | 69 / 189 | 698 |

**1,000 sessions for 10 minutes, first run (1.11.0 table policy): failed.** 3,407 of 22,756 calls completed (15%);
19,349 failed at "start call" with 503 "busy" after their retries; p95 14.6 s. Cause: finished calls stayed in each
instance's live-call table for their full 30 minutes, so with about 300 calls a minute the 5,000-call table filled
with finished calls and refused new ones (the retries then loaded the load generator to 92% of a core). Even so the
audit was clean: 7,719 receipts for 7,719 completed calls, none missing, none doubled, none with a changed field, the
record book verifying over 7,719 lines. The failure mode was refusal, never corruption. Fixed in 1.12.0 (finished
calls, and with Redis any call already saved there, make room; a call in progress is still never dropped), with four
regression tests.

**1,000 sessions for 10 minutes, second run (1.12.0, one load-generator process): every call completed.** 13,635 of
13,635 calls completed (1,161 a minute), no failures, no retries, 280 of 280 PDFs valid, audit clean over 13,635
receipts. Latency p50 2.4 s, p95 14.6 s: the single load-generator process sat at 87% of its one core while the server
used 97% of the three cores it had (243% at peak), so the generator, not the server, set the pace. Hence the
load generator now splits its callers over several processes (`--procs`) and runs one extra caller in a quiet
process (the probe) to see the server without the generator's own queueing.

**1,000 sessions for 10 minutes, third run (1.12.0, 3 load-generator processes plus the probe): every call completed;
the latency target was not met on this machine.**

| Measure | Result |
|---|---|
| Calls completed / started | **21,230 / 21,230** (0 failed, 0 retries, 0 HTTP errors) |
| Throughput | 1,851 whole calls a minute, 185 requests a second, for 688 s |
| Latency seen by the 1,000 callers, all requests | p50 895 ms, p95 4,895 ms, p99 6,666 ms (target p95 at most 1,000 ms: **not met**) |
| Receipt step (read-back yes, receipt sealed) | p50 1,299 ms, p95 5,441 ms |
| One caller measured at the same time from a quiet process (probe, 2,610 requests) | p50 16.6 ms, p95 602 ms, p99 1,280 ms; 435 of 435 calls correct |
| PDFs downloaded and opened | 424 of 424 valid |
| Audit | 21,665 receipts (21,230 calls plus 435 probe calls): none missing, none doubled, no field changed, numbers unique, record book verifies over 21,665 lines |
| CPU (4 cores shared by everything) | server avg 156% of a core (max 261%), load generator avg 150%, plus PostgreSQL and Redis |
| Server memory | max 1,447 MB over its 5 processes |

What this shows: at 1,000 simultaneous callers the system completed every call and kept every receipt exact, and
it did so at 1.6 times the throughput of the second run. What it does not show: a p95 under one second for those
callers. The four cores were shared by three server workers, three load-generator processes, PostgreSQL and Redis,
so the callers' figure includes waiting for a CPU on the generator's side; the probe, which waited only for the
server, saw a p95 of 0.6 s. Separating the two needs the generator on a second machine (pending), and the tool
reports the failed assertion and exits non-zero rather than hide it. JSON reports of all three 1,000-session runs
are kept with the release hand-over (`soak-run1-ladder-and-failed-1000.json`, `soak-run2-1000.json`,
`soak-run3-1000-procs3.json`).

Re-run it:

```
cd backend
python tools/soak_test.py --stages 10:60,50:60,100:60,250:60,500:60 --ramp 60 --workers 3 \
    --redis redis://127.0.0.1:6379/0 --database-url postgresql://... --report soak-ladder.json
python tools/soak_test.py --stages 1000:600 --ramp 60 --workers 3 --procs 3 \
    --redis redis://127.0.0.1:6379/0 --database-url postgresql://... --report soak-1000.json
```

## Measured load test

(v1.9.0: one process, SQLite, the application PDF rendered inside the receipt step. Kept for comparison: with
`PDF_MODE=lazy` the receipt step is about 20 to 30 ms p95, see above.)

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
| Back up | `python tools/backup.py backup kkr.tar.gz` (v1.12.0): every table in one consistent snapshot plus every file, with a manifest of SHA-256 sums and the record book's head; safe while the app runs. Or copy the `/data` volume (SQLite) / `pg_dump` (PostgreSQL) |
| Restore | `python tools/backup.py restore kkr.tar.gz --data <new folder>`: only into a new folder, refuses a changed archive, then verifies every receipt and file against the record book. With `DATABASE_URL` set it restores into PostgreSQL: the SQLite → PostgreSQL migration path |
| Verify in place | `python tools/backup.py verify`: the record book from line 1, every receipt's details and every fingerprinted file; exit 1 on any mismatch |
| Check | `GET /api/health`; the start-up log states the voice, extractor, PIN and phone-line mode in one line |
| Phone line | `tools/twilio_check.py` checks a live Twilio set-up; `tools/phone_sim.py` drives a whole signed call locally |
| Regression | `python -m pytest -q` (1,066 tests, about 2 minutes, no keys or network; 2 need PostgreSQL) |
