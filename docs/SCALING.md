# Scaling Kaam Ki Rasid: PostgreSQL, Redis, RQ workers, Prometheus and Grafana, Twilio and Exotel

Kaam Ki Rasid runs as one small process on a laptop at a panchayat bhawan, and the same code runs as a fleet behind a
load balancer for a state helpline. Every scale-out backend below is **switched on by one setting**, uses the same
application code, and has a **tested fallback**, so turning one on can never take the call line down.

| Setting | Turns on | Why this choice | If it fails mid-call |
|---|---|---|---|
| `DATABASE_URL=postgresql://...` | PostgreSQL instead of the SQLite file (`app/db.py`) | Many app instances share one durable, replicated record book; backups, point-in-time recovery and read replicas come from the database, not the app | The request returns an error and its transaction rolls back: a receipt and its record-book line are written together or not at all, exactly as on SQLite |
| `REDIS_URL=redis://...` | Shared sign-in state (`app/authstate.py`): wrong-PIN lockout and signed-out sessions | A lockout an attacker cannot dodge by hitting another instance; "sign out" ends a session on every instance at once | Each call falls back to the instance's memory and is counted in `kkr_fallbacks_total{dependency="redis"}`; helpers keep signing in |
| `BACKGROUND_JOBS=rq` (+ `REDIS_URL`) | Twilio recording start/delete on an RQ worker (`app/tasks.py`) | Retries (5 s, 30 s, 120 s), a 60 s job limit and a failed-job registry; the web process stays free for callers | The job runs on a thread in the app instead, so no recording is lost |
| always on | `/metrics` in Prometheus text format (`app/metrics.py`) | Latency, errors, fallbacks, calls and receipts as numbers an on-call engineer can alert on | Metrics never block a request: counters are in-process and lock-protected |
| `TELEPHONY_PROVIDER=exotel` | Outgoing calls through Exotel, an Indian carrier (`app/telephony.py`) | Indian virtual numbers (ExoPhones), Indian per-minute pricing, call data with an Indian provider | A refusal or timeout raises `TelephonyError` with the reason and no secrets; Twilio remains the default line |

Start the whole stack (app, PostgreSQL 16, Redis 7, an RQ worker, Prometheus, Grafana) with one command:

```bash
docker compose -f docker-compose.yml -f deploy/docker-compose.scale.yml up --build
# App http://localhost:8080 · Prometheus http://localhost:9090 · Grafana http://localhost:3000 (dashboard "Kaam Ki Rasid")
```

The plain `docker compose up` is unchanged: one container, SQLite in the `kkr-data` volume. Outside Docker:
`pip install -r backend/requirements.txt -r backend/requirements-scale.txt`.

```mermaid
flowchart LR
    W["Worker's phone"] -->|"voice call"| T["Twilio or Exotel"]
    H["Helper's browser"] -->|"HTTPS"| LB["Load balancer, sticky by call id"]
    T -->|"signed webhooks"| LB
    LB --> A1["App instance 1"]
    LB --> A2["App instance 2"]
    A1 & A2 -->|"receipts, record book"| PG[("PostgreSQL")]
    A1 & A2 -->|"PIN lockout, sign-outs, job queue"| R[("Redis")]
    R --> WK["RQ worker: recordings"]
    WK -->|"REST"| T
    P["Prometheus"] -->|"scrape /metrics every 15 s"| A1 & A2
    G["Grafana"] --> P
```

## PostgreSQL: one record book for every instance

- **Same code, two engines.** `store.py` speaks plain SQL; `app/db.py` hands it either a SQLite connection or a
  PostgreSQL one (psycopg 3) that translates the few SQLite-only forms (`?` placeholders, `INSERT OR REPLACE`,
  `INSERT OR IGNORE`, `AUTOINCREMENT`). Rows answer both by position and by column name, exactly like `sqlite3.Row`.
- **The chain never forks.** Appending a receipt to the SHA-256 record book takes a transaction-level advisory lock
  (`pg_advisory_xact_lock`) before reading the last line, so two instances sealing at the same instant queue for a few
  milliseconds instead of both linking to the same previous line.
- **Isolated tenants.** Each data directory maps to its own schema (`kkr_<12 hex>`), so a staging copy and production
  can share one server without seeing each other's rows.
- **Proven by the whole suite.** Every test in `backend/tests` passes on PostgreSQL 16 exactly as it does on SQLite:
  `DATABASE_URL=postgresql://... python -m pytest -q` (see [TESTING.md](TESTING.md)).
