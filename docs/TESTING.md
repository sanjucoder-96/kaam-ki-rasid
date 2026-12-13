# Testing

## Run

```bash
cd backend
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt pytest
python -m pytest -q                                  # 1,079 tests (2 skip without PostgreSQL), about 2 minutes, no keys or network
DATABASE_URL=postgresql://user:pass@host/db python -m pytest -q   # the same suite on PostgreSQL (v1.10.0)
```

Every test uses a temporary database and removes API keys, so it never touches real data or a paid API. Sarvam,
the LLM and Twilio are replaced by fakes that can be made slow, wrong or unreachable, which is how the time limits and
fallbacks in [FALLBACKS.md](FALLBACKS.md) are tested.

## What is covered (test files in `backend/tests/`)

| Area | Files |
|---|---|
| Extractor: numbers, dates, job cards, names, villages, yes/no in Hindi, Bhojpuri, Odia, Telugu, Kannada, Hinglish | `test_nlu.py`, `test_languages.py` |
| Every call path, including failure paths, silence, confusion, "say again", language lock | `test_dialogue.py`, `test_confusion.py`, `test_honest_and_locked.py`, `test_no_hangs.py` |
| Whole-reply phrases (v1.8.0 / 1.8.1), each tested where it must work and where it must not | `test_phrases_v180.py` |
| Legal clocks, allowance, wage-delay compensation, grievance / appeal / Ombudsperson dates, letters | `test_clocks.py`, `test_ombudsperson_dates.py`, `test_refusal.py`, `test_card_held.py` |
| Hash-chained record book, QR check page, stamp dates, tampering | `test_seal.py`, `test_stamp.py` |
| HTTP API, helper sign-in, server safety, returning callers | `test_api.py`, `test_auth.py`, `test_security.py`, `test_returning.py` |
| Phone line: signed webhooks, keypad, trial step limit, four languages | `test_phone.py` |
| 1.7.0 fixes and the call recording | `test_v170_fixes.py`, `test_v170_audio.py` |

### Load, failures and duplicates (v1.12.0)

- `test_pdf_mode_v1120.py`: with `PDF_MODE=lazy` the receipt is sealed and linked at once and the first download
  renders the PDF exactly once; `background` mode on a thread; a lost job still yields the PDF; `inline` unchanged.
- `test_resilience_v1120.py`: a breaker opens after repeated failures, half-opens after the cool-down and closes on a
  success; a dead LLM costs its timeout only until the breaker opens; 429 opens it; the Sarvam breaker skips at once;
  a PostgreSQL connection comes back after it drops (with `DATABASE_URL`); a locked or unreachable database answers
  503 with `Retry-After`, any other database error stays 500.
- `test_phone_dedupe_v1120.py`: every `<Gather>` carries its step; the same webhook twice is answered once, word for
  word (including the read-back "yes": one receipt); a repeat that arrives while the first is still working waits
  for its answer; a first webhook twice makes one call; status and recording callbacks twice act once; a changed
  step fails Twilio's signature check.
- `test_callstate_v1110.py` (v1.12.0 additions): finished calls make room in a full table, calls in progress never;
  with Redis the instance's table is a cache that never refuses while its calls are saved in Redis, and keeps calls
  not yet written back; a call held elsewhere while Redis is away answers 503, not 404; the flusher writes calls back
  without waiting for a turn and leaves a call alone mid-turn; any instance voices an agent line another instance
  said; trial-console tickets hold on every instance.

