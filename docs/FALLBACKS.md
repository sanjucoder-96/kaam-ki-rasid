# Fallbacks: what happens when something fails

Every external dependency is optional, time-boxed and has a defined fallback. With **no keys at all** the app runs
end to end (browser speech + rule-based extractor), which is also how the test suite runs. Values below are the
defaults in `backend/app/config.py`; each can be changed with the environment variable of the same name.

## External services

| Dependency | Used for | Time limit (web / phone) | On error, timeout or missing key | Code |
|---|---|---|---|---|
| Sarvam `saaras:v4` | speech → text | `SARVAM_TIMEOUT_SECONDS` 6 s / `PHONE_SARVAM_TIMEOUT_SECONDS` 2.5 s, whole request incl. retries | `SpeechError`; the browser re-asks the same question as a `retry` event, which is **not counted against the caller** (twice per call), then the browser recogniser / typed input carries on | `speech.py` `_capped`, `transcribe`; `dialogue.Call.turn` (`event == "retry"`); `frontend/js/app.js` `stt_retry` |
| Sarvam `bulbul:v3` | agent's voice | same limits | the browser's own voice (web) or Twilio's `<Say>` voice (phone) speaks the line; the receipt notes that a browser-voiced line is not in the recording | `speech.py` `synthesize`; `frontend/js/voice.js` |
| LLM (Sarvam-105B or any OpenAI-compatible API, e.g. Groq via `LLM_PROVIDER=openai`) | filling gaps the rules left | `LLM_TIMEOUT_SECONDS` 8 s / `PHONE_LLM_TIMEOUT_SECONDS` 2 s, whole answer incl. retries | returns `None` and the rule result stands; a late answer is dropped (it finishes on a 4-thread pool, never blocking the call) | `llm.py` `extract`; `dialogue.Call._extract_fields` |
| Browser Web Speech API | speech → text with no key | browser | no recogniser: the helper box opens for typing; a language the browser can't recognise is **never** swapped for another language | `frontend/js/app.js` |
| Twilio | real phone line | Twilio waits 5 s per step on trial (15 s paid) | bad or missing signature → 403; huge body → 413; trial step limit → the call ends politely with the receipt number read out; Odia (needs `<Record>`) is not offered on a trial account | `phone.py` |

The LLM is never asked for job-card numbers (identifiers stay on the speech/keypad path), and whatever it returns
is re-validated by the same code as a rule answer: names must be strings, dates must parse, and a number of days is
kept only if the caller actually said a duration (`durations_in`), never the day of a date said in the same breath.

## The caller

| What happens | What the agent does | Code / test |
|---|---|---|
| Silence once | asks the same question again | `dialogue.Call._on_silence` |
| Silence twice | ends the call the way that step would end; never confirms a delete | `_on_silence`; `tests/test_no_hangs.py` |
| "I didn't understand" / "पता नहीं" / "याद नहीं" / "not sure" | **never** a "no": the question again in simpler words; a second time hands over to a helper | `CONFUSED_PHRASES`; `tests/test_confusion.py` |
| "Say that again" / "फिर से बोलिए" | repeats the question, free twice per question | `_repeat_question` |
| "Who are you?", "Is this government?", "Why record?", "आप कौन हो?" | at consent: explains who we are, then asks for consent again; nothing is recorded before a yes. During the details (1.8.1): the same answer, then the same question again, no strike | `CONSENT_IDENTITY_QUESTIONS`; `tests/test_phrases_v180.py` |
| "Hello, can you hear me?" / "हेलो, आवाज़ आ रही है?" | the question again, free twice per question; "hello, my name is Ramesh" is still read as a name | `HEARING_CHECKS`; `tests/test_phrases_v180.py` |
| "I need work" / "मुझे काम चाहिए" where details were asked | not a wrong answer: goes on to "What is your name?" (or repeats the single question asked), no strike | `WORK_REQUEST_ONLY`; `tests/test_phrases_v180.py` |
| Low recogniser confidence or a near-silent clip | treated as unclear, the question again | `Call.turn` (`confidence < 0.35`, `peak < 0.008`) |
| Another language than the call's | says which languages are supported and gives the union's number; the call language never switches on a guess | `_other_language`; `tests/test_honest_and_locked.py` |
| OTP, PIN, bank account, Aadhaar, password mentioned | warned not to share it, the line is redacted in the transcript, the question again | `SENSITIVE` in `lexicon.py`; `Call.turn` (`ex.sensitive`) |
| Details incomplete when the call has to end | saved as an **incomplete** receipt and a union volunteer is offered to call back | `dialogue.py` `CALLBACK` |
| "Delete my data" | spoken confirmation first; silence, an unclear answer or a bare "sure" never confirms a delete | `DELETE_CONFIRM`; `tests/test_dialogue.py` (`test_delete_my_data_needs_a_yes`, `test_delete_then_silence_after_the_receipt_keeps_it`) |

