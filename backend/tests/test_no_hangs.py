"""v1.5.0 item 2: nothing hangs on stage or on the phone.

- Sarvam speech and the LLM have hard time limits (the whole request, retries included); past them the call goes on
  with the browser's voice / recogniser, Twilio's voice, or the rules.
- The LLM is asked only when the rules missed, so a turn the rules understand never waits for it.
- Our own speech-to-text failing is never counted against the caller ("retry": asked again, free, twice a call).
- A Twilio trial call ends politely by its last allowed step, with nothing lost (Twilio itself cuts it off at 10).
- On the phone the receipt number is read out twice instead of "write it down".
"""
import asyncio
import time
from datetime import date, timedelta
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from app import config, llm, main, phone, speech
from app import prompts as P
from app.dialogue import Call
from test_dialogue import REQUEST, FakeStore
from test_phone import BASE, Phone, line, spoken, start_date  # noqa: F401 - `line` is a fixture


# ------------------------------------------------------------------ Sarvam: a hard limit, and always a SpeechError
@pytest.fixture
def sarvam_key(monkeypatch):
    monkeypatch.setattr(config, "SARVAM_API_KEY", "test-key")
    monkeypatch.setattr(speech, "_tts_shape", None)


def slow_post(seconds):
    async def post(self, *a, **k):
        await asyncio.sleep(seconds)
        raise AssertionError("should have been cut off")
    return post


def test_slow_sarvam_speech_to_text_is_cut_off(sarvam_key, monkeypatch):
    monkeypatch.setattr(httpx.AsyncClient, "post", slow_post(5))
    t = time.monotonic()
    with pytest.raises(speech.SpeechError, match="longer than 0.3 s"):
        asyncio.run(speech.transcribe(b"RIFF", "a.wav", "audio/wav", "hi", timeout=0.3))
    assert time.monotonic() - t < 1.5


def test_slow_sarvam_voice_is_cut_off_retries_included(sarvam_key, monkeypatch):
    calls = []

    async def post(self, url, **k):
        calls.append(k["json"])
        await asyncio.sleep(0.2)
        return httpx.Response(422, text="bad field", request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx.AsyncClient, "post", post)
    t = time.monotonic()
    with pytest.raises(speech.SpeechError):
        asyncio.run(speech.synthesize("नमस्ते", "hi", timeout=0.5))  # four shapes x 0.2 s would be 0.8 s
    assert time.monotonic() - t < 1.2 and len(calls) < 4


def test_unreachable_sarvam_is_a_speech_error_not_a_500(sarvam_key, monkeypatch):
    async def post(self, url, **k):
        raise httpx.ConnectError("no route", request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx.AsyncClient, "post", post)
    with pytest.raises(speech.SpeechError, match="unreachable"):
        asyncio.run(speech.synthesize("नमस्ते", "hi"))
    with pytest.raises(speech.SpeechError, match="unreachable"):
        asyncio.run(speech.transcribe(b"RIFF", "a.wav", "audio/wav", "hi"))


def test_the_voice_request_shape_that_worked_is_tried_first(sarvam_key, monkeypatch):
    sent = []

    async def post(self, url, json=None, **k):
        sent.append(sorted(json))
        ok = "target_language_code" in json and "speaker" in json
        return httpx.Response(200 if ok else 422, json={"audios": ["UklGRg=="]} if ok else {"error": "x"},
                              request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx.AsyncClient, "post", post)
    assert asyncio.run(speech.synthesize("एक", "hi")) == b"RIFF"
    assert len(sent) == 2
    sent.clear()
    assert asyncio.run(speech.synthesize("दो", "hi")) == b"RIFF"
    assert len(sent) == 1  # straight to the shape Sarvam accepted


def test_api_stt_answers_502_quickly_when_sarvam_hangs(sarvam_key, monkeypatch):
    monkeypatch.setattr(config, "HELPER_PIN", "")
    monkeypatch.setattr(config, "SARVAM_TIMEOUT_SECONDS", 0.3)
    monkeypatch.setattr(httpx.AsyncClient, "post", slow_post(5))
    with TestClient(main.app) as c:
        t = time.monotonic()
        r = c.post("/api/stt", files={"file": ("s.wav", b"RIFF0000", "audio/wav")}, data={"lang": "hi"})
        assert r.status_code == 502 and r.json()["error"] == "stt_failed"
        assert time.monotonic() - t < 2