- **How it scales.** Writes are tiny (one receipt is a handful of rows). The measured single-process ceiling is about
  120 whole calls a minute ([PRODUCTION-READINESS.md](PRODUCTION-READINESS.md#measured-load-test)); with PostgreSQL,
  more app instances add capacity, and a managed database adds replicas, backups and failover.

## Redis: sign-in state shared by every instance

- **Brute-force lockout across the fleet.** Five wrong PINs from one address in five minutes lock sign-in there. In
  Redis the counter is a fixed window (`SET NX EX` then `INCR`), so an attacker cannot spread guesses over instances.
- **Sign-out means signed out everywhere.** Sessions are stateless HMAC-signed cookies any instance can verify; signing
  out also records the session's signature as revoked for the rest of its life, so a copied cookie dies with it.
- **Outage-proof.** Every Redis call has a memory fallback on the instance; a revocation is also held locally, so it
  holds on that instance even while Redis is away.

## Background jobs: RQ, chosen over Celery and ARQ

The jobs are short synchronous Python functions (Twilio REST calls today; PDF rendering and scheduled follow-up calls
are the natural next jobs). **RQ** runs exactly that on the Redis the deployment already has, with retries, timeouts
and a failed-job registry, and no broker configuration. Celery's routing, beat and result backends are more machinery
than these jobs need, and ARQ is asyncio-only while these functions are synchronous.

- `BACKGROUND_JOBS=rq` sends jobs to queue `kkr`; start workers with `rq worker kkr --url $REDIS_URL` (the compose file
  starts one). Add workers to add throughput; a crashed worker's job is retried by the next one.
- `REDIS_URL` alone keeps jobs on threads, so enabling shared sign-in state can never strand a recording waiting for
  a worker nobody started.
- Every job is counted in `kkr_background_jobs_total{job, ran_on}`, so a dashboard shows when jobs fell back to threads.

## Metrics: Prometheus and Grafana

`GET /metrics` serves Prometheus text format with no extra dependency. It answers this computer and its local network
(a Prometheus container next to the app), or anyone with `Authorization: Bearer $METRICS_TOKEN` when that is set.

| Metric | What it tells the on-call engineer |
|---|---|
| `kkr_http_request_duration_seconds` (histogram, by route template) | p50/p95/p99 latency per endpoint, e.g. one call turn vs. saving a receipt |
| `kkr_http_requests_total{method, route, status}` | traffic and 5xx rate per route |
| `kkr_live_calls` | calls in progress on this instance |
| `kkr_calls_started_total{channel, kind, lang}` | web vs. phone calls, by language |
| `kkr_receipts_total{channel, lang}` | receipts sealed: the outcome that matters |
| `kkr_fallbacks_total{dependency, reason}` | Sarvam STT/TTS, the LLM or Redis was slow or down and the call carried on without it |
| `kkr_logins_total{result}` | sign-ins, wrong PINs and lockouts |
| `kkr_background_jobs_total{job, ran_on}` | jobs on RQ workers vs. threads |
| `kkr_build_info{version}` | which version each instance runs, during a rolling deploy |

`deploy/grafana/dashboards/kaam-ki-rasid.json` is provisioned automatically with ten panels: live calls, receipts in
24 hours, fallbacks, refused sign-ins, latency p50/p95/p99 by route, requests by status, calls by channel and language,
fallbacks by dependency, background jobs, and 5xx rate. Route labels are templates (`/api/calls/{cid}/turn`), so the
number of series stays small however many calls run.

Alert rules (v1.13.0, `deploy/prometheus/alerts.yml`, loaded by the scale stack's Prometheus), each with the action
to take: `KkrDown` (an instance stopped answering), `KkrServerErrors` (5xx above 2% for 5 minutes), `KkrSlowRequests`
(conversation p95 above 1 s for 10 minutes), `KkrCallsRefused` (503 busy), `KkrDatabaseUnavailable`,
`KkrDatabaseReconnects`, `KkrRedisUnavailable`, `KkrProviderBreakerOpen`, `KkrProviderFallbacks`,
`KkrJobsOnThreadFallback` (RQ unreachable) and `KkrNoReceiptsWhileCalling` (calls start, none ends in a receipt).
They read the app's own counters only, so no alert carries personal data. `promtool check rules` and
`promtool test rules deploy/prometheus/alerts.test.yml` (unit tests that make five of them fire, and one stay quiet)
pass.

Counters live in each process. The compose files run one uvicorn process per container, so each scrape is exact;
with several workers in one container (`uvicorn --workers N`) a scrape answers from whichever worker took it, so
scale by containers when the numbers matter, and use the soak test's JSON report for whole-system load figures.

## Telephony: Twilio and Exotel behind one seam

`app/telephony.py` gives the app one interface for the carrier: `configured()` and `place_call(to, answer_url,
status_url)`. `TELEPHONY_PROVIDER` picks it (`twilio` by default).

- **Twilio** runs the full voice line today: inbound and outbound calls, speech and keypad answers through TwiML, the
  recording, and signed webhooks (HMAC-SHA1, constant-time compare, 403 on a bad signature).
- **Exotel** places an outbound call that rings the worker into an Exotel call flow, using Exotel's Voice API v1
  (`POST https://api.exotel.com/v1/Accounts/{sid}/Calls/connect`, Basic auth with API key and token; `From`,
  `CallerId` = your ExoPhone, `Url` = your flow, `CallType=trans`, `StatusCallback`). Settings: `EXOTEL_SID`,
  `EXOTEL_API_KEY`, `EXOTEL_API_TOKEN`, `EXOTEL_CALLER_ID`, `EXOTEL_APP_ID`, `EXOTEL_HOST`.
- **Next on this seam:** running the spoken dialogue itself on Exotel through its streaming voice-bot applet, which
  sends call audio over a WebSocket to the same speech pipeline the browser and Twilio lines already use.

## Live calls: in Redis, shared by every instance, kept across restarts (v1.11.0)

`CALL_STATE=redis` (with `REDIS_URL`) moves every call in progress into Redis (`app/callstate.py`):

- **Shared by instances.** Each call is a JSON document (`kkr:call:<id>`) with a version number. Any instance can
  answer any turn of any call, so a load balancer needs no sticky routing while Redis is up. While Redis is away,
  each instance serves the calls it holds from its own copy; every answer carries a change counter (`seq`, v1.14.0)
  that the call screen sends back, and an instance whose copy is older answers 503 "try again"
  (`kkr_calls_refused_total{reason="stale_copy"}`) rather than answer from it; just after Redis returns, so does a
  copy loaded from Redis while the newest is still being written back (v1.15.0, up to `STALE_COPY_WAIT_SECONDS`,
  then it answers anyway so no call is stuck). Sticky routing by call id still
  shortens such outages (measured with three instances and Redis paused 10 s: 712 of 712 calls completed on 1.15.0).
- **One turn at a time, fleet-wide.** A per-call distributed lock (`SET NX PX` with a random token, released only by
  its owner, freeing itself after 30 s if its holder died) serialises the turns of one call across instances, while
  different calls never wait on each other.
- **Survives restarts.** A restarted instance reloads a call on its next turn and carries on where it stopped; the
  tests restart mid-call and the call still ends in its receipt.
- **Never dropped to make room.** Up to v1.10.0 the 201st live call pushed out the oldest. Now an ended call leaves
  `ENDED_CALL_TTL_SECONDS` (30 min) after its last turn and a silent one after `CALL_TTL_SECONDS` (2 h); a full table
  (`MAX_LIVE_CALLS`, 5,000 per instance) answers new calls "busy, try again" (HTTP 503 with `Retry-After`, or a
  polite spoken message on the phone line) instead of evicting anyone.
- **Redis outage.** The instance keeps serving the calls it holds from its local copy and writes them back when
  Redis returns; a call Redis lost (restart without persistence) is written back from the instance that has it.
- **Plain data only.** Stored state is JSON (dates tagged), never pickled objects, so the store cannot be made to run
  code. The services a call uses are rebuilt from its origin and demo date on whichever instance loads it.

## Retries never duplicate anything (v1.11.0)

- **Turns:** send an `Idempotency-Key` header per turn; a retry with the same key gets the first answer and the turn
  is not run again (so a lost answer can never turn one "yes" into two). The call screen does this and retries a
  turn twice after a network drop or a 503.
- **Starting a call:** a retried `POST /api/calls` with the same key returns the call it already started.
- **Receipts:** at most one receipt per call, enforced by the database (`receipt_calls` primary key). A second save
  of the same call returns the first receipt and writes no new record-book line, even when two instances race.
- Each suppressed duplicate is counted in `kkr_duplicates_suppressed_total{kind}`.

## Duplicate telephony webhooks (v1.12.0)

Twilio retries a webhook when the first attempt could not connect, and, with connection overrides such as `#rp=rt`,
also after a read timeout; a tunnel or proxy can resend a request too. Every `<Gather>` the app sends now carries
the step it belongs to (`/phone/turn?c=<call>&s=<step>`). Twilio signs the whole address, so the step cannot be
changed without failing the signature check (403).

- The first request for a step takes it under the call's lock (`_phone_claim`); a second request for the same step
  gets the first answer's TwiML again (`_phone_repeat`), waiting up to 12 s if the first is still working on it
  (Twilio allows 15 s). The caller's "yes" is never applied to the next question, and no receipt is saved twice.
- A repeated first webhook (`/phone/voice`, same `CallSid`, no answer taken yet) returns the same TwiML; two copies
  arriving at the same moment still make one call (look-up and registration are one step under the table lock).
- A repeated status callback hangs up once; a repeated recording callback keeps one copy (by `RecordingSid`).
- If the call's state is briefly out of reach (Redis away and this instance never served the call), the webhook
  answers with one second of silence and a `<Redirect>` to the same signed address, instead of Twilio's "an
  application error has occurred".
- Each repeat is counted in `kkr_duplicates_suppressed_total{kind="phone_webhook"}`.

Tested in `tests/test_phone_dedupe_v1120.py` (10 tests) and live, signed like Twilio, by
`tools/chaos_test.py --only duplicate_webhooks` (every webhook of every call sent twice at the same moment).

## Receipts first, PDFs after (v1.12.0)

Sealing a receipt takes about 1 ms (one transaction: the record, its record-book line and its call link). Rendering
the application PDF and its thumbnail takes about 0.43 s of CPU (PDF about 0.32 s, PNG about 0.11 s), so in 1.11.0
simultaneous receipts queued behind each other's rendering. `PDF_MODE` moves the rendering off that step:

| `PDF_MODE` | When the PDF is made | Receipt step |
|---|---|---|
| `inline` (default) | as the receipt is sealed, as before | waits for the PDF |
| `lazy` | on the first download of the PDF or its thumbnail (one render per receipt, guarded by a lock) | sealed at once |
| `background` | by a background job at once (an RQ worker with `BACKGROUND_JOBS=rq`, else a thread); if the job is lost, the first download makes it | sealed at once |

The receipt's links are shown at once in every mode. Render time is measured in `kkr_pdf_render_seconds`. The scale
stack (`deploy/docker-compose.scale.yml`) uses `lazy`.

## Circuit breakers (v1.12.0)

`app/resilience.py` keeps one breaker per external dependency: the LLM, Sarvam speech-to-text and Sarvam
text-to-speech. Closed: requests go through. After `CIRCUIT_FAILURES` (default 3) failures in a row (a timeout, a
connection error, a 5xx or a 429) it opens: for `CIRCUIT_COOLDOWN_SECONDS` (default 30) the dependency is not called
at all and the fallback runs at once (the rules for extraction, the browser's or Twilio's voice for speech). Then it
is half-open: one trial request decides whether it closes again. So a provider that hangs costs three timeouts in
total, not one per call. State is exported as `kkr_circuit_open{dependency}` and skipped calls as
`kkr_circuit_skips_total{dependency}`; breakers are per process.

## PostgreSQL and Redis outages (v1.12.0)

- **PostgreSQL** restarts or drops the connection: the next statement outside a transaction reopens it
  (`kkr_db_reconnects_total`). A request that cannot reach the database answers 503 with `Retry-After: 2` (other
  database errors stay 500, so a bug is never dressed up as "try again"); the call screen and the load tools retry
  with the same Idempotency-Key. A receipt is one transaction, so an outage mid-save leaves nothing half-written:
  the call says "sorry, say that again" at the read-back, and the next "yes" saves it, once.
- **Redis** away: an instance keeps serving the calls it holds and writes them back by itself (a background
  flusher, every 2 s) as soon as Redis answers. A turn for a call this instance never served answers 503 (not 404),
  so the client retries instead of losing the call.

## Many instances: what is shared

| State | Where it lives | Shared by instances |
|---|---|---|
| Receipts, letters, check-ins, the record book, settings, the SMS outbox | the database (PostgreSQL with `DATABASE_URL`) | yes |
| Calls in progress, the phone line's call index | Redis with `CALL_STATE=redis` | yes |
| Wrong-PIN counts, signed-out sessions | Redis with `REDIS_URL` | yes |
| Background jobs | Redis queue with `BACKGROUND_JOBS=rq` | yes, any worker |
| Sign-in cookies | stateless HMAC tokens; the key is in `DATA_DIR/session.key` (mount the same key on every instance) | yes |
| Agent lines `/api/tts` may voice (v1.12.0) | Redis with `CALL_STATE=redis` (2 h), and each instance's memory | yes |
| Trial-console call tickets (v1.12.0) | HMAC with a key derived from `DATA_DIR/session.key` | yes |
| Circuit-breaker state, the TTS audio cache, the outbound-dial rate limits, the PDF render lock | each process | no: each process learns and limits on its own |

Receipt files (PDFs, photos, recordings) are written under `DATA_DIR`; instances share them through one volume.
