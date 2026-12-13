"""v1.12.0: a phone webhook that arrives twice is answered once.

Twilio retries a webhook when the first attempt could not connect, and with connection overrides (#rp=rt) also when
the answer was slow; a tunnel or proxy can resend a request too. Each <Gather> the app sends carries the step it
belongs to (&s=N, covered by Twilio's signature). A second request for a step the call already took gets the first
answer's TwiML again: the caller's "yes" is never applied to the next question, and a receipt is never saved twice.
"""
import threading
import time
import xml.etree.ElementTree as ET
from urllib.parse import urlencode

from app import main, metrics, phone
from app.dialogue import Call

from test_phone import (REC_URL, SID, TOKEN, Phone, line, phone_receipt, sid, signed, spoken,  # noqa: F401
                        start_date, twiml)


def _dups() -> float:
    return metrics.DUPLICATES.get(kind="phone_webhook")


def _xml(root) -> str:
    return ET.tostring(root, encoding="unicode")


def test_every_gather_carries_its_step(line):
    p = Phone(line, 301)
    p.ring()
    assert p.action().endswith("&s=0")
    p.say("हाँ")
    assert p.action().endswith("&s=1") and p.call.phone_step == 1
    p.say("मेरा नाम रमेश है")
    assert p.action().endswith("&s=2")


def test_a_repeated_answer_is_not_applied_to_the_next_question(line):
    p = Phone(line, 302)
    p.ring()
    url = p.action()
    first = p.say("हाँ")  # consent
    state, pending, said = p.call.state, p.call.pending, len(p.call.transcript)
    assert p.call.consent and state == "REQUEST"
    seen = _dups()
    again = twiml(signed(line, url, p.base(SpeechResult="हाँ", Confidence="0.92")))  # the same webhook again
    assert _xml(again) == _xml(first)  # the same answer, word for word
    assert _dups() == seen + 1  # counted on /metrics (kkr_duplicates_suppressed_total{kind="phone_webhook"})
    assert (p.call.state, p.call.pending, len(p.call.transcript)) == (state, pending, said)  # nothing ran twice
    assert len(line.rest) == 1  # the recording was started once


def test_a_repeated_yes_to_the_read_back_saves_one_receipt(line):
    p = Phone(line, 303)
    p.ring()
    p.press("1")
    d, req = start_date()
    p.say(req)
    p.say("रामपुर")
    assert p.call.state == "READBACK"
    url = p.action()
    before = len(main.store.list_requests())
    first = p.press("1")
    after_first = len(main.store.list_requests())
    assert after_first == before + 1
    again = twiml(signed(line, url, p.base(Digits="1")))
    assert _xml(again) == _xml(first)
    assert len(main.store.list_requests()) == after_first  # still one receipt for this call


def test_a_repeat_while_the_first_request_is_still_working_waits_for_its_answer(line):
    p = Phone(line, 304)
    p.ring()
    url, call = p.action(), p.call
    claimed, fresh = main._phone_claim(call, 0)  # the first request has taken step 0 and is still working on it
    assert fresh and claimed.idem_resp is None

    def first_request_finishes():
        time.sleep(0.4)
        claimed.idem_resp = {"twiml": "<Response><Say>first answer</Say></Response>"}
        main._calls.save(claimed)

    threading.Thread(target=first_request_finishes, daemon=True).start()
    t = time.monotonic()
    again = twiml(signed(line, url, p.base(SpeechResult="हाँ")))
    assert spoken(again) == "first answer" and time.monotonic() - t >= 0.3
    assert not p.call.consent  # the repeat itself ran nothing


def test_a_repeat_whose_first_answer_never_comes_asks_the_question_again(line, monkeypatch):
    monkeypatch.setattr(main, "PHONE_REPEAT_WAIT", 0.3)
    p = Phone(line, 305)
    p.ring()
    url, call = p.action(), p.call
    main._phone_claim(call, 0)  # taken by a request whose instance then stopped
    again = twiml(signed(line, url, p.base(SpeechResult="हाँ")))
    assert again.find("Gather") is not None and "रिकॉर्ड" in spoken(again)  # the consent question again
    assert not p.call.consent and not p.call.ended


def test_the_first_webhook_twice_makes_one_call(line):
    p = Phone(line, 306)
    first = p.ring()
    cid = main._phone_sids[p.sid]
    n = len(main._calls)
    second = twiml(signed(line, "/phone/voice", p.base(CallStatus="ringing")))
    assert _xml(second) == _xml(first)
    assert main._phone_sids[p.sid] == cid and len(main._calls) == n


def test_a_new_call_reusing_an_old_call_id_after_it_moved_on_is_a_new_call(line):
    """Only a repeat before any answer counts as the same first webhook (made-up test ids get reused)."""
    p = Phone(line, 307)
    p.ring()
    p.say("हाँ")
    old = main._phone_sids[p.sid]
    q = Phone(line, 307)
    q.ring()
    assert main._phone_sids[q.sid] != old and q.call.state != "REQUEST"


def test_a_status_webhook_twice_hangs_up_once(line, monkeypatch):
    p = Phone(line, 308)
    p.ring()
    p.say("हाँ")
    hung = []
    real = Call.hangup

    def counting(self):
        hung.append(self.id)
        return real(self)

    monkeypatch.setattr(Call, "hangup", counting)
    params = p.base(CallStatus="completed", CallDuration="40")
    assert signed(line, "/phone/status", params).status_code == 204
    assert signed(line, "/phone/status", params).status_code == 204
    assert hung == [p.call.id] and p.call.ended


def test_a_recording_webhook_twice_keeps_one_copy(line, monkeypatch):
    fetched = []
    monkeypatch.setattr(phone, "fetch_recording", lambda url, ext="wav", *a: fetched.append((url, ext)) or b"ID3-fake")
    rec = phone_receipt(line, 309)
    call_id = main._phone_sids[sid(309)]
    params = {"AccountSid": SID, "CallSid": sid(309), "RecordingSid": "RE" + "b" * 32, "RecordingUrl": REC_URL,
              "RecordingStatus": "completed", "RecordingDuration": "75", "RecordingChannels": "1"}
    assert signed(line, f"/phone/recording?c={call_id}", params).status_code == 204
    assert signed(line, f"/phone/recording?c={call_id}", params).status_code == 204
    assert fetched == [(REC_URL, "mp3")]
    assert len(main.store.get_request(rec["id"])["audio"]) == 1


def test_the_step_tag_is_covered_by_twilios_signature(line):
    """Twilio signs the whole address the app gave it, step tag included: a changed step is a forged webhook."""
    p = Phone(line, 310)
    p.ring()
    url = p.action()
    pairs = list(p.base(SpeechResult="हाँ").items())
    headers = {"Content-Type": "application/x-www-form-urlencoded",
               "X-Twilio-Signature": phone.signature(TOKEN, url, pairs)}
    r = line.post(url.replace("&s=0", "&s=7"), content=urlencode(pairs), headers=headers)
    assert r.status_code == 403 and not p.call.consent and p.call.phone_step == 0
    assert twiml(line.post(url, content=urlencode(pairs), headers=headers)).find("Gather") is not None
    assert p.call.consent and p.call.phone_step == 1