def test_the_browser_waits_for_sarvam_two_seconds_longer_than_the_server(monkeypatch):
    """Raising SARVAM_TIMEOUT_SECONDS must raise the browser's own limit too, or the browser gives up first."""
    monkeypatch.setattr(config, "HELPER_PIN", "")
    monkeypatch.setattr(config, "SARVAM_TIMEOUT_SECONDS", 10)
    with TestClient(main.app) as c:
        assert c.get("/api/config").json()["sarvam_timeout"] == 10
    js = Path(__file__).resolve().parents[2] / "frontend" / "js"
    assert "sarvamMs: Math.round(((Number(S.config.sarvam_timeout) || 6) + 2) * 1000)" in (js / "app.js").read_text()
    voice = (js / "voice.js").read_text()
    assert voice.count("this.sarvamMs);") == 2 and "}, SARVAM_FETCH_MS);" not in voice


# ------------------------------------------------------------------ the LLM: a hard limit, and only when rules miss
def test_a_slow_llm_is_dropped_at_its_limit(monkeypatch):
    monkeypatch.setattr(config, "llm_provider", lambda: "openai")
    monkeypatch.setattr(llm, "_post", lambda *a, **k: time.sleep(3) or {})
    t = time.monotonic()
    assert llm.extract("मेरा नाम रमेश", None, date(2026, 12, 9), "hi", timeout=0.3) is None
    assert time.monotonic() - t < 1.0


def test_the_phone_gives_the_llm_its_own_shorter_limit(monkeypatch):
    seen = []
    monkeypatch.setattr(config, "llm_provider", lambda: "openai")
    monkeypatch.setattr(llm, "_extract", lambda provider, text, target, today, seconds: seen.append(seconds) or {})
    llm.extract("x", None, date(2026, 12, 9), "hi", channel="phone")
    llm.extract("x", None, date(2026, 12, 9), "hi")
    assert seen == [config.PHONE_LLM_TIMEOUT_SECONDS, config.LLM_TIMEOUT_SECONDS]
    assert config.PHONE_LLM_TIMEOUT_SECONDS <= 2


def test_the_llm_is_asked_only_when_the_rules_missed():
    asked = []

    def fake_llm(text, target, today, lang, **kw):
        asked.append((text, target, kw.get("channel")))
        return {"start_date": (today + timedelta(days=10)).isoformat()} if target == "start_date" else {}

    st = FakeStore()
    c = Call(st.services(llm=fake_llm), caller_id="+91 90000 00001")
    c.start(); c.turn("हाँ")
    r = c.turn(REQUEST)  # first answer is missing a village; empty model response leaves the follow-up
    assert asked == [(REQUEST, None, "web")] and r["state"] == "ASK" and r["focus"] == "village"
    asked.clear()
    r = c.turn("रामपुर")  # the rules got the village: no LLM
    assert asked == [] and c.f["village"] == "रामपुर" and c.extractor == "rules"
    c2 = Call(st.services(llm=fake_llm), caller_id="+91 90000 00002", channel="phone")
    c2.start(); c2.turn("हाँ")
    r = c2.turn("मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 / 245 है, गाँव रामपुर। मुझे 14 दिन काम चाहिए।")
    assert len(asked) == 1 and asked[0][1:] == (None, "phone") and r["focus"] == "start_date"
    asked.clear()
    c2.turn("अगले महीने की शुरुआत में")  # no date the rules can read: the LLM is asked, with the channel
    assert asked == [("अगले महीने की शुरुआत में", "start_date", "phone")]
    assert c2.f["start_date"] == st.now.date() + timedelta(days=10) and c2.extractor == "llm"


