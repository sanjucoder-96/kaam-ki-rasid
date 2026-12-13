"""v1.14.0: never answer a call from an older copy. Found by tools/chaos_test.py (redis_outage_3): with Redis away
and a call's turns spread over three instances, an instance holding an older copy answered a turn from it and the call
went back a question (9 of 714 calls failed). Every call response now carries `seq`, the call screen sends back the
last one it saw, and an instance serving its own copy while Redis is away answers 503 "try again" when that copy is
older. The phone line does the same with the step in each webhook (&s=) and holds the line instead. v1.15.0: also for
a few seconds just after Redis returns (an older copy loaded from Redis while the newest is being written back).
Redis is fakeredis here; a dead port stands in for an outage."""
import os
import tempfile
from datetime import timedelta

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))
os.environ.pop("SARVAM_API_KEY", None)
os.environ.pop("LLM_API_KEY", None)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import callstate, main, metrics, rules  # noqa: E402

fakeredis = pytest.importorskip("fakeredis")
redis = pytest.importorskip("redis")

REQ = ("मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 / 245 है। मुझे और मेरी पत्नी सुनीता को {d} से "
       "14 दिन काम चाहिए।")
HI_MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]


def request_text() -> str:
    d = main.now().date() + timedelta(days=2)
    while rules.pause_window("Bihar", d, rules.DEFAULT_SETTINGS):
        d += timedelta(days=1)
    return REQ.format(d=f"{d.day} {HI_MONTHS[d.month - 1]}")


def dead_client():
    return redis.Redis.from_url("redis://127.0.0.1:1/0", socket_connect_timeout=0.3, socket_timeout=0.3)


def instance(server):
    return callstate.RedisCalls(fakeredis.FakeRedis(server=server), lambda o, a: main.services(o, a))


def test_every_call_response_carries_a_growing_seq():
    with TestClient(main.app) as c:
        start = c.post("/api/calls", json={"lang": "hi"}).json()
        cid, seq = start["call_id"], start["seq"]
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ", "seq": seq}).json()
        assert r["seq"] == seq + 1 and r["state"] == "REQUEST"
        r2 = c.post(f"/api/calls/{cid}/turn", json={"transcript": request_text(), "seq": r["seq"]}).json()
        assert r2["seq"] == seq + 2


def test_redis_away_the_instance_with_an_older_copy_says_try_again(monkeypatch):
    server = fakeredis.FakeServer()
    a, b = instance(server), instance(server)
    with TestClient(main.app) as c:
        monkeypatch.setattr(main, "_calls", a)
        start = c.post("/api/calls", json={"lang": "hi"}).json()
        cid = start["call_id"]
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ", "seq": start["seq"]}).json()   # on A
        monkeypatch.setattr(main, "_calls", b)
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": request_text(), "seq": r["seq"]}).json()  # on B
        assert r["focus"] == "village"
        newest = r["seq"]
        a.r, b.r = dead_client(), dead_client()                       # Redis goes away
        monkeypatch.setattr(main, "_calls", a)                        # A still holds the copy from before B's turn
        before = metrics.CALLS_REFUSED.get(reason="stale_copy")
        old = a.get(cid)
        state_before = (old.state, old.pending, dict(old.f), old.seq)
        stale = c.post(f"/api/calls/{cid}/turn", json={"transcript": "रामपुर", "seq": newest})
        assert stale.status_code == 503 and stale.headers.get("Retry-After")
        assert metrics.CALLS_REFUSED.get(reason="stale_copy") == before + 1
        assert (old.state, old.pending, dict(old.f), old.seq) == state_before      # nothing answered from it
        monkeypatch.setattr(main, "_calls", b)                        # the retry reaches B, which has the newest copy
        ok = c.post(f"/api/calls/{cid}/turn", json={"transcript": "रामपुर", "seq": newest})
        assert ok.status_code == 200 and ok.json()["state"] in ("READBACK", "PAUSE_OFFER")
        b.r = fakeredis.FakeRedis(server=server)                      # Redis back: B writes its copy back ...
        assert b.flush_dirty() == 1
        a.r = fakeredis.FakeRedis(server=server)                      # ... and A now loads the newest one
        assert a.get(cid).seq == ok.json()["seq"] and not a.serving_own_copy(cid)


def test_in_the_in_process_store_a_seq_ahead_is_still_served(monkeypatch):
    # The in-process store is the only copy there is: refusing would block the caller for good.
    with TestClient(main.app) as c:
        monkeypatch.setattr(main, "_calls", callstate.MemoryCalls())
        start = c.post("/api/calls", json={"lang": "hi"}).json()
        r = c.post(f"/api/calls/{start['call_id']}/turn", json={"transcript": "हाँ", "seq": start["seq"] + 5})
        assert r.status_code == 200 and r.json()["state"] == "REQUEST"


