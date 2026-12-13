# Latency

## Measured (v1.8.0)

`backend/tools/bench_turns.py` runs whole web calls through the real HTTP API (FastAPI `TestClient`, fresh temporary
database, no keys, rules only) and times the server side of each step.

```
cd backend && python tools/bench_turns.py 30
```

Result on 13 Dec 2026, 4-core x86-64 Linux container, Python 3.12, 30 calls:

| Step | n | p50 | p95 | max |
|---|---|---|---|---|
| One call turn (text in → next question out) | 90 | 4.7 ms | 6.0 ms | 6.3 ms |
| Receipt made (read-back "yes": save + seal + one-page PDF in the worker's script) | 30 | 462 ms | 492 ms | 499 ms |
| Application PDF download | 30 | 5.4 ms | 8.2 ms | 16.8 ms |

Under load (many callers at once, real server, full integrity audit afterwards) see the
[measured load test](PRODUCTION-READINESS.md#measured-load-test): 100 whole calls from 20 simultaneous callers, 0 errors,
100/100 receipts exactly as said, an unbroken 100-line record book, 121 whole calls a minute from one process.

Not measured here, because they depend on the network and on third parties rather than on this code: speech-to-text
(browser or Sarvam), the voice (browser, Sarvam or Twilio), the LLM, and Twilio's own round trip. Each of those is
capped instead (next section), so the worst case is bounded even when a service is slow.

## What is done to keep a call fast

| Technique | Where |
|---|---|
| The rules answer first; the LLM is called **only** when the rules left a gap in the field being asked for, never for job cards, never when the card is with the panchayat | `dialogue.Call._extract_fields` |
| Hard caps on every remote call, whole request including retries: Sarvam 6 s web / 2.5 s phone, LLM 8 s web / 2 s phone; past the cap the call carries on without it | `speech._capped`, `llm.extract` |
| A late LLM answer finishes on a background thread pool and is dropped, so a slow model never holds the turn | `llm._pool` |
| Sarvam TTS remembers which request shape it accepted, so a working key costs one request per line, not up to four | `speech._tts_shape` |
| One lock per call, not one global lock, so callers never wait on each other | `main._call_locks` |
| Phone: shorter caps sized to Twilio's 5 s trial webhook timeout, speech and keypad in one `<Gather>`, `speechTimeout` 2 s on open questions | `config.py`, `phone.py` |
| Frontend has no build step and no framework: plain JS modules and local fonts, so the call screen loads from the laptop with no CDN | `frontend/` |

## Recommended settings for a live demo

* With Groq: `LLM_PROVIDER=openai`, `LLM_BASE_URL=https://api.groq.com/openai/v1`, a fast `LLM_MODEL`, and
  `LLM_TIMEOUT_SECONDS=3` (the 8 s default is sized for Sarvam-105B).
* On a phone call keep the 2 s / 2.5 s caps: Twilio cuts a trial step at 5 s.
* If the venue network is poor, leave the keys out: the rules-only path above is the fallback and is what the test
  suite exercises.
