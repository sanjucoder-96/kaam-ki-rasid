# Changes for the final round

## Version 1.15.0 (13 Dec 2026): the last failure-test finding fixed: an older copy just after Redis returns

On top of 1.14.0. 1,079 tests on Python 3.12: 1,078 pass with SQLite and 1,078 with PostgreSQL 16 (one
database-specific test skips in each run), and 1,077 with every live call in Redis 7 (two skip).

- **Cause of the last failed calls in `redis_outage_3` found and fixed.** Just after Redis came back, an instance
  loaded the copy of a call in Redis while the newest copy was still waiting to be written back by the instance that
  had served the call during the outage (its flusher runs every 2 s); the older copy answered and the consent
  question came back. Now a copy loaded from Redis that is older than what the caller's side has seen (`seq` on the
  web, the step on the phone) answers 503 "try again" for up to `STALE_COPY_WAIT_SECONDS` (default 10); after that it
  answers anyway, so a call whose newest copy died with its instance is never stuck (it is asked a question again).
  The in-process store (one instance, no Redis) is never refused. Two new tests reproduce the race and fail on
  1.14.0.
- **Found on the way: a new call was stored one change behind its screen.** The start response's `seq` was counted
  after the call was written to Redis, so another instance loaded a copy one behind. Harmless on 1.14.0, but the first
  build of the fix above then said "try again" to first turns that reached another instance: its `redis_outage_3`
  re-run failed 14 calls (503 until the caller gave up) and was not shipped. The call is now stored after the count;
  a test covers it (fails without the change). `redis_outage_3` on this code: 712 of 712 calls completed, none failed (98 turns answered 503 during the 10 s outage, none after it).