def test_just_after_redis_returns_an_older_shared_copy_waits_for_the_newest(monkeypatch):
    """v1.15.0, found by tools/chaos_test.py (redis_outage_3, 2 of 711 calls on 1.14.0): A served a turn while Redis
    was away from A; before A's flusher wrote that turn back, B loaded the older copy from Redis and answered from it
    (the consent question came back). Now B says "try again" until the newest copy arrives."""
    server = fakeredis.FakeServer()
    a, b = instance(server), instance(server)
    with TestClient(main.app) as c:
        monkeypatch.setattr(main, "_calls", a)
        start = c.post("/api/calls", json={"lang": "hi"}).json()
        cid = start["call_id"]
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ", "seq": start["seq"]}).json()
        a.r = dead_client()                                           # Redis away, seen by A
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": request_text(), "seq": r["seq"]}).json()
        assert r["focus"] == "village" and a.serving_own_copy(cid)    # answered from A's own copy, not written back
        newest = r["seq"]
        monkeypatch.setattr(main, "_calls", b)                        # Redis back; the next turn reaches B first
        before = metrics.CALLS_REFUSED.get(reason="stale_copy")
        early = c.post(f"/api/calls/{cid}/turn", json={"transcript": "रामपुर", "seq": newest})
        assert early.status_code == 503 and early.headers.get("Retry-After")
        assert metrics.CALLS_REFUSED.get(reason="stale_copy") == before + 1
        a.r = fakeredis.FakeRedis(server=server)                      # A's flusher writes its copy back
        assert a.flush_dirty() == 1
        ok = c.post(f"/api/calls/{cid}/turn", json={"transcript": "रामपुर", "seq": newest})
        assert ok.status_code == 200 and ok.json()["state"] in ("READBACK", "PAUSE_OFFER")
        assert ok.json()["seq"] == newest + 1


def test_a_new_call_stored_in_redis_has_the_seq_its_screen_got(monkeypatch):
    """v1.15.0, found by the redis_outage_3 re-run of the first 1.15.0 build: the start response's seq was counted
    after the call was stored, so another instance loaded a copy one behind the screen and, with the wait above,
    said "try again" to every first turn that reached it (14 calls failed). The copy is now stored after the count."""
    server = fakeredis.FakeServer()
    a, b = instance(server), instance(server)
    with TestClient(main.app) as c:
        monkeypatch.setattr(main, "_calls", a)
        start = c.post("/api/calls", json={"lang": "hi"}).json()
        monkeypatch.setattr(main, "_calls", b)                        # the first turn reaches another instance
        r = c.post(f"/api/calls/{start['call_id']}/turn", json={"transcript": "हाँ", "seq": start["seq"]})
        assert r.status_code == 200 and r.json()["state"] == "REQUEST" and r.json()["seq"] == start["seq"] + 1


def test_an_older_shared_copy_is_used_after_the_wait_so_no_call_is_stuck(monkeypatch):
    # The instance with the newest copy may have died before writing it back: after STALE_COPY_WAIT_SECONDS the copy
    # in Redis answers (the caller is asked a question again) rather than "try again" for ever.
    server = fakeredis.FakeServer()
    b = instance(server)
    with TestClient(main.app) as c:
        monkeypatch.setattr(main, "_calls", b)
        start = c.post("/api/calls", json={"lang": "hi"}).json()
        cid = start["call_id"]
        first = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ", "seq": start["seq"] + 5})
        assert first.status_code == 503
        monkeypatch.setattr(main.config, "STALE_COPY_WAIT_SECONDS", 0)
        later = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ", "seq": start["seq"] + 5})
        assert later.status_code == 200 and later.json()["state"] == "REQUEST"
        assert cid not in main._stale_since


def test_a_turn_without_seq_works_as_before():
    with TestClient(main.app) as c:
        cid = c.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
        assert c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"}).json()["state"] == "REQUEST"


# ------------------------------------------------------------------ the phone line: the step in each webhook
from test_phone import Phone, line, signed, twiml  # noqa: E402, F401


def test_a_webhook_a_step_ahead_of_an_older_copy_holds_the_line(line, monkeypatch):
    import re
    import xml.etree.ElementTree as ET

    p = Phone(line, 311)
    p.ring()
    p.say("हाँ")
    url = p.action()
    assert re.search(r"&s=1\b", url)
    ahead = re.sub(r"&s=1\b", "&s=3", url)            # Twilio is at step 3 on another instance; this copy is at 1
    monkeypatch.setattr(main._calls, "serving_own_copy", lambda cid: True)
    before = (p.call.state, p.call.phone_step, len(p.call.transcript))
    out = ET.tostring(twiml(signed(line, ahead, p.base(SpeechResult="मेरा नाम रमेश है", Confidence="0.9"))),
                      encoding="unicode")
    assert "<Pause" in out and "<Redirect" in out      # hold a second, then Twilio asks again
    assert (p.call.state, p.call.phone_step, len(p.call.transcript)) == before