# ------------------------------------------------------------------ our speech-to-text failing is not the caller's fault
def test_a_failed_transcription_is_asked_again_free_twice():
    st = FakeStore()
    c = Call(st.services(), caller_id="+91 90000 00001")
    q = c.start()["agent"][-1]["text"]
    for _ in range(2):
        r = c.turn(None, event="retry")
        assert r["state"] == "CONSENT" and r["agent"][-1]["text"] == q and c.failed_here() == 0 and not r["ended"]
    r = c.turn(None, event="retry")  # a third time in one call counts as unclear audio
    assert c.failed_here() == 1 and not r["ended"]


# ------------------------------------------------------------------ phone: the number twice
def test_the_phone_reads_the_receipt_number_twice_and_the_web_once():
    st = FakeStore()
    for channel, times in (("phone", 2), ("web", 1)):
        c = Call(st.services(), caller_id="+91 90000 00001", channel=channel)
        c.start(); c.turn("हाँ"); c.turn(REQUEST); c.turn("रामपुर")
        r = c.turn("हाँ")
        if r["state"] == "PAUSE_OFFER":
            r = c.turn("हाँ")
        assert r["state"] == "SHARE"
        spoken_line = " ".join(m["speak"] for m in r["agent"])
        assert spoken_line.count(P.receipt_slot(c.request_id)["hi_speak"]) == times
        assert "लिख" not in spoken_line


# ------------------------------------------------------------------ Twilio trial: is it one, and the step limit
def test_trial_or_paid(monkeypatch):
    monkeypatch.setattr(config, "PHONE_TRIAL", "auto")
    monkeypatch.setitem(phone._account, "type", None)
    assert phone.is_trial()  # not known yet: the stricter limits
    monkeypatch.setitem(phone._account, "type", "Full")
    assert not phone.is_trial() and phone.step_limit() is None
    monkeypatch.setitem(phone._account, "type", "Trial")
    assert phone.is_trial() and phone.step_limit() == 8
    monkeypatch.setattr(config, "PHONE_TRIAL", "false")
    assert not phone.is_trial()
    monkeypatch.setattr(config, "PHONE_TRIAL", "true")
    monkeypatch.setattr(config, "PHONE_MAX_STEPS", 40)
    assert phone.step_limit() == 9  # never past Twilio's own 10


def test_the_account_type_comes_from_twilio_once(monkeypatch):
    got = []
    monkeypatch.setattr(config, "TWILIO_AUTH_TOKEN", "x" * 32)
    monkeypatch.setattr(config, "TWILIO_ACCOUNT_SID", "AC" + "1" * 32)
    monkeypatch.setitem(phone._account, "type", None)

    def get(url, **k):
        got.append(url)
        return httpx.Response(200, json={"sid": "AC" + "1" * 32, "type": "Full"}, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx, "get", get)
    assert phone.account_type() == "Full" and phone.account_type() == "Full"
    assert got == [f"{phone.API}/Accounts/{'AC' + '1' * 32}.json"]
    monkeypatch.setattr(config, "PHONE_TRIAL", "auto")
    assert not phone.is_trial()


@pytest.fixture
def trial(line, monkeypatch):  # noqa: F811
    monkeypatch.setattr(config, "PHONE_TRIAL", "true")
    monkeypatch.setattr(config, "PHONE_MAX_STEPS", 8)
    return line


def test_a_clean_trial_call_never_meets_the_limit(trial):
    p = Phone(trial, 301, frm="+919876500301")
    p.ring(); p.say("हाँ"); p.say(start_date()[1]); p.say("रामपुर")
    p.press("1")
    if p.call.state == "PAUSE_OFFER":
        p.press("1")
    assert p.call.state == "SHARE"
    p.press("2")
    assert p.ended and main._phone_meta[p.call.id]["hops"] <= 6
    assert "ख़त्म करनी होगी" not in spoken(p.root)


