# Testing

## Run

```bash
cd backend
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt pytest
python -m pytest -q                                  # 1,025 tests, about 2 minutes, no keys and no network needed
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

## Not covered by automated tests

Real speech recognition accuracy on rural voices, live Sarvam / Groq answers, a live Twilio call, and the recording
on a real laptop's microphone and speakers. These need keys, a phone and people, and are checked by hand before a demo.
