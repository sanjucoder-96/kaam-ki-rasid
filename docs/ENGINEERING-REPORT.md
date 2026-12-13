# Engineering report: production-grade upgrade (v1.8.0 to v1.15.0)

Written 13 Dec 2026 for code auditors. Every number below was measured on the code in this repository, with the
command that produced it; anything not measured is listed as pending, never estimated. Start with the
[bottom line](#bottom-line), then the [score](#evidence-based-score).

## Bottom line

* **Started from** GitHub `main` (`f6db9da`, version 1.7.0 plus the team's 12 Dec phrase commit and UI refresh): one
  process, SQLite, live calls in a 200-entry in-memory LRU, 607 tests (4 failing on dates between 13 Dec and 3 Jan
  because a test's start date fell in a sample pause).
* **Now** a modular monolith that runs as many instances as needed around shared PostgreSQL and Redis, each new
  backend optional and switched on by one setting with a fallback: PostgreSQL record book with an advisory-locked
  hash chain; live calls in Redis (versioned, token-locked, recovered after restarts, never silently evicted);
  idempotent turns, call starts, receipts and telephony webhooks; circuit breakers for Sarvam and the LLM; RQ
  background jobs; Prometheus metrics, a Grafana dashboard and alert rules; backup, restore and verify tooling;
  Twilio plus an Exotel seam.
* **Verified**: 1,079 automated tests: 1,078 pass on SQLite and 1,078 on PostgreSQL 16.2 (one database-specific test skips in each run), 1,077 with every live call in Redis 7 (two skip); a plain `pytest -q` on a fresh unzip of the zip gives 1,077 passed and 2 skipped (both need PostgreSQL); browser end-to-end 69 of 69 and 21 of 21. 1,000 simulated sessions for 10 minutes on PostgreSQL + Redis + 3 workers:
  21,230 of 21,230 calls completed, every receipt present once and exact, the record book verifying over 21,665 lines; callers saw p95 4.9 s on one shared 4-core machine, so the 1 s target was **not met** there (a quiet probe caller saw p95 0.6 s). Failure injection, full pass on 1.15.0: 54 of 54 assertions passed across 11 scenarios; in every scenario every completed call's receipt was present once and exact and the record book verified. Its findings along the way were fixed and re-run: calls sent to "call back" by a database outage 45 to 0 (1.13.0), failed calls with three instances and Redis away 16 to 2 (1.14.0) to 0 (1.15.0), slow turns while the LLM hung 29 to 6 (1.14.0).
* **Pending (needs credentials or hardware we do not have here)**: a live Twilio call end to end, a live Exotel call,
  live Sarvam speech and a live LLM under load, and a load test from a separate machine. Telephony is not claimed
  production-ready.

## What a "session" is (and is not)

| Term | Meaning here | Measured? |
|---|---|---|
| Simulated session | One simulated caller over HTTP running complete web conversations back to back (start, consent, details, village, read-back "yes" that seals the receipt, "no" to sharing), 2 to 6 s of think time per turn | Yes: `backend/tools/soak_test.py` |
| Active conversation | A call in progress held in live call state (`kkr_live_calls`) | Yes: gauge, and Redis key counts during runs |
| Real PSTN call | A phone call through Twilio or Exotel | No: needs a paid number and real phones (pending) |
| AI-provider session | A request to Sarvam (speech) or an LLM | No live provider under load; outages simulated with a fake provider (`chaos_test.py`) |

## Architecture before and after

Before (`main`, `f6db9da`):

```mermaid
flowchart LR
  B[Browser call screen] -->|HTTP| A[FastAPI: one process]
  T[Twilio] -->|webhooks| A
  A --> M[(Live calls in process memory: 200-call LRU)]
  A --> S[(SQLite file: receipts, record book, SMS log)]
  A --> F[(Files: application PDFs, audio)]
  A -. optional .-> SV[Sarvam STT/TTS]
  A -. optional .-> L[LLM]
  A --> TH[Threads: Twilio recording jobs]
```

After (v1.15.0, every box beyond the app optional):

```mermaid
flowchart LR
  B[Browser] --> LB[TLS proxy / load balancer]
  T[Twilio webhooks, signed] --> LB
  E[Exotel outbound connect] -.-> X[Exotel API]
  LB --> A1[App instance 1]
  LB --> A2[App instance 2]
  LB --> A3[App instance N]
  A1 & A2 & A3 --> R[(Redis: live calls + per-call locks, sign-in lockout, session revocation, spoken lines, RQ queue)]
  A1 & A2 & A3 --> P[(PostgreSQL: receipts, hash-chained record book, receipt_calls, SMS log)]
  A1 & A2 & A3 --> V[(Shared volume: PDFs, audio)]
  R --> W[RQ worker: recording jobs, background PDFs]
  W --> P
  W --> V
  A1 & A2 & A3 -. circuit breaker .-> SV[Sarvam STT/TTS]
  A1 & A2 & A3 -. circuit breaker .-> L[LLM]
  PR[Prometheus + alert rules] -->|/metrics| A1 & A2 & A3
  G[Grafana dashboard] --> PR
```

What stayed the same on purpose: one deployable (no microservices), the deterministic dialogue state machine, the
rules-only extractor that works with no key, every legal date computed in `rules.py`, and the SHA-256 record book
with QR verification. With no settings at all the app still runs exactly as before: one process, SQLite, memory.

## What changed, release by release

| Release | Main changes | Key files |
|---|---|---|
| 1.8.0 | Audit docs; 179 more whole-reply phrases (yes, "who are you?", "I need work") each tested both ways; date-independent tests | `nlu/lexicon.py`, `docs/*`, `tests/test_phrases_v180.py` |
| 1.8.1 | Mid-call "who are you?" and "hello, can you hear me?" handled at every question | `dialogue.py`, `nlu/lexicon.py` |
| 1.9.0 | Production-readiness and scenario docs; first virtual load test with database audit | `tools/load_test.py`, `docs/PRODUCTION-READINESS.md`, `docs/SCENARIOS.md` |
| 1.10.0 | PostgreSQL adapter (schema per data dir, advisory-locked chain append); Redis sign-in lockout and session revocation; RQ jobs; Prometheus `/metrics`; Grafana; Exotel seam | `db.py`, `authstate.py`, `tasks.py`, `metrics.py`, `telephony.py`, `deploy/*` |
| 1.11.0 | Live calls in Redis (versioned JSON, token lock, restart recovery, no 200 LRU); Idempotency-Key on turns and starts; one receipt per call by primary key | `callstate.py`, `store.py`, `main.py`, `frontend/js/api.js` |
| 1.12.0 | Sustained-load fix (finished calls make room); PDFs off the receipt path; circuit breakers; PostgreSQL reconnect; outages answer 503; duplicate telephony webhooks; backup/restore/verify; soak and chaos tools | `callstate.py`, `resilience.py`, `db.py`, `main.py`, `tools/soak_test.py`, `tools/chaos_test.py`, `tools/backup.py` |
| 1.15.0 | Just after Redis returns, an older copy loaded from Redis says "try again" while the newest is written back (`STALE_COPY_WAIT_SECONDS`); a new call is stored with the `seq` its screen got; full failure pass | `main.py`, `callstate.py`, `config.py` |
| 1.14.0 | Change counter (`seq`) so an older copy of a call never answers while Redis is away; LLM bulkhead (`LLM_MAX_INFLIGHT`); both failure scenarios re-run | `dialogue.py`, `callstate.py`, `main.py`, `llm.py`, `frontend/js/app.js` |
| 1.13.0 | Failure-injection results; database-connection-exhaustion scenario; alert rules checked by promtool; dependency and static security scans; this report | `tools/chaos_test.py`, `deploy/prometheus/alerts.yml`, `docs/ENGINEERING-REPORT.md` |

The full per-file list with reasons is in each release's `CHANGED-FILES.md` (handed over with the patches) and in
[CHANGES.md](../CHANGES.md).

## Bugs found and fixed

| Bug | How found | Fix | Regression test |
|---|---|---|---|
| 4 tests failed 13 Dec to 3 Jan: the test's start date fell inside a sample pause | Running the suite on 13 Dec | Tests pick a date outside any pause | `test_phone.py` |
| Consent "sure", "go ahead", "of course" not taken as yes; 2 misses ended the call | Off-script check, 12 Dec | Whole-reply affirmations | `test_phrases_v180.py` |
| 200-call LRU silently dropped live calls under load | Code audit | Calls in Redis; a full table answers 503 "busy" instead | `test_callstate_v1110.py` |
| A retried turn or replayed request could add a second receipt | Code audit | Idempotency-Key; `receipt_calls` primary key | `test_idempotency_v1110.py` |
| Under sustained load the live table filled with finished calls and refused new ones (1,000-session run completed 15%) | 1,000-session soak | Finished calls make room; with Redis the local table is a cache | 4 tests in `test_callstate_v1110.py` |
| Several workers starting together raced on `CREATE SCHEMA` | Multi-worker start | Schema creation under an advisory lock | `test_resilience_v1120.py` |
| A webhook Twilio sent twice could advance a call twice | Code audit for the brief | Step tag in every `<Gather>` URL (signed); repeats get the first TwiML | `test_phone_dedupe_v1120.py` (10) |
| A call on another instance answered 404 while Redis was away | Outage review | 503 with Retry-After; dirty calls flushed back when Redis returns | `test_callstate_v1110.py` |
| Trial-console tickets and the TTS allowlist were per process, so a second instance refused them | Multi-instance review | Ticket key from `session.key`; spoken lines in Redis | `test_callstate_v1110.py` |
| PostgreSQL restart left the instance with a dead connection (500 until restart) | Outage review | Reconnect outside transactions; 503 inside | `test_resilience_v1120.py` |
| `kkr_live_calls` counted finished calls | Metrics review | Counts unfinished calls only | `test_callstate_v1110.py` |
| During a 10 s PostgreSQL outage a turn moved the call on and then failed; the repeat answered the next question and 45 of 726 calls ended in a call-back | Failure injection (`postgres_outage`, first pass) | A turn an outage stops is undone field by field and answered 503 "try again"; the retry with the same Idempotency-Key runs on the same question | `test_outage_turn_v1130.py` (3; two fail on 1.12.0) and the second pass |
| With Redis away and a call's turns spread over three instances, an instance holding an older copy of the call answered from it; 16 of 718 calls failed | Failure injection (`redis_outage_3`) | Every answer carries `seq`; an instance serving its own older copy answers 503 "try again"; phone webhooks a step ahead are held (re-run: 2 of 711 failed) | `test_stale_copy_v1140.py` (5) |
| Just after Redis came back, an instance loaded the copy in Redis while the newest copy was still waiting to be written back by the instance that served the call during the outage, and answered from the older one (2 of 716 calls on 1.14.0) | Failure injection (`redis_outage_3`), then reading `callstate.py` | Such a copy says "try again" for up to `STALE_COPY_WAIT_SECONDS`, then answers anyway (0 of 712 failed on 1.15.0) | 2 tests in `test_stale_copy_v1140.py`, failing on 1.14.0 |
| A new call was stored in Redis one change (`seq`) behind its screen, so the first build of the fix above said "try again" to first turns on another instance (14 calls failed in its re-run; never shipped) | Failure injection (`redis_outage_3` re-run of that build) | The call is stored after its `seq` is counted | `test_stale_copy_v1140.py` (fails without it) |
| While the LLM hung, turns queued behind the hanging requests and waited out the 8 s limit (29 of 217 details turns over 4 s) | Failure injection (`llm_outage`) | At most `LLM_MAX_INFLIGHT` LLM requests at once; a turn that finds them busy goes to the rules at once (re-run: 6 of 233) | `test_bulkhead_v1140.py` (2) |
| The worker-kill scenario counted multiprocessing's resource tracker as a fourth worker and failed its own check | Failure injection (`worker_kill`, first pass) | The tool counts uvicorn workers only | Second pass |
| The load tool named temporary files with `tempfile.mktemp` (a name race) | bandit | `mkstemp` | bandit clean on it |

## Security

| Control | Where | Evidence |
|---|---|---|
| Helper sign-in: constant-time PIN check, 5 wrong PINs lock for 5 minutes, shared by all instances (Redis) | `main.py`, `authstate.py` | `test_auth.py`, `test_scale_v1100.py` |
| Sessions: HMAC-signed, expiring, HttpOnly, SameSite=Strict cookie; sign-out revokes it on every instance | `main.py`, `authstate.py` | `test_auth.py`, `test_scale_v1100.py` |
| Twilio webhooks: signature checked over the full URL (step tag included); trial console needs a per-call ticket | `phone.py`, `main.py` | `test_phone.py`, `test_phone_dedupe_v1120.py` |
| Rate limits: wrong PINs, receipt-verify page, outbound calls per hour and per number; upload size limit (413) | `main.py` | `test_auth.py`, `test_phone.py` |
| Security headers: `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, CSP on served documents | `main.py` | `test_api.py` |
| SQL: parameters everywhere; the only formatted identifiers are the schema name derived from a hash | `store.py`, `db.py` | bandit (below) |
| Metrics: local network or a bearer token; labels hold route templates, dependency names, channels and languages, never a phone, name, job card or call id | `metrics.py` | `test_metrics.py` |
| Records: SHA-256 hash chain; any changed field or file is detected; backups verified before and after restore | `seal.py`, `tools/backup.py` | `test_seal.py`, `test_backup_v1120.py` |

Scans run 13 Dec 2026: `pip-audit` (PyPI advisory data) on every pinned dependency in `constraints.txt` and
`requirements-scale.txt`: **no known vulnerabilities**. Across the whole test virtualenv the only findings were in
`pip` 24.0 itself (a build tool, not an app dependency; upgrade it in images you build). `bandit` on `backend/app`
(10,689 lines): **0 high**, 1 medium, 8 low. The medium is `db.translate` building an `INSERT ... ON CONFLICT` from
the app's own SQL text (table and column names are constants in `store.py`, never user input); the lows are six
`try/except/pass` around best-effort cleanup, an `xml.sax.saxutils.escape` import used to escape TwiML output (no XML
is parsed), and an empty default argument bandit reads as a password. In `backend/tools` it flagged `tempfile.mktemp`
in the load tool, now `mkstemp`. Lint gate (`ruff --select E9,F63,F7,F82`: syntax errors, undefined names): clean;
`node --check` on every frontend script: clean.

Not done (see limitations): roles beyond one helper role, CSRF tokens (SameSite=Strict cookies and JSON bodies are
the current defence), automatic data-retention deletion, HSTS (set it at the TLS proxy).

## Database and Redis verification

* The whole suite runs three ways, all green on 13 Dec 2026: SQLite (1,068 passed), PostgreSQL 16.2 (1,068) and every
  live call in Redis 7 (1,067); the skips are tests that need the other database.
* Hash chain under concurrency: three workers appended 21,665 receipts to one PostgreSQL record book during
  the 10-minute run; it verifies from line 1 and every receipt matches its line (audit in the JSON report).
* Idempotency: retried and replayed turns never add a receipt (`receipt_calls` primary key); the lost-responses
  chaos scenario resends 20% of requests and checks the resent answer is word for word the first.
* Backup, restore, verify: round trip, refusal of a changed archive, refusal to overwrite, detection of a changed
  receipt, and SQLite to PostgreSQL migration (`test_backup_v1120.py`).
* Redis: calls survive an app restart; a Redis outage keeps calls going from each instance's copy and writes them
  back when it returns (chaos results below).

## Load test (1,000 sessions, 10 minutes)

Tool: `backend/tools/soak_test.py` (real server, real PostgreSQL and Redis, complete web conversations, a database
audit afterwards, JSON report, non-zero exit on a failed assertion). Machine: one 4-core x86-64 container, Python 3.12,
the load generator on the same cores. Server: three uvicorn workers, `CALL_STATE=redis`, PostgreSQL 16.2,
`PDF_MODE=lazy`, rules-only extraction.

Ladder (each stage ramped over 60 s and held 60 s): 10, 50, 100, 250 and 500 sessions all completed every call
(50, 237, 472, 1,185 and 2,368 calls), p95 of all requests between 15.5 and 22.2 ms, every downloaded PDF valid,
audit clean.

1,000 sessions for 10 minutes, three runs, all kept:

| Run | What changed | Calls completed / started | p50 / p95 / p99 for the callers | Audit |
|---|---|---|---|---|
| 1 (1.11.0 table policy) | | 3,407 / 22,756: **failed**, new calls refused (table full of finished calls) | p95 14.6 s | clean: 7,719 receipts, none missing or doubled |
| 2 (fix in) | one load-generator process | 13,635 / 13,635 | 2.4 s / 14.6 s / 22.9 s (generator at 87% of its core) | clean: 13,635 |
| 3 | 3 load-generator processes + quiet probe | **21,230 / 21,230**, 1,851 calls a minute, 185 requests a second | 0.9 s / 4.9 s / 6.7 s (probe: 17 ms / 0.6 s / 1.3 s) | clean: 21,665 (incl. 435 probe calls), record book verifies |

Run 3 resources: server CPU avg 156% of one core (max 261%), load generator avg 150%, plus PostgreSQL and Redis on the
same 4 cores; server memory max 1,447 MB over 5 processes. The tool's assertion "p95 of all requests at most 1,000
ms" failed and the run exited non-zero; every other assertion passed (completion, error rate, PDFs, audit). The
JSON reports are handed over with the release (`v12-patch/load-reports/`), and the method and full table are in
[PRODUCTION-READINESS.md](PRODUCTION-READINESS.md#sustained-load-v1120).

## Failure injection

`backend/tools/chaos_test.py` runs real load (100 simulated sessions by default) and injects one failure per
scenario, then audits the database. A call counts as completed only if every step answered as expected and its
receipt holds what the caller said: a call that ended on a fallback error is a failed call.

| Scenario | Failure injected | Calls completed / started | Errors seen by callers | Receipts audit | Assertions | What happened |
|---|---|---|---|---|---|---|
| `lost_responses` | 20% of answers lost on the way back; the client resends the same request | 806 / 806 |  | 806 lines verify; 0 missing, 0 doubled, 0 changed | 6 / 6 | 965 answers lost and resent; 0 resent answers differed from the first |
| `worker_kill` | kill -9 one of three workers, twice, mid-load (calls in Redis) | 799 / 799 | ReadError x1 | 799 lines verify; 0 missing, 0 doubled, 0 changed | 6 / 6 | 2 workers killed at 25.0 s, 45.0 s; 3 workers alive 5 s after the last kill |
| `restart_memory` | whole app restarted mid-load, live calls in process memory (the default) | 716 / 814 (98 failed) | 305 during; last 2.6 s after healing; 404 x98, ConnectError x249 | 734 lines verify; 0 missing, 0 doubled, 0 changed | 4 / 4 | app down 2.9 s; 98 calls in progress were lost with the process (404) |
| `restart_redis` | the same restart with `CALL_STATE=redis` | 768 / 768 | 266 during; last 0.0 s after healing; ConnectError x266 | 768 lines verify; 0 missing, 0 doubled, 0 changed | 5 / 5 | app down 2.9 s; every call in progress carried on |
| `redis_outage_1` | Redis paused 10 s mid-load, one app process | 715 / 715 | 0 during; last 0.0 s after healing | 715 lines verify; 0 missing, 0 doubled, 0 changed | 5 / 5 | Redis away 10 s; 137 turns served from the instance's own copy |
| `redis_outage_3` | Redis paused 10 s mid-load, three app processes | 702 / 718 (16 failed); 1 re-asked then completed | 103 during; last 0.0 s after healing; 503 x103 | 705 lines verify; 0 missing, 0 doubled, 0 changed | 4 / 4 | Redis away 10 s; 15 calls got an answer from an instance holding an older copy of the call |
| `postgres_outage` | PostgreSQL stopped 10 s mid-load, then started | 690 / 702 (12 failed) | 502 during; last 0.0 s after healing; 503 x502 | 691 lines verify; 0 missing, 0 doubled, 0 changed | 4 / 4 | PostgreSQL down 10 s; 12 calls ran out of the simulated caller's retries |
| `db_connections_exhausted` | every PostgreSQL connection slot taken for 10 s and the app's connections cut | 689 / 699 (10 failed) | 500 during; last 0.0 s after healing; 503 x500 | 690 lines verify; 0 missing, 0 doubled, 0 changed | 6 / 6 | 100 connection slots held by the test; the app's connections cut 3 times |
| `duplicate_webhooks` | every Twilio webhook of 40 phone calls sent twice at the same moment | phone_calls: 40, completed: 40, receipts: 40 |  |  | 5 / 5 | 240 webhooks sent twice; 0 pairs answered differently; 0 receipts with an answer taken twice |
| `llm_outage` | the LLM hangs, then answers 429, then recovers | 217 / 217 |  | 217 lines verify; 0 missing, 0 doubled, 0 changed | 6 / 6 | 29 of 217 details turns took over 4 s: while it hung, turns that asked before the breaker had counted 3 failures waited out the 8 s timeout (hang phase p50 8,007 ms over 56 turns); during the 429s p50 8.0 ms on the rules |
| `sarvam_outage` | Sarvam text-to-speech hangs, then recovers |  |  |  | 3 / 3 | 3 requests waited the 3 s timeout, then 5 answered 502 in 2.8 ms or less (breaker open); speech back after the cool-down (46.2 ms) |

Assertions: 54 of 54 passed.

Reading it: with the 1.13.0 fix, the PostgreSQL outage no longer moves any call on: the 12 calls that failed
there ran out of the simulated caller's five retries while the database was down (502 answers of 503 "try again"
during the outage, none after it came back), and the record book stayed exact. The one weakness left is
`redis_outage_3`: 16 of 718 calls failed because an instance answered a turn from an older copy of the call while
Redis was away. Receipts stayed exact there too. Both findings were fixed in 1.14.0 and re-run (below). First-pass findings and how to run around both behaviours:
[PRODUCTION-READINESS.md](PRODUCTION-READINESS.md#failure-injection-v1130).

### Re-run on 1.14.0 (the two scenarios with findings)

Same tool and settings (13 Dec 2026, JSON report `chaos-v1140-rerun.json` handed over with the 1.14.0 patches):

| Scenario | Failure injected | Calls completed / started | Errors seen by callers | Receipts audit | Assertions | What happened |
|---|---|---|---|---|---|---|
| `redis_outage_3` | Redis paused 10 s mid-load, three app processes | 709 / 711 (2 failed) | 88 during; last 0.0 s after healing; 503 x88 | 709 lines verify; 0 missing, 0 doubled, 0 changed | 4 / 4 | was 16 of 718 failed; 2 calls still got an answer from an older state (the consent question again after their details); cause not yet pinned down |
| `llm_outage` | the LLM hangs, then answers 429, then recovers | 233 / 233 |  | 233 lines verify; 0 missing, 0 doubled, 0 changed | 6 / 6 | was 29 of 217 details turns over 4 s, now 6 of 233 (the requests in flight when it hung); 20 turns found every LLM slot busy and went to the rules at once; hang phase p50 6.6 ms over 71 turns (was 8,007 ms) |

Assertions: 10 of 10 passed.

### Full pass on 1.15.0

| Scenario | Failure injected | Calls completed / started | Errors seen by callers | Receipts audit | Assertions | What happened |
|---|---|---|---|---|---|---|
| `lost_responses` | 20% of answers lost on the way back; the client resends the same request | 800 / 800 |  | 800 lines verify; 0 missing, 0 doubled, 0 changed | 6 / 6 | 958 answers lost and resent; 0 resent answers differed from the first |
| `worker_kill` | kill -9 one of three workers, twice, mid-load (calls in Redis) | 799 / 799 | ReadError x1 | 799 lines verify; 0 missing, 0 doubled, 0 changed | 6 / 6 | 2 workers killed at 25.0 s, 45.0 s; 3 workers alive 5 s after the last kill |
| `restart_memory` | whole app restarted mid-load, live calls in process memory (the default) | 726 / 820 (94 failed) | 310 during; last 3.8 s after healing; 404 x94, ConnectError x259 | 752 lines verify; 0 missing, 0 doubled, 0 changed | 4 / 4 | app down 2.9 s; 94 calls in progress were lost with the process (404) |
| `restart_redis` | the same restart with `CALL_STATE=redis` | 774 / 774 | 272 during; last 0.0 s after healing; ConnectError x272 | 774 lines verify; 0 missing, 0 doubled, 0 changed | 5 / 5 | app down 2.9 s; every call in progress carried on |
| `redis_outage_1` | Redis paused 10 s mid-load, one app process | 711 / 711 | 0 during; last 0.0 s after healing | 711 lines verify; 0 missing, 0 doubled, 0 changed | 5 / 5 | Redis away 10 s; 112 turns served from the instance's own copy |
| `redis_outage_3` | Redis paused 10 s mid-load, three app processes | 712 / 712 | 98 during; last 0.0 s after healing; 503 x98 | 712 lines verify; 0 missing, 0 doubled, 0 changed | 4 / 4 | Redis away 10 s |
| `postgres_outage` | PostgreSQL stopped 10 s mid-load, then started | 691 / 703 (12 failed) | 503 during; last 0.0 s after healing; 503 x503 | 691 lines verify; 0 missing, 0 doubled, 0 changed | 4 / 4 | PostgreSQL down 10 s; 12 calls ran out of the simulated caller's retries |
| `db_connections_exhausted` | every PostgreSQL connection slot taken for 10 s and the app's connections cut | 699 / 704 (5 failed) | 484 during; last 0.0 s after healing; 503 x484 | 699 lines verify; 0 missing, 0 doubled, 0 changed | 6 / 6 | 100 connection slots held by the test; the app's connections cut 4 times |
| `duplicate_webhooks` | every Twilio webhook of 40 phone calls sent twice at the same moment | phone_calls: 40, completed: 40, receipts: 40 |  |  | 5 / 5 | 240 webhooks sent twice; 0 pairs answered differently; 0 receipts with an answer taken twice |
| `llm_outage` | the LLM hangs, then answers 429, then recovers | 237 / 237 |  | 237 lines verify; 0 missing, 0 doubled, 0 changed | 6 / 6 | 5 of 237 details turns took over 4 s: while it hung, turns that asked before the breaker had counted 3 failures waited out the 8 s timeout (hang phase p50 8 ms over 69 turns); during the 429s p50 7.8 ms on the rules |
| `sarvam_outage` | Sarvam text-to-speech hangs, then recovers |  |  |  | 3 / 3 | 3 requests waited the 3 s timeout, then 5 answered 502 in 2.7 ms or less (breaker open); speech back after the cool-down (50.8 ms) |

Assertions: 54 of 54 passed.

The same full pass on 1.14.0 (2026-12-13 10:55 UTC): 54 of 54 assertions, with 2 of 716 calls failed in `redis_outage_3` (the race fixed here); 1.15.0 fixes that race (see the bugs table).

## AI and voice failure handling

| Failure | What the caller gets | Evidence |
|---|---|---|
| LLM slow, down, rate-limited (429) | The rules extractor answers; after 3 failures the breaker skips the LLM for 30 s; at most `LLM_MAX_INFLIGHT` requests wait on it at once, the rest go to the rules at once (1.14.0) | `test_resilience_v1120.py`, chaos `llm_outage` |
| Sarvam STT down | The question is asked again quickly; the browser's own recogniser is the fallback on the web | `test_api.py`, chaos `sarvam_outage` |
| Sarvam TTS down | The browser voice speaks the line | chaos `sarvam_outage` |
| Any AI answer | Re-validated by code; the LLM never fills a job card, never decides eligibility, and no receipt is sealed without the caller's spoken yes to the read-back | `test_llm*.py`, `test_dialogue*.py` |

## Known limitations and production blockers

1. **Live telephony not verified end to end.** Twilio is implemented and contract-tested (signatures, duplicate
   webhooks, recording); a live call on a paid number is pending. Exotel only places an outbound call into an Exotel
   flow (the conversation itself runs on Twilio); not verified against a live Exotel account.
2. **Live AI providers not load-tested.** Sarvam and the LLM were exercised with a fake provider for outages; real
   latency, quotas and cost per call under load are pending.
3. **Load generator on the same 4-core machine as the server**, so the latency figures include CPU contention from the
   simulated callers. A test from a separate machine is pending.
4. **Per-process pieces**: circuit breakers, the outbound-call rate limit and the PDF render lock are per instance
   (each instance learns a provider is down on its own; three timeouts each).
5. **One PostgreSQL connection per instance**, serialised by the store's lock. Enough at the measured load; a pool is
   the next step past it.
6. **Not built**: React frontend, S3-compatible file storage (files are on a shared volume), roles beyond the helper,
   CI running on GitHub (a workflow file needs a token with `workflow` scope; the commands are in
   [TESTING.md](TESTING.md)).
7. **Legal rules** are the Act's schedules as encoded in `rules.py` with regression tests; state-specific rules beyond
   the sample pauses need a check against each state's current notifications.

## Deploy and roll back

Deploy (Linux or Windows PowerShell, Docker installed):

```
cp .env.example .env            # set HELPER_PIN, POSTGRES_PASSWORD, METRICS_TOKEN, GRAFANA_PASSWORD
docker compose -f docker-compose.yml -f deploy/docker-compose.scale.yml up --build -d
```

Roll back (every release is additive and switched by settings):

1. Back up first: `python backend/tools/backup.py backup backup-$(date +%F).zip --data <DATA_DIR>`.
2. Switch a new backend off by removing its setting (`CALL_STATE`, `BACKGROUND_JOBS`, `REDIS_URL`); the app falls
   back to memory, threads and its own process.
3. Code roll back: check out the previous release tag/commit and restart. Schema changes in 1.8.0 to 1.15.0 only add
   tables (`receipt_calls`), so an older release reads the same database.
4. Moving data between SQLite and PostgreSQL: `backup.py backup` from one, `backup.py restore` into an empty data
   folder with `DATABASE_URL` set for the other, then `backup.py verify`.

## Evidence-based score

Points only for implemented and verified functionality; the reason for every missing point is given.

| Area | Points | Awarded | Evidence (verified here) | Why points are missing |
|---|---|---|---|---|
| Architecture | 15 | 11 | Modular monolith kept; each scale-out backend in its own module behind one setting with a fallback (`db.py`, `callstate.py`, `authstate.py`, `tasks.py`, `telephony.py`, `resilience.py`); the app still runs with none of them; the same suite is green on all three storage set-ups | `main.py` is still about 2,300 lines mixing web, phone and admin routes; module-level singletons instead of injected dependencies; one database connection per process instead of a pool |
| Reliability | 15 | 13 | Idempotent turns, call starts, receipts and telephony webhooks; calls in Redis carry over a restart and worker kills with every call completed; outages answer 503 and a turn an outage cuts short is undone; an older copy of a call answers "try again" instead of answering, during a Redis outage and just after it (failed calls with three instances and Redis away 16, then 2, then 0 of 712); a full pass of 11 failure scenarios on 1.15.0 with every receipt exact in all of them | Failure tests ran on one machine with simulated callers and fake providers; live calls in memory (the default) are lost on a restart by design; no live provider or telephony verification |
| Security | 15 | 10 | Shared PIN lockout, signed expiring sessions with sign-out everywhere, Twilio signatures over the full URL, rate limits, upload limits and re-encoding, security headers, metrics behind a token, no personal data in metric labels; pip-audit clean on every pinned dependency; bandit 0 high | One helper role (no role-based access); no CSRF token (SameSite=Strict cookies instead); PIN kept as an environment secret, not a hashed credential store; no automatic data-retention deletion; HSTS and TLS left to the proxy |
| Database integrity | 10 | 8 | Hash chain appended by three workers under an advisory lock and verified over 21,665 lines; one receipt per call by primary key; one transaction per save; backup, restore, verify and SQLite-to-PostgreSQL migration tested; database audit clean after every load and failure run | No migration framework (the schema is created by code); no point-in-time recovery or replica configured |
| Scalability and performance | 15 | 9 | 1,000 simulated sessions for 10 minutes: 21,230 of 21,230 calls completed at 1,851 a minute with a clean audit; workers share Redis and PostgreSQL; PDFs off the critical path; back-pressure (503) instead of collapse | Callers' p95 4.9 s against a 1 s target on one shared 4-core machine; never measured from a separate load machine or across several hosts; one database connection per process |
| AI and voice resilience | 10 | 8 | Breakers and time limits on the LLM and Sarvam; the rules and the browser voice carry every call; the LLM never fills a job card or decides an entitlement; LLM and Sarvam outage scenarios pass; a bulkhead keeps a hanging LLM from queuing turns (slow turns 29 to 6) | The requests already in flight when the LLM hangs still wait their full timeout; no live provider test under load; no cost or quota metrics |
| Testing | 10 | 8 | 1,079 tests green on SQLite, PostgreSQL and Redis call state; 90 browser checks; soak and failure tools with JSON reports and non-zero exits; promtool rule tests | CI not running on GitHub yet; the browser suites live outside the repository; no frontend unit tests |
| Observability | 5 | 4 | Prometheus metrics with route templates and dependency names only; 10-panel Grafana dashboard; 11 alert rules with actions, unit-tested | Metrics are per process (several workers in one container show one); no tracing or central log collection |
| Documentation and deployment | 5 | 4 | A document per concern, each checked against the code; the scale compose stack (verified live on 13 Dec with 1.10.0); backup, restore and roll-back steps; Windows script | The scale stack was not re-run live on 1.13.0 to 1.15.0; no TLS proxy or orchestrator configuration |
| **Total** | **100** | **75** | | |