def test_a_trial_call_ends_politely_at_its_last_step_and_saves_what_it_has(trial):
    p = Phone(trial, 302, frm="+919876500302")
    p.ring()
    p.say("फिर से बोलिए"); p.say("फिर से बोलिए"); p.say("हाँ")      # steps 1-3: consent, after two repeats
    p.say("फिर से बोलिए"); p.say("फिर से बोलिए")                    # 4-5
    p.say(start_date()[1])                                           # 6: all but the village
    p.say("फिर से बोलिए")                                           # 7
    assert not p.ended and p.call.state == "ASK"
    root = p.say("रामपुर")                                           # 8: the last step the app allows
    assert p.ended and root.find("Gather") is None and root.find("Hangup") is not None
    said = spoken(root)
    rid = p.call.request_id
    rec = main.store.get_request(rid)
    assert rec["status"] == "incomplete" and rec["callback_requested"] and rec["village"] == "रामपुर"
    assert "यह कॉल अब ख़त्म करनी होगी" in said
    assert said.count(P.receipt_slot(rid)["hi_speak"]) == 2
    assert main._phone_meta[p.call.id]["hops"] == 8


def test_the_last_step_never_starts_with_sure_here_it_is_again(trial):
    """'Sure, here it is again' (or 'Please say yes or no') right before 'This call has to end now' contradicts
    itself: a lead into a question goes with the question."""
    p = Phone(trial, 311, frm="+919876500311")
    p.ring(); p.say("हाँ"); p.say(start_date()[1])                   # steps 1-2
    for _ in range(5):                                               # 3-7
        p.say("फिर से बोलिए")
    assert not p.ended
    root = p.say("फिर से बोलिए")  # step 8
    said = spoken(root)
    assert p.ended and "यह कॉल अब ख़त्म करनी होगी" in said
    assert P.render("repeat_lead", "hi")["text"] not in said and "हाँ या ना" not in said
    assert main._phone_meta[p.call.id]["hops"] == 8


def test_at_the_last_step_a_finished_receipt_is_kept_and_not_shared(trial, monkeypatch):
    monkeypatch.setattr(config, "PHONE_MAX_STEPS", 4)
    p = Phone(trial, 303, frm="+919876500303")
    p.ring(); p.say("हाँ"); p.say(start_date()[1]); p.say("रामपुर")
    root = p.press("1")  # step 4: the read-back's yes makes the receipt
    if not p.ended:  # a farm-season pause offer took the step: start again outside it
        pytest.skip("pause window on this date")
    said = spoken(root)
    rec = main.store.get_request(p.call.request_id)
    assert rec["status"] == "waiting" and not rec["shared_with_union"]
    assert said.count(P.receipt_slot(rec["id"])["hi_speak"]) == 2  # once in "recorded", not again after it
    assert "माँग रिकॉर्ड हो गई" in said and root.find("Gather") is None


def test_before_consent_the_last_step_saves_nothing(trial, monkeypatch):
    monkeypatch.setattr(config, "PHONE_MAX_STEPS", 3)
    p = Phone(trial, 304, frm="+919876500304")
    p.ring(); p.say("फिर से बोलिए"); p.say("फिर से बोलिए")
    root = p.say("समझ नहीं आया")  # step 3, still no yes
    assert p.ended and p.call.request_id is None
    assert not [r for r in main.store.list_requests() if r.get("phone") == p.call.caller_id]
    assert "कुछ भी सेव नहीं किया गया" in spoken(root)


def test_a_paid_account_has_no_step_limit(line):  # noqa: F811
    p = Phone(line, 305, frm="+919876500305")
    p.ring()
    for _ in range(2):
        p.say("फिर से बोलिए")
    p.say("हाँ")
    for _ in range(2):
        p.say("फिर से बोलिए")
    p.say(start_date()[1]); p.say("फिर से बोलिए"); p.say("फिर से बोलिए")
    root = p.say("रामपुर")  # step 9
    assert not p.ended and root.find("Gather") is not None and p.call.state == "READBACK"


def test_odia_is_not_offered_on_a_trial(trial, monkeypatch):
    monkeypatch.setattr(speech, "enabled", lambda: True)
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["hi", "od"])
    assert phone.menu_languages() == ["hi"]
    root = Phone(trial, 306).ring()  # one language left: no menu, straight to Hindi
    assert root.find("Gather").get("action").startswith(BASE + "/phone/turn?c=")
    p = Phone(trial, 307)
    p.root = None
    from test_phone import signed, twiml
    r = twiml(signed(trial, "/phone/voice?lang=od", p.base(CallStatus="ringing")))
    assert main._calls[main._phone_sids[p.sid]].lang == "hi" and r.find("Record") is None