## The server

* **One lock per call** (`callstate` `lock()`: in-process, plus a token-owned Redis lock with `CALL_STATE=redis`),
  so a slow LLM answer for one caller never holds up another, and two instances never answer one call at once.
* **Circuit breakers** (v1.12.0, `app/resilience.py`): after 3 failures in a row the LLM, Sarvam speech-to-text or
  Sarvam text-to-speech is skipped for 30 s and its fallback runs at once (rules; the browser's or Twilio's voice),
  then one trial request decides. A provider that hangs costs three timeouts in total, not one per call.
* **LLM bulkhead** (v1.14.0, `LLM_MAX_INFLIGHT`, default 4 per process): a turn that finds every LLM slot taken goes
  to the rules at once (`kkr_fallbacks_total{dependency="llm",reason="busy"}`), so while the LLM hangs only the
  requests already in flight wait out their limit. Measured (`llm_outage`): turns over 4 s went from 29 of 217 to
  6 of 233.
* **Database out of reach** (v1.12.0): PostgreSQL restarting or SQLite locked answers 503 + `Retry-After`; the
  connection is reopened before the next statement. A receipt is one transaction: never half-saved.
* **Redis out of reach**: calls this instance holds carry on and are written back when Redis returns; a call held
  elsewhere answers 503 (retry), never 404. With several instances, an instance whose own copy is older than the
  call screen's last answer (`seq`, v1.14.0) answers 503 too, so the retry reaches the newest copy; a phone webhook a
  step ahead of the copy is held a second and asked again. Just after Redis returns (v1.15.0), a copy loaded from
  Redis that is older than the caller's side says "try again" too, for up to `STALE_COPY_WAIT_SECONDS` (10 s) while
  the newest copy is written back; then it answers anyway, so no call is ever stuck.
* **The same request twice** (a lost answer retried, Twilio retrying a webhook): web turns and call starts by
  `Idempotency-Key`, phone webhooks by the step in their signed address; the first answer is returned again and
  nothing runs twice. At most one receipt per call, enforced by the database.
* **Tamper evidence**: a changed receipt, file or check-in no longer matches its line in the record book
  (`seal.py`); the public `/v/<receipt>` page shows it, and changes to a tampered record are refused with HTTP 409
  (`main.py`).
* **No key, no network**: the whole flow, the PDFs, the letters and the deadlines work offline except the browser's
  own speech service; `docker compose up` needs no `.env`.
* **Helper PIN** (`HELPER_PIN`): without one, only this computer and the local network reach the helper screens.

## How to see the fallbacks yourself

```bash
cd backend
python -m pytest -q tests/test_no_hangs.py tests/test_confusion.py tests/test_phrases_v180.py   # caller-side
python -m pytest -q tests/test_phone.py -k "signature or huge or trial or step"                 # phone line
python -m pytest -q -k "timeout or slow or late"                                                # time limits
```