- **Full failure-injection pass on this code** (all 11 scenarios, same settings as before): 54 of 54 assertions passed across 11 scenarios; in every scenario every completed call's receipt was present once and exact and the record book verified. The same full pass on 1.14.0 (2026-12-13 10:55 UTC): 54 of 54 assertions, with 2 of 716 calls failed in `redis_outage_3` (the race fixed here). Results:
  [docs/PRODUCTION-READINESS.md](docs/PRODUCTION-READINESS.md#full-pass-on-1150).

## Version 1.14.0 (13 Dec 2026): two failure-test findings fixed: an older copy of a call never answers, a hanging LLM no longer queues turns

On top of 1.13.0. 1,076 tests on Python 3.12: 1,075 pass with SQLite and 1,075 with PostgreSQL 16 (one
database-specific test skips in each run), and 1,074 with every live call in Redis 7 (two skip).

- **An older copy of a call no longer answers** (found by the `redis_outage_3` failure test: 16 of 718 calls failed
  on 1.13.0). With Redis away and a call's turns spread over several app processes, a process holding an older copy
  of the call answered from it and the call went back a question. Every answer now carries `seq`, the number of
  changes the call has seen; the call screen sends back the last one, and a process serving its own copy while Redis
  is away answers a newer screen 503 "try again" (`kkr_calls_refused_total{reason="stale_copy"}`), so the retry
  reaches the newest copy. On the phone, a Twilio webhook a step ahead of the copy is held a second and asked
  again. With Redis up, or with one process, nothing changes. Re-run on this code: 709 of 711 calls completed, 88
  turns answered 503 during the 10 s outage and none after; 2 calls still failed (their details answer met the
  consent question; cause not yet pinned down). Receipts exact, record book verifying.
- **LLM bulkhead** (found by `llm_outage`: 29 of 217 details turns took over 4 s on 1.13.0). While the LLM hung,
  turns queued behind the hanging requests and each waited out the 8 s limit until the breaker had counted 3
  failures. Now at most `LLM_MAX_INFLIGHT` (default 4) LLM requests run at once per process; a turn that finds them
  all busy goes straight to the rules (`kkr_fallbacks_total{dependency="llm",reason="busy"}`). Re-run: 6 of 233
  details turns over 4 s (the requests already in flight when it hung); median turn while it hung 6.6 ms (was
  8,007 ms).
- Tests: `test_stale_copy_v1140.py` (5) and `test_bulkhead_v1140.py` (2); the stale-copy web and phone tests fail
  without their guards. The soak and failure tools send back `seq` as the call screen does. The other nine failure
  scenarios were not re-run on this code.

## Version 1.13.0 (13 Dec 2026): failure injection, a turn an outage cuts short is undone, alerts, scans, engineering report

On top of 1.12.0. 1,069 tests on Python 3.12: 1,068 pass with SQLite and 1,068 with PostgreSQL 16 (one
database-specific test skips in each run), and 1,067 with every live call in Redis 7 (two skip). The whole story,
with every number measured and every gap named, is in [docs/ENGINEERING-REPORT.md](docs/ENGINEERING-REPORT.md).

- **Failure injection, 11 scenarios** (`backend/tools/chaos_test.py`, JSON report): lost responses, worker killed,
  app restart (memory and Redis), Redis outage (one and three processes), PostgreSQL outage, database connections
  exhausted (new), duplicate Twilio webhooks, LLM hang and 429, Sarvam hang. Second pass on this code: 54 of 54 assertions, every receipt exact in every scenario. Results:
  [docs/PRODUCTION-READINESS.md](docs/PRODUCTION-READINESS.md#failure-injection-v1130).
- **Bug found by failure injection and fixed**: during a 10 s PostgreSQL outage, a turn could move the call on and
  then fail on the database; the app answered "sorry, say that again", the caller's repeat answered the next
  question, and 45 of 726 calls ended in "we will call you back". Now a turn stopped by an outage (database or shared
  call state) is undone field by field and answered 503 "try again"; the call screen resends it with the same
  Idempotency-Key and it runs on the same question. A bug, as opposed to an outage, still gets "say that again".
  Three tests (`test_outage_turn_v1130.py`); they fail on 1.12.0.
- **Alert rules** (`deploy/prometheus/alerts.yml`, loaded by the scale stack): instance down, 5xx above 2%, slow
  turns, calls refused, database unreachable, database reconnects, Redis unreachable, provider breaker open, provider
  fallbacks, jobs on the thread fallback, calls without receipts. Each says what to do. `promtool check rules` and
  `promtool test rules deploy/prometheus/alerts.test.yml` pass.
- **Security scans**: `pip-audit` finds no known vulnerabilities in any pinned dependency; `bandit` finds no
  high-severity issue in `backend/app` (the one medium is reviewed in the report). The load tool's temporary files
  now use `mkstemp`.
- **CI workflow** in `deploy/ci/ci.yml`: the suite on SQLite, PostgreSQL and Redis, the scans, a lint gate, the alert
  tests and the compose check. Not active until copied to `.github/workflows/` (that push needs a token with the
  `workflow` scope); every command in it was run locally.
- Chaos tool: the worker-kill scenario counts only uvicorn workers (it counted multiprocessing's resource tracker as a
  fourth, failing its own check); the new exhaustion scenario retakes freed slots before the app can.

## Version 1.12.0 (13 Dec 2026): sustained load, breakers, duplicate webhooks, outages answer "try again"

On top of 1.11.0. 1,066 tests on Python 3.12: 1,065 pass with SQLite and 1,065 with PostgreSQL 16 (one
database-specific test skips in each run), and 1,064 with every live call in Redis 7 (two skip). Measured with two new
tools, `backend/tools/soak_test.py` (progressive and sustained load, JSON report) and `backend/tools/chaos_test.py`
(failure injection, JSON report); results in
[docs/PRODUCTION-READINESS.md](docs/PRODUCTION-READINESS.md#sustained-load-v1120).

- **1,000 simulated sessions for 10 minutes** (PostgreSQL 16, Redis 7, three workers, one 4-core machine shared
  with the load generator): 21,230 of 21,230 calls completed, 0 failed, 1,851 calls a minute; the audit found every
  receipt present once and exact, and the record book verifying over 21,665 lines. Latency seen by the callers was
  p95 4.9 s, so the 1 s target was not met on this machine (a caller measured from a quiet process at the same time
  saw p95 0.6 s); a run with the load generator on a second machine is pending.
- **Bug found by the 1,000-session soak and fixed**: 1.11.0 kept finished calls in the live table for their full
  30 minutes, so under sustained load the table (5,000 per instance) filled with finished calls and new calls got
  "busy" (the first 1,000-session run completed 15% of its calls). Now finished calls make room first, and with
  `CALL_STATE=redis` the instance's table is only a cache of what Redis holds, so it never refuses while its calls are
  saved there. A call in progress is still never pushed out.
- **Receipts first, PDFs after** (`PDF_MODE`): `inline` (default, as before), `lazy` (the application PDF is made
  on its first download) or `background` (a background job makes it at once). The sealed receipt no longer waits
  ~0.4 s of PDF and thumbnail rendering per call; a lost job costs nothing, the download makes the PDF.
- **Circuit breakers** (`app/resilience.py`) for the LLM, Sarvam speech-to-text and Sarvam text-to-speech: after
  `CIRCUIT_FAILURES` (3) failures in a row the dependency is skipped for `CIRCUIT_COOLDOWN_SECONDS` (30), so a dead
  provider costs three timeouts, not one per call; one trial request then closes it again. HTTP 429 counts as failure.
- **PostgreSQL reconnect**: a dropped connection (server restart, network) is reopened before the next statement
  outside a transaction; inside one, the transaction fails as a whole and nothing is half-saved.
- **Outages answer "try again"**: PostgreSQL unreachable or SQLite locked answers 503 with `Retry-After` (other
  database errors stay 500); a call that lives on another instance while Redis is away answers 503, not 404; calls
  saved while Redis was away are written back by a background flusher as soon as it returns.
- **Duplicate telephony webhooks**: every `<Gather>` address carries the step it belongs to (`&s=N`, covered by
  Twilio's signature). A webhook that arrives twice (Twilio retrying, a proxy resending) gets the first answer's
  TwiML again and never advances the call; a first webhook twice makes one call; a status or recording webhook twice
  hangs up once and keeps one copy. Counted in `kkr_duplicates_suppressed_total{kind="phone_webhook"}`.
- **Startup race fixed** (found by the multi-worker probe): several workers starting together on one PostgreSQL could
  race on `CREATE SCHEMA`; schema creation now holds an advisory lock.
- **Shared across instances**: the agent lines `/api/tts` may voice (Redis, with `CALL_STATE=redis`), and the trial
  console's per-call tickets (key derived from `DATA_DIR/session.key`, was per process).
- **Backup, restore and verify** (`backend/tools/backup.py`): a logical backup (one JSON line per row, every file,
  a manifest with SHA-256 sums and the record book's head) read in one consistent snapshot while the app runs; restore
  only into a new folder, refusing a changed archive, then verify (the record book from line 1, every receipt's
  details and every fingerprinted file against its line). Restoring a SQLite backup with `DATABASE_URL` set is the
  migration path to PostgreSQL, tested both ways.
- `kkr_live_calls` counts unfinished calls only (it counted finished ones still held for retries).
- New metrics: `kkr_pdf_render_seconds`, `kkr_circuit_open{dependency}`, `kkr_circuit_skips_total`,
  `kkr_db_reconnects_total`.
- Tests: `test_pdf_mode_v1120.py` (5), `test_resilience_v1120.py` (10), `test_phone_dedupe_v1120.py` (10),
  `test_backup_v1120.py` (6), and 10 more in `test_callstate_v1110.py`; five pinned `<Gather>` addresses in
  `test_phone.py` now include `&s=`.

## Version 1.11.0 (13 Dec 2026): calls in Redis, never evicted; idempotent turns and receipts

On top of 1.10.0. 1,025 tests pass on Python 3.12: with SQLite, with PostgreSQL 16, and with every live call stored in
Redis 7 (`CALL_STATE=redis`).

- **Live call state** (`app/callstate.py`, `CALL_STATE=redis`): calls in progress live in Redis as versioned JSON,
  shared by every instance and reloaded after a restart; a per-call distributed lock (token-owned, self-expiring)
  serialises one call's turns across instances. A Redis outage keeps calls going from the instance's copy and writes
  them back later.
- **No silent eviction**: the 200-call LRU is gone. Ended calls leave after 30 minutes, silent ones after 2 hours; a
  full table (`MAX_LIVE_CALLS`) answers new calls 503 "busy" with `Retry-After` (a spoken "busy" on the phone line).
- **Idempotency**: `Idempotency-Key` on turns and call starts; one receipt per call, enforced by a `receipt_calls`
  primary key, so retries, replays and racing instances never add a receipt or a record-book line.
- **Call screen**: every turn carries an Idempotency-Key and is retried twice after a network drop or a 503.
- New metrics: `kkr_calls_refused_total`, `kkr_calls_expired_total`, `kkr_call_state_loads_total`,
  `kkr_call_state_saves_total`, `kkr_duplicates_suppressed_total`.
- Tests: `test_callstate_v1110.py` (15), `test_idempotency_v1110.py` (7).

## Version 1.10.0 (13 Dec 2026): PostgreSQL, Redis, background workers, metrics, Twilio + Exotel

On top of 1.9.0. 1,003 tests pass on Python 3.12 with SQLite, and the same suite passes on PostgreSQL 16.
Every new backend is optional, switched on by one setting, and falls back safely. Guide: [docs/SCALING.md](docs/SCALING.md).

- **PostgreSQL** (`DATABASE_URL`): `app/db.py` gives `store.py` a PostgreSQL connection (psycopg 3) that speaks its
  SQL unchanged; one schema per data directory; record-book appends take a transaction-level advisory lock so two
  instances can never fork the hash chain. The whole test suite passes on PostgreSQL 16.
- **Redis sign-in state** (`REDIS_URL`, `app/authstate.py`): the five-wrong-PINs lockout is shared by every instance
  (fixed window, `SET NX EX` + `INCR`), and signing out revokes the session everywhere, so a copied cookie stops
  working. Every Redis call falls back to the instance's memory during an outage.
- **Background workers** (`BACKGROUND_JOBS=rq`, `app/tasks.py`): Twilio recording start and delete run on an RQ
  worker with retries (5 s, 30 s, 120 s) and a 60 s limit; if Redis is away the job runs on a thread instead.
  RQ chosen over Celery (more machinery than these jobs need) and ARQ (asyncio-only; these jobs are synchronous).
- **Prometheus metrics** at `/metrics` (`app/metrics.py`, no new dependency): request latency histogram and counts
  by route template, live calls, calls and receipts by channel and language, fallbacks by dependency and reason,
  sign-ins, background jobs, build version. Local network or `METRICS_TOKEN` bearer only.
- **Grafana**: `deploy/grafana/` provisions the Prometheus data source and a ten-panel service dashboard.
- **One-command stack**: `docker compose -f docker-compose.yml -f deploy/docker-compose.scale.yml up --build` starts
  the app, PostgreSQL 16, Redis 7, an RQ worker, Prometheus and Grafana. The plain `docker compose up` is unchanged.
- **Telephony seam** (`TELEPHONY_PROVIDER`, `app/telephony.py`): Twilio (the full voice line, default) and Exotel, an
  Indian carrier: places an outbound call into an Exotel call flow through Exotel's Voice API v1 `Calls/connect`.
- Tests: `test_scale_v1100.py` (sign-in state on memory and Redis, two instances sharing a lockout and a sign-out,
  Redis outage, RQ queue, thread fallback) and `test_telephony_v1100.py` (provider choice, Exotel request format,
  failures without secrets), plus `test_metrics.py`.

## Version 1.9.0 (13 Dec 2026): production-readiness docs, real-world scenarios, virtual load test

On top of 1.8.1. 966 tests pass on Python 3.12.

- **Virtual load test** `backend/tools/load_test.py`: starts the real server, runs N simultaneous virtual callers through
  whole calls, then audits the database. Measured: 100 whole calls from 20 simultaneous callers, 0 errors, 100/100
  receipts exactly as said, an unbroken 100-line record book, 121 whole calls a minute from one process.
- **docs/ARCHITECTURE.md** rewritten with Mermaid diagrams: system context, components, one answer end to end, the call
  state machine, the receipt lifecycle, the record book, concurrency model, deployment and the scale-out path.
- **docs/SCENARIOS.md**: 40+ real-world situations (worker, messy conversation, job card, the law's clocks, trust,
  infrastructure) and how each is handled, with the test that proves it.
- **docs/PRODUCTION-READINESS.md**: security and access, privacy and consent, data integrity, reliability, the measured
  load test and operations, each control mapped to code and tests.
- The API reports version 1.9.0.

## Version 1.8.1 (13 Dec 2026): mid-call "who are you?" and "hello, can you hear me?"

On top of 1.8.0. 966 tests pass on Python 3.12 (61 new).

- **"आप कौन हो?" in the middle of the details** (the 12 Dec off-script check got "Sorry, I didn't understand" and a
  strike): at the details questions the agent now says who it is, then asks the same question again, free twice per
  question. Still only at consent or the details questions, never as a yes at the read-back. 16 more variants:
  "आप कौन हो", "तुम कौन हो", "यह सरकारी है क्या", "sarkari hai kya", "who are you people" ...
- **"Hello, can you hear me?"** at any question (`HEARING_CHECKS`, 34 phrases in hi/Hinglish/en/te/kn/od) asks for the
  question again, free twice per question, like "फिर से बोलिए". Whole replies only: "hello, my name is Ramesh" still gives
  the name and "hello, yes" is still a yes.

## Version 1.8.0 (13 Dec 2026): audit-ready docs, more phrases, date-independent tests

Built on `main` of 13 Dec (1.7.0, the 12 Dec consent/follow-up commit and the 13 Dec call-screen refresh), which it
includes. 905 tests pass on Python 3.12 (607 on `main` once its date bug is fixed, plus 298 new).

- **Tests no longer depend on the day they are run.** On `main`, four phone tests failed from 13 Dec to 3 Jan: "today + 2"
  fell in the sample Bihar farm pause (15 Dec to 5 Jan), the call moved the start date past it, and the date check
  failed. `tests/test_phone.py::start_date` now picks a date outside every sample pause (test change only).
- **More whole-reply phrases, each tested both ways** (`nlu/lexicon.py`, `tests/test_phrases_v180.py`, see
  `docs/PHRASE-MATCHING.md`): 69 more complete yes-replies at yes/no questions ("yes please", "please go ahead",
  "let's start", "that's correct", "I agree", and English written in Devanagari by the speech-to-text: "श्योर",
  "ऑफ़ कोर्स", "करेक्ट"); 57 more consent-time questions answered with who we are ("who is this?", "is this a
  government service?", "why record?", "कौन बोल रहा है?", "रिकॉर्ड क्यों करोगे?", "మీరు ఎవరు?", "ನೀವು ಯಾರು?", "ଆପଣ କିଏ?"); and 53
  phrases like "I need work" / "मुझे काम चाहिए" / "నాకు పని కావాలి" / "ನನಗೆ ಕೆಲಸ ಬೇಕು" / "ମୋତେ କାମ ଦରକାର" at the details question
  now go straight to "What is your name?" instead of "Sorry, I didn't understand" and a strike. Bare "go", "not",
  "right", "start" are still not yes-words; a phrase asked as a question ("sure?") is not a yes.
- **Docs for judges and code auditors:** `docs/ARCHITECTURE.md`, `docs/FALLBACKS.md`, `docs/LATENCY.md`,
  `docs/TESTING.md`, `docs/PHRASE-MATCHING.md`, and a "For Judges and Code Auditors" table at the top of the README.
  README fixes: test badge (553 → 905), the deadline rule in the step table, the `SEED_SAMPLE_DATA` default, the
  pitch-deck link labelled as the Round 2 deck.
- **Latency benchmark:** `backend/tools/bench_turns.py` (whole calls through the HTTP API, rules only). Measured:
  call turn p50 4.7 ms, p95 6.0 ms; receipt made (save + seal + PDF) p50 462 ms.

## Version 1.7.0 (11 Dec 2026): Sandeep's test findings, and the agent's voice in the call recording

Built on `main` of 10 Dec, which it includes: 1.6.1 plus two commits (the Twilio trial-console set-up, and the allocation-deadline, wage-draft and extraction fixes). Each finding was reproduced with fresh fictional workers before it was changed. 586 tests pass (556 on `main`) on Python 3.12 and 3.13, and the browser suites pass in headless Chrome (the 1.6.0 and 1.6.1 ones with their demo dates moved a day for `main`'s deadline rule), with a new check that plays back a saved call recording.

### 1. The stamp date, and dates that disagreed

- **A stamp date saves.** On a fresh receipt (call 13 Dec 2026, start 15 Jan 2027) a stamp date of 24 December saves, the allocation deadline becomes 30 January 2027, the sealed PDF and its QR check stay unchanged and green, and the record book gains one sealed line. The 400 is the check that a stamp can't be dated before the day the receipt was made, so KKR-0002's saved made-at date must have been later than 24 December, most likely because it was made while `DEMO_TODAY` was set later. The tamper demo, which moves the made-at date and the deadline two days on purpose, is what turns the QR red and shows 1 February instead of 30 January.
- **The tamper demo can no longer be mistaken for a real record.** While a receipt is in the tamper demo, saving a stamp or case date, a check-in call, adding a card and drafting a letter are refused (409) with the sentence “This receipt is in the tamper demo … Press ‘Undo the change’ on this receipt first”. The receipt card shows the moved dates next to the sealed ones.
- **A refused save says why and keeps what was typed.** Before, the field went blank. Now the typed date stays and the reason shows under it, e.g. “The stamp date (12 December 2026) is before this receipt was made (13 December 2026). Enter a date on or after 13 December 2026.”
- **Three labelled dates.** The application section shows the requested start, the official receipt (stamp) date and the allocation deadline (provisional until the stamp date is entered), with the rule in one sentence: 15 days from the later of the receipt date and the requested start. The note under the deadline in the PDF now states the same rule; it still described the old one. Clearing the stamp date makes the deadline provisional again.

### 2. An unpaid-wages complaint opened under an older worker

- **The call updates the right case.** With two fresh workers (different names and cards), “काम मिला लेकिन मज़दूरी नहीं मिली” on the second worker's check-in updates the second case, and its unpaid-wages PDF names that worker and receipt; the work-demand PDF stays separately downloadable. The no-work path still drafts the unemployment allowance application.
- **What could open the older case:** the dashboard listed receipts by their saved made-at time, which the tamper demo moves, so an older tampered receipt could sit above a newer one; a returning caller's receipt was picked the same way. Both now go by receipt number (newest first, samples last). The check-in screen and the list of drafts now say which receipt and worker they belong to.
- Unknown wage amounts and dates print as a blank for the union to fill in.

### 3. 14 days printed as 15, and a different job-card number

- **The job-card reader swallowed the next number.** “… बटा 112, 15 जनवरी से 14 दिन” was read as card …/11215 with no start date, and the same happened in Odia, Telugu and Kannada. A number followed by a month, or by days or weeks, now ends the card.
- **The LLM can't turn a date into the days.** Sarvam-105b or Groq can no longer replace the requested days with a number that wasn't said as a duration (the 15 of “15 January”), and its instructions no longer use 15 days as the example.
- **Every paper prints the confirmed days.** “Days of work asked for” is a row in the application, the block-office application and every letter, the refusal letter included (it printed none). The deadline is labelled as the legal deadline, so its “15 days” isn't read as the days asked for.
- The original PDF's deadline and voice-proof sections render once (checked).

### 4. Wage compensation and spoken deadlines

- **₹16.74 for 9 days is what the law gives.** Sch. II para 6(1): 0.05% of the unpaid wages per day of delay “beyond the sixteenth day of closure of muster roll”. Closure 31 Dec 2026 and complaint 25 Jan 2027 make 17 to 25 January, 9 days: ₹3,720 × 0.05% × 9 = ₹16.74. ₹18.60 would also count 16 January. The amount is unchanged and now labelled “Estimated compensation (so far)”, with its working and dates: “9 days (17 January 2027 to 25 January 2027)”, “₹16.74 (9 days × ₹1.86 a day, that is 0.05% of the unpaid wages a day)”.
- **Each spoken deadline says which deadline it is:** the last date to give work, to pay wages (“this is separate from the last date to give work”), to look into a complaint, or to resolve it. After “wages didn't come” the agent says the wage deadline is separate from the deadline to give work.

### 5. Complaint and appeal screens

- **District letter:** “Draft prepared for the district, not sent yet” until a new date, *District letter sent on*, is entered; then “Sent to the district”. A send date before the draft is refused.
- **Appeal:** a letter is never dated before the order it appeals. With demo tools on it is dated on the latest date it quotes; with them off, an order dated in the future is refused. An order dated before the complaint is refused. The appeal shows its filing deadline (45 days from the order, Sch. I 28(j)) and, once the new *Appeal filed on* date is entered, its decision deadline (30 days from filing, 28(k)).
- **“Plough”:** Hindi “हल” (which also means plough) is now “समाधान” wherever it meant a complaint's resolution (timeline, letters, spoken lines), and Kannada “ಪರಿಹಾರ” (also used for compensation) is now “ಇತ್ಯರ್ಥ”. The timeline labels are marked so that the browser's page translation leaves them alone.
- **Registration number:** the office gives it when the complaint is filed (Grievance Rules r. 4(4)). Until the union enters it, letters print a labelled blank. Once entered, the district, appeal and Ombudsperson letters already drafted are drafted again with it.

### The call recording now has the agent's voice in it

- **Why it was missing.** The web call recorded the microphone alone. Sarvam's voice played from an audio element outside the recording, and the microphone's echo cancellation removes the loudspeaker's sound on purpose.
- **Now**, with Sarvam's voice, the page mixes the microphone and each of the agent's lines into the recording and still plays them on the loudspeaker. Checked in Chrome by playing back the saved file: every agent line spoken before the receipt is in it (a test tone standing in for Sarvam's voice), and so is the microphone; in the previous build's recording there is none of the agent.
- **The browser's own voice can't be recorded** by any web page (it is the voice with no Sarvam key, or for a line Sarvam was too slow for). Those parts hold the worker's side only, as before, and the receipt now says so under each part. The agent's words are saved as text with the call either way.
- **Phone calls** were already recorded with both sides by Twilio (the caller, and the agent's `<Say>`/`<Play>`); the app now asks for both tracks by name.

### API

- `PUT /api/requests/{id}/case`: new `escalation_sent_on` and `appeal_filed_on`. `409` while a receipt is in the tamper demo (also for check-in calls, adding a card and drafting letters).
- `POST /api/requests/{id}/audio`: optional form field `agent_voice` (`recorded`, `partly`, `not_recorded`). A receipt lists one per part as `audio_agent` (phone recordings: `recorded`), and now also shows `due_date_sealed`, `created_at_sealed` and `demo_tampered`.

### Configuration

Nothing new in 1.7.0. From `main` and now also in the README table: `PHONE_TRIAL_KEY_SHA256` (a Twilio trial console that sends no signature), and Groq through `LLM_PROVIDER=openai` with `LLM_BASE_URL=https://api.groq.com/openai/v1`.

### Upgrading from 1.6.1 or `main`

Unzip `kaam-ki-rasid-final-v7.zip` into a new folder (keep the old ones), copy your `.env` into it, run `docker compose up -d --build --force-recreate`, then press Ctrl+Shift+R once in Chrome. Saved receipts keep working; a receipt left in the tamper demo needs *Undo the change* before it can be edited.

### Not tested

A live Twilio call; live Sarvam and Groq (stand-ins only); the recording on a real laptop's microphone and speakers (checked with Chrome's test microphone and a test tone); the new Odia, Telugu and Kannada lines with a native speaker ([docs/native-review-te-kn.md](docs/native-review-te-kn.md), section 0).

## Version 1.6.1 (9 Dec 2026): a letter to the Ombudsperson never says "no work by" a date still to come

Built on 1.6.0, which it includes. One fix found in the worker-scenario walkthrough the same evening, and two found while fixing it. 553 tests pass (541 in 1.6.0) on Python 3.12 and 3.13.

- **The bug.** The letter to the district Ombudsperson can be drafted as soon as the panchayat refuses an application. In 1.6.0 it always said “we got no work by <the due date>” and asked for the allowance, so for a refusal on 10 December with work due by 25 December the letter, dated 10 December, said “25 दिसंबर तक हमें काम नहीं मिला”. The stage beat “the panchayat refused it” (at the *5 days before* call) followed by the Ombudsperson button showed exactly this.
- **Now.** Before the due date the letter is a complaint about the refusal only: “the panchayat did not take the application or give a dated receipt”, asking for the application to be registered with a dated receipt and work within 15 days of it, and for action under Sec. 27. It cites Sch. II 2(1) and 2(3), Sec. 11(1), Sch. I 28(e) and 29, and Grievance Rules 4(4)-(5), with no allowance and no due-date row. Once the due date has passed (or on the due date, after a “no work” answer on that day's call) it is the complaint about late work and the allowance, as before. In all four languages. Before the due date a complaint alone, with no refusal, gets no letter to the Ombudsperson (the dashboard says why), nor does a receipt where work was given.
- **Letters after a demo call.** A check-in call that jumps ahead to its deadline (the *demo* buttons) saves its facts as of that day. A letter drafted afterwards from the dashboard was dated today, so it could quote a refusal or complaint dated after the letter itself. It is now dated as of that call's day and carries the usual demo line. Without demo calls nothing changes.
- **Two-line labels in the PDFs.** A table label that wraps onto a second line (some Telugu, Kannada and Odia labels, such as “the panchayat didn't take the application”) ran into the next row. Rows now grow to fit. Every PDF keeps its page count.

### Upgrading from 1.6.0

Unzip `kaam-ki-rasid-final-v6.1.zip` into a new folder (keep the old ones), copy your `.env` into it, run `docker compose up -d --build --force-recreate`, then press Ctrl+Shift+R once in Chrome. Nothing else changes.

### Not tested

The new Odia, Telugu and Kannada letter lines with a native speaker ([docs/native-review-te-kn.md](docs/native-review-te-kn.md), section 0).

## Version 1.6.0 (9 Dec 2026): ignored, refused, stamped or the card kept back: a next step for each

Built on 1.5.0, which it includes. The four remaining items of the 9 Dec audit, plus one fix from the worker-scenario walkthrough. 541 tests pass (445 in 1.5.0) on Python 3.12 and 3.13, and the browser suites pass in headless Chrome.

### The panchayat ignored it or refused it

- **The allowance in rupees.** After “नहीं” on the due-date call the agent now says what the law gives, worked out in code: “If you get no work for the 14 days you asked for, by law it comes to at least 1050 rupees.” Sec. 11(2): at least a quarter of the wage rate for the first 30 days, at least half after; the rate is the state's notified rate in Settings. The allowance application prints the same working (days × rate × fraction).
- **The complaint in two sentences before the yes.** “If you say yes, the complaint will say that you asked for work on 13 December and got none by 28 December, and it will ask the block office for work and the allowance.” Only then: “Shall we prepare …?”
- **“पंचायत ने आवेदन नहीं लिया”.** A refusal at a check-in is understood in Hindi, Hinglish, Odia, Telugu and Kannada (“मुखिया ने मना कर दिया”, “పావతి ఇవ్వలేదు”, “ರಸೀದಿ ಕೊಡಲಿಲ್ಲ”, “ଆବେଦନ ନେଲେ ନାହିଁ”). The agent says: “The panchayat must accept every application and give a dated receipt. Refusing is against the law. You can also apply directly to the block Programme Officer.” On a yes, and only then, it drafts the same application addressed to the block Programme Officer (Sch. II para 2(3)) and a refusal complaint (Sch. II 2(1), Sch. I 28(e), Sec. 27, Grievance Rules 4(3) to 4(5)). “काम देने से मना कर दिया” is still a no-work answer, not a refusal of the application.
- **A letter to the district Ombudsperson** (Sch. I para 29), from the dashboard, for any receipt that is late, refused or already complained of.
- **The grievance rules in the complaint letters.** Rule 4(3): a paper complaint goes on the portal the same or the next working day. 4(4): the acknowledgment carries a registration number, the date and the receiving officer's designation. 4(5): no refusal for language, manner or a procedural defect.
- **Settings › Printed papers and grievance day.** When the helper's name and pickup place are filled in, the call ends with “You can collect the printed application from Sunita: the school, 10 to 1.” When the weekly grievance day (Sch. I 28(a)) is set, a complaint call adds “There is a grievance day every Monday. You can also raise your complaint in person that day.” Left empty, nothing is said.

### Stamped, refused or neither

- Each receipt on the dashboard has an **Application at the panchayat** form: the date on the office's dated receipt, or the date it was refused. Each change is a sealed line in the record book; the receipt itself never changes, so its check page stays green.
- **The 15 days run from the stamp date** once it is entered (Sec. 11(1): from receipt of the application), and so do the allowance, complaint and later clocks. Until then the due date counted from the call is shown as provisional. A refusal shows as a late step in the timeline, with buttons for the block-office application, the refusal complaint and the Ombudsperson letter.

### A caller who already has a receipt

- On the phone line, a caller whose number has a receipt hears “Namaste, I am Kaam Ki Rasid. Am I speaking with Ramesh?” first. Only after a yes do they hear the status, and only the status (“On your receipt KKR-0001, a complaint was filed on 28 December.”): no job card, village or family names. Then “Do you want to ask for work again? If you say yes, this call will also be recorded as proof.” That yes is the consent. A “no” to the name means someone else is on the phone: they hear nothing about the receipt and get the usual consent question.
- **Settings › Call › greet returning callers by name:** phone line only (the default), the call screen too (for a demo), or off. On the phone a returning caller's call takes one more step.

### The job card is with the mukhiya

- “कार्ड मुखिया जी के पास है”, “mukhiya ne rakh liya”, “कार्ड पंचायत में जमा है”, “मुखिया ने कार्ड नहीं दिया”, “కార్డు సర్పంచ్ దగ్గర ఉంది”, “ಕಾರ್ಡ್ ಪಂಚಾಯಿತಿಯಲ್ಲಿ ಇದೆ”, “କାର୍ଡ ସରପଞ୍ଚଙ୍କ ପାଖରେ ଅଛି” are understood at the card question or in the first answer, along with who holds it (the head of the panchayat, the panchayat, its staff, or a mate or contractor). “कार्ड मुखिया के पास नहीं है” is not.
- **The call carries on**: “That's all right. Your request is recorded with today's date even without the card; the card number can be added later.” The read-back says “Job card: with the panchayat, number to be added later.” The worker leaves with a dated receipt and an application that says who holds the card. Before, this answer failed twice and the call ended with an incomplete receipt holding only the name.
- **The due date waits for the number.** The call ends with “Once the card number is added, the date for work will be fixed, counted from today. A union volunteer can write to the block office to get the card back.” On the dashboard the helper types the number in **Job card with the panchayat**; it goes in as a sealed line of its own, the due date is counted from the day the worker asked, and the check-in calls open.
- **Letter: return the job card.** To the block Programme Officer: return the card within 15 days or issue a duplicate; don't hold up the demand for want of the card; act under Sec. 27; acknowledge with a date and number. It cites Sch. II para 1(4) (card within 15 days of registration), 2(1) and Sec. 27, in all four languages. The Act has no clause on who keeps the card; the letter says the card is issued to the household and asks for it back.

### From the worker-scenario walkthrough

- **A date kept inside a farm pause.** A worker who said “no” to the pause offer twice, or gave another date inside the pause, never got a receipt. Now the second time the date they asked for is recorded (“All right, I am recording the date you gave. Work does not open during the pause, so the date for work counts from when the pause ends.”), and the due date counts from the day after the pause. That last part is the app's reading of Sec. 6 (no work starts or runs during the pause); the Act doesn't say how the pause affects the 15 days.
- **The pause dates are samples.** The playbook now says so on stage: Bihar's 2026 pause (22 Oct to 10 Dec) was lifted by an order of 21 Oct.

### Upgrading from 1.5.0

1. Unzip `kaam-ki-rasid-final-v6.zip` into a new folder (keep the 1.5.0 folder) and copy your `.env` into it.
2. `docker compose up -d --build --force-recreate`, then press Ctrl+Shift+R once in Chrome.
3. Optional, in Settings: the helper's name, pickup place and hours, the weekly grievance day, and whether to greet returning callers on the call screen too.

### Not tested

A live Twilio call (the returning-caller greeting is tested with simulated, signed webhooks), the real process at a panchayat or block office, and the new Odia, Telugu and Kannada lines with a native speaker ([docs/native-review-te-kn.md](docs/native-review-te-kn.md) lists them, section 0 first).

## Version 1.5.0 (9 Dec 2026): a confused caller is never a “no”, nothing hangs, and nothing is promised that the app can't do

Built on 1.4.1, which it includes. A full audit of 1.4.1 ran every weak spot again; this build closes the top three groups it found. 445 tests pass (318 in 1.4.1) on Python 3.12 and 3.13, and 156 browser checks pass in headless Chrome (135 in 1.4.1, plus 21 new ones for the Hold key, the locked page and a Sarvam that never answers).

### A confused caller is never a “no”

- **The bug.** The yes/no rules read the “नहीं” in “समझ नहीं आया” as a no. At consent that ended the call with nothing saved. At the due-date check-in it sealed “no work” and turned the receipt red. Telugu “అర్థం కాలేదు”, Kannada “ಅರ್ಥ ಆಗಲಿಲ್ಲ” and “ಗೊತ್ತಿಲ್ಲ”, and Odia “ବୁଝିପାରିଲି ନାହିଁ” did the same. Two requests to repeat at consent ended the call too, with a false “we're sending you an SMS”. At the name and village questions, “समझ नहीं आया” could be saved as the name or the village.
- **Now.** Confusion, in all four languages and in Hinglish, gets “Koi baat nahi, aasaan shabdon mein poochhte hain” and the question in simpler words (“Yeh call panchayat se kaam maangne ke liye hai, aur aapko iski rasid milegi … Haan ya na boliye”), or the same question again where there is no simpler one. “फिर से बोलिए” gets the question again. Neither is ever a no, a name or a village. Confused twice at consent: “Abhi kuch bhi save nahi hua”, with the union's number. Confused twice at a check-in: nothing on the receipt changes and the helper sees a callback request.
- **Work came, wages didn't.** “काम मिला पर पैसा नहीं मिला” at a check-in was “no work” in Hindi and Hinglish (a red receipt and the allowance offer), the days question in Telugu and Kannada, and “say yes or no” in Odia. Now it is a yes for the work in all four: the days are asked, the unpaid wages are noted on the receipt as a sealed line with a callback for the helper, and the agent says what the wage rules give. “पैसा नहीं मिला” alone gets one plain question first: “Kya aapko kaam mila?”
- **“बटा थर्टी वन”.** A job card whose last part was said in English number words lost its “/31”. It is kept now.

### Nothing hangs

- **Sarvam.** The server waited up to 25 seconds for Sarvam, and the browser used its own voice only after that, so one slow answer meant 25 seconds of silence on stage. Now Sarvam gets 6 seconds on the server (`SARVAM_TIMEOUT_SECONDS`), and the browser waits 2 seconds more for the network. Then the browser's own voice reads the line, and a recording Sarvam couldn't transcribe gets “Sorry, I didn't understand” and the question again at once (twice at most, then it counts as unclear). After two missed Sarvam voices in a row, the rest of the call uses the browser's voice. Checked in headless Chrome against a stand-in Sarvam that never answers, with the cap set to 1 second: the mic opened 1.2 seconds after Call, and the question came again 2.1 seconds after the answer.
- **The LLM.** It ran on every answer to the request and follow-up questions, up to 8 seconds each, even when the rules already had the field. Now it runs only when the rules miss, and its whole answer, retries included, is capped: 8 seconds on the web, 2 on the phone (`PHONE_LLM_TIMEOUT_SECONDS`).
- **A Hold key for the stage.** Press **H**, or the ⏸ chip on the call bar, before talking to the room: the call stops listening and time on hold never counts as silence. Before, two 8-second silences while the presenter talked ended the call. **H** again, or the mic, goes on. H typed in a text box is just a letter.

### The phone line on a Twilio trial

- **Twilio's 10-step limit.** Twilio's trial ends a call at its 10th step with its own message and a hang-up. A clean Hindi call takes 6 steps, but a correction and two re-asks could reach 10 and drop the caller mid-sentence with nothing saved. The app now counts the steps. At step 8 (`PHONE_MAX_STEPS`) the agent says the call has to end, saves what it has as an incomplete request with a callback for the helper (or keeps the receipt it already made), and reads the receipt number twice. Before consent nothing is saved. `PHONE_TRIAL=auto` asks Twilio's API at start-up whether the account is a trial; with no Account SID it assumes one. A paid account has no limit.
- **The receipt number, twice.** The phone line said “note this number down”, which a caller on a basic phone usually can't do. It now says the number, then “Ek baar phir:” and the number again.
- **Time per step.** Twilio waits 5 seconds for each step of a trial call. On the phone the LLM gets 2 seconds and Sarvam's voice 2.5 (`PHONE_SARVAM_TIMEOUT_SECONDS`; Odia speech-to-text twice that), then the rules and Twilio's own voice carry on.
- **No Odia on a trial.** Odia answers are recorded for Sarvam, and Twilio's trial blocks recording, so the language menu leaves Odia out on a trial.
- **`twilio_check.py --fix https://<tunnel>`** points the number's Voice URL (HTTP POST) and status callback at a new tunnel in one step. It shows what will change and asks for “yes” first. `--lang hi` (the default) adds `?lang=hi`, so callers skip the language menu and the call saves a step; `--lang menu` keeps the menu. It needs the Account SID (`--sid`, or typed when asked) and changes nothing else.

### Nothing promised that the app can't do

- **No SMS promises.** The prototype sends no SMS: texts only go to the outbox on the dashboard. But after a silence or an unclear consent the agent said “we're sending you an SMS”. Those lines now ask the caller to call again. The screen now says “SMS noted in the outbox … (not sent: the prototype sends no SMS)” instead of “SMS sent”.
- **No “we will remind you”.** Nothing in the app calls a worker by itself, so the deadline line is now “28 December tak kaam milna chahiye. Na mile, to union ke saathi ko bataiye.” The dated lines (“we'll call again on 5 January”) stay, because the helper places those calls from the receipt's buttons.
- **A check-in that can't hear the worker** ends with “Union ka saathi aapko isi number par call karega”, and the receipt now shows the helper a callback request, so someone is actually asked to make that call.

### No PIN: locked to the internet

- **The gap.** With `HELPER_PIN` empty (the default), every API route answered anyone who could reach the app. Through the tunnel the phone line and QR scans need, anyone with the address could read names, phone numbers and recordings, start calls and spend the Sarvam key.
- **Now.** Without a PIN, the dashboard, call screen, files and settings answer only this computer and the local network. A request that came through a tunnel or proxy (it carries `X-Forwarded-For`, `Cf-Connecting-Ip` or the like) gets a locked page that says to set `HELPER_PIN`, and `403 helper_pin_needed` from the API. Receipt check pages and Twilio's signed webhooks work as before. With a PIN nothing changes. Start-up says which mode is on.

### Upgrading from 1.4.1

1. Unzip `kaam-ki-rasid-final-v5.zip` into a new folder (keep the 1.4.1 folder) and copy your `.env` into it.
2. `docker compose up -d --build --force-recreate`, then press Ctrl+Shift+R once in Chrome.
3. Opening it through a tunnel for anyone but Twilio? Set `HELPER_PIN`.
4. New settings, all optional: `SARVAM_TIMEOUT_SECONDS`, `PHONE_TRIAL`, `PHONE_MAX_STEPS`, `PHONE_LLM_TIMEOUT_SECONDS`, `PHONE_SARVAM_TIMEOUT_SECONDS`.

### Not tested

A live Twilio call (the step limit follows Twilio's trial documentation and is tested with simulated, signed webhooks), the caps against the real Sarvam API, the Hold key with a real microphone, and the new Telugu, Kannada and Odia lines with a native speaker ([docs/native-review-te-kn.md](docs/native-review-te-kn.md) lists them).

## Version 1.4.1 (8 Dec 2026): the phone line answers Twilio behind any tunnel, and says why when it can't

A real Twilio trial call reached `POST /phone/voice?lang=hi` through a Cloudflare tunnel and got `403 bad signature`, so the caller heard Twilio's error message. Signature checking stays on for every webhook. Only the phone line changed; the web app is the same as 1.4.0. 318 tests pass (303 in 1.4.0).

### Fixed

- **The URL Twilio signed is now found behind any tunnel or proxy.** Twilio signs the exact Voice URL saved for the number. 1.4.0 rebuilt it from one guess (the Host header with X-Forwarded-Proto) plus one public address, so it refused real calls when:
  - the public address in Settings was an older tunnel: Settings won over `PUBLIC_URL`, so a correct `PUBLIC_URL` in `.env` was never tried;
  - no X-Forwarded-Proto reached the app (inside Docker the app itself only sees `http`);
  - a proxy rewrote the Host header (cloudflared `--http-host-header`, nginx, Caddy, ngrok) and put the real host in X-Forwarded-Host;
  - the Voice URL was saved with `http://` but the request arrived over https.

  Now the app tries the Host and X-Forwarded-Host headers with both https and http, and the public address in Settings and in `PUBLIC_URL`, each with and without the default port, and accepts the one Twilio's signature matches. A request still needs Twilio's signature made with the auth token, so trying more addresses lets no one else in.
- **A Voice URL saved with a slash at the end** (`/phone/voice/`) got `405` from the web app's static files. `/phone/voice/` and `/phone/status/` now answer like `/phone/voice` and `/phone/status`.
- **Sarvam's voice on the phone came from a dead address.** With `PHONE_TTS=sarvam` (and for Odia), `<Play>` URLs were built from the public address in Settings, which can be an old tunnel Twilio can't reach. They now use the address Twilio's signature shows it called.
- **A signature header with non-ASCII characters** crashed the check (500). It is a 403 now.
- **A refused webhook now says why**, without secrets. One log line gives whether the signature header (and Twilio's shared-key header) came, every URL that was checked, and the form's field names. It never logs the token, phone numbers or any form value. If one of those URLs is the number's Voice URL, the token is the cause, and the next line says so. Detailed lines are capped at 30 an hour.
- **A wrong-looking token is flagged at start-up.** Twilio Auth Tokens are 32 characters of 0-9 and a-f. An API key secret or a test placeholder now gets a warning that says what is wrong with it, never the token itself.
- **A date-dependent test.** `test_an_odia_call_through_sarvam` failed from 8 to 29 December, because its start date fell in the sample Odisha pause. The test now picks a date outside it. The app was right.

### New: check the phone line without a call

`docker compose exec app python tools/twilio_check.py` checks what the app controls before you spend a trial call:

1. The token the app really has (`TWILIO_AUTH_TOKEN` in the container) is shaped like an Auth Token.
2. It is the same as the Auth Token in Twilio Console > Account Info. Twilio signs webhooks with the primary Auth Token only, so a secondary token, an API key secret, a token typed in the terminal (Compose uses it over `.env`) or a container started before `.env` changed all fail here.
3. It reads the number's Voice URL and method from Twilio. This is read-only, free, and needs the Account SID. It flags a missing Voice URL, `GET`, a wrong path, localhost, and a TwiML Bin or Studio Flow in the way.
4. It sends one request shaped like Twilio's: every field Twilio posts, signed with the Console's token over exactly that Voice URL, through the tunnel. It checks the TwiML that comes back (status, XML, the first line spoken, action and audio URLs), then closes the test call. No call is placed and nothing is saved.

It never prints the token and hides the middle of phone numbers. It uses only the Python standard library. `tools/phone_sim.py` no longer suggests setting `TWILIO_AUTH_TOKEN` in the terminal, and takes `--lang`.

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