- `test_backup_v1120.py`: backup, restore into a new folder and verify (same record-book head, every receipt and
  recording checks out, file paths moved to the new folder); restore never overwrites a folder with receipts;
  a changed archive is refused; verify reports a receipt changed behind the app's back and one added with no line in
  the book (the labelled SAMPLE receipts, unsealed by design, are reported apart). With
  `KKR_MIGRATION_DATABASE_URL=postgresql://...` it also moves a backup between SQLite and PostgreSQL (the direction
  opposite to the suite's own database); on 13 Dec 2026 that ran SQLite → PostgreSQL 16.2.

### An older copy of a call, and the LLM bulkhead (v1.14.0)

* `test_stale_copy_v1140.py` (8): every answer carries a growing `seq`; while Redis is away, the instance holding an
  older copy answers a newer call screen 503 "try again"; just after Redis returns, a copy loaded from Redis that is
  older says "try again" until the newest copy is written back, and after `STALE_COPY_WAIT_SECONDS` answers anyway
  (v1.15.0; both fail on 1.14.0); a new call stored in Redis carries the `seq` its screen got, so another
  instance answers its first turn at once (v1.15.0); the in-process store serves a `seq` ahead at once, and a turn without `seq` works as before; a Twilio webhook a step ahead of an older copy
  holds the line instead of answering. The web and phone tests fail with the guards taken out.
* `test_bulkhead_v1140.py` (2): with every LLM slot taken by a waiting request, the next turn is answered by the
  rules at once; a slot comes back even when its request fails.

### Outages mid-turn (v1.13.0)

- `test_outage_turn_v1130.py`: the database out of reach in the middle of the receipt turn answers 503 with
  `Retry-After`, leaves the call exactly as it was (state, answers, transcript) and the record book untouched, and the
  retry with the same Idempotency-Key seals exactly one receipt; an outage early in a turn is "try again", not "say
  again"; a bug (not an outage) is still "say again" without ending the call. The first two fail on 1.12.0.

### Load and failure tools (v1.12.0)

Both start the real server (uvicorn, the same app), drive complete web conversations through the HTTP API with think
time, audit the database afterwards (one receipt per completed call, every receipt's fields as said, unique receipt
numbers, the whole record book verifying from line 1), write a JSON report and exit nonzero when an assertion fails.
A session is a simulated caller over HTTP: no audio, no phone network, no speech or AI provider unless a scenario
adds a fake one. Results: [PRODUCTION-READINESS.md](PRODUCTION-READINESS.md#sustained-load-v1120).

```
cd backend
python tools/soak_test.py                                  # 10, 50, 100, 250, 500 sessions x 60 s, then 1,000 x 600 s
python tools/soak_test.py --stages 1000:600 --ramp 60 --workers 3 --procs 3 --redis redis://127.0.0.1:6379/0 \
    --database-url postgresql://... --report soak.json     # --procs: callers split over 3 processes, plus a probe
python tools/chaos_test.py --redis redis://127.0.0.1:6379/0 --redis-container <redis container> \
    --database-url postgresql://... --pg-stop "<command>" --pg-start "<command>" --report chaos.json
```

### Live call state and idempotency (v1.11.0)

- The whole suite also runs with `CALL_STATE=redis REDIS_URL=redis://...`: every call in every test is stored in
  Redis after each turn. On 13 Dec 2026 it passed against Redis 7 as well as with the in-process store, and on
  PostgreSQL 16.
- `test_callstate_v1110.py`: every field survives JSON; a full table refuses new calls and evicts nobody; ended and
  silent calls expire; two instances share one call; a restart mid-call still ends in a receipt (store level and HTTP
  level); one turn at a time per call across instances; a lock is released only by its owner; a Redis outage keeps
  the call going and writes it back; a call Redis lost is written back.
- `test_idempotency_v1110.py`: a retried turn is answered once; retrying the turn that makes the receipt adds no
  receipt and no record-book line; a retried call start returns the same call; six racing saves of one call make one
  receipt and the chain still verifies.

### Scale-out backends (v1.10.0)

- The whole suite runs on PostgreSQL when `DATABASE_URL` is set; on 13 Dec 2026 it passed on PostgreSQL 16.2 (an
  embedded server from the `pgserver` package) as well as on SQLite.
- `test_scale_v1100.py`: sign-in state on memory and on Redis (fakeredis), two instances sharing one lockout and one
  sign-out, a Redis outage (a dead port) falling back to memory, jobs on an RQ queue, and the thread fallback.
- `test_telephony_v1100.py`: provider choice, the exact Exotel `Calls/connect` request (on a mock transport), and every
  failure reported without secrets.
- `test_metrics.py`: the Prometheus format, what is counted, and who may read `/metrics`.

## Determinism

Tests never depend on the day they are run. Most freeze "today" (`DEMO_TODAY` or a fixed `date(2026, 12, 13)`).
The phone tests that use the real clock pick a start date outside the sample farm-season pause windows
(`tests/test_phone.py::start_date`); before 1.8.0, four of them failed between 13 Dec and 3 Jan because "today + 2"
fell inside the sample Bihar pause (15 Dec to 5 Jan).

## Other checks

* `python tools/bench_turns.py 30`: server-side latency of whole calls ([LATENCY.md](LATENCY.md)).
* `python tools/load_test.py 20 5`: 20 simultaneous virtual callers against the real server, then a full database and
  record-book audit ([PRODUCTION-READINESS.md](PRODUCTION-READINESS.md#measured-load-test)).
* `python tools/phone_sim.py`: a whole signed phone call against a running server, no Twilio account needed.
* `python tools/twilio_check.py`: checks a live Twilio set-up (webhook URL, signature, trial status).
* `promtool check rules deploy/prometheus/alerts.yml` and `promtool test rules deploy/prometheus/alerts.test.yml`:
  the alert rules parse, and five of them fire (and one stays quiet) on synthetic series (v1.13.0).
* Security scans (v1.13.0): `pip-audit -r constraints.txt -r requirements-scale.txt --no-deps --vulnerability-service
  pypi` and `bandit -r app -lll`; lint gate `ruff check . --select E9,F63,F7,F82`. Results in
  [ENGINEERING-REPORT.md](ENGINEERING-REPORT.md#security).
* `deploy/ci/ci.yml`: all of the above as a GitHub Actions workflow (not active until copied to `.github/workflows/`).

## Not covered by automated tests

Real speech recognition accuracy on rural voices, live Sarvam / Groq answers, a live Twilio call, and the recording
on a real laptop's microphone and speakers. These need keys, a phone and people, and are checked by hand before a demo.
