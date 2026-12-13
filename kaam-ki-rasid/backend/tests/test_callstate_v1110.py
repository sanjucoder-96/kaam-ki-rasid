"""v1.11.0: live call state. Calls are never evicted while talking, survive an app restart and are shared by app
instances when kept in Redis (CALL_STATE=redis), with one turn at a time per call across instances. Redis here is
fakeredis (the same commands, in memory); a dead port stands in for a Redis outage. The whole suite also passes with
CALL_STATE=redis against a real Redis server (see docs/TESTING.md)."""
import os
import tempfile
import threading
import time
from datetime import timedelta

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))
os.environ.pop("SARVAM_API_KEY", None)
os.environ.pop("LLM_API_KEY", None)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import callstate, main, metrics, rules  # noqa: E402
from app.dialogue import Call  # noqa: E402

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


def make_services(origin, as_of):
    return main.services(origin, as_of)


def redis_calls(server=None, **kw):
    return callstate.RedisCalls(fakeredis.FakeRedis(server=server or fakeredis.FakeServer()), make_services, **kw)


def dead_client():
    return redis.Redis.from_url("redis://127.0.0.1:1/0", socket_connect_timeout=0.3, socket_timeout=0.3)


def turn(reg, cid, text):
    with reg.lock(cid):
        call = reg.get(cid)
        return call, call.turn(text)


# ------------------------------------------------------------------ the stored form
def test_every_field_round_trips_through_json():
    call = Call(main.services("https://kkr.example.org"), lang="od", caller_id="98xxxx0001")
    call.start()
    call.turn("हाँ")
    call.pause = {"from": main.now().date(), "to": main.now().date() + timedelta(days=20), "name": "Rabi"}
    call.transcript.append({"who": "caller", "text": "x", "at": main.now()})
    text = callstate.dump(call, 7)
    back, version = callstate.load(text, make_services)
    assert version == 7
    for name in callstate.FIELDS:
        assert getattr(back, name) == getattr(call, name), name
    assert back.svc.origin == "https://kkr.example.org"


def test_demo_date_comes_back_with_the_call():
    as_of = main.now().date() + timedelta(days=30)
    call = Call(main.services("", as_of), kind="request")
    back, _ = callstate.load(callstate.dump(call, 1), make_services)
    assert back.svc.demo_date == as_of and back.svc.now().date() == as_of


# ------------------------------------------------------------------ never evicted while talking
def test_a_full_table_refuses_new_calls_instead_of_dropping_one():
    reg = callstate.MemoryCalls(max_calls=3)
    calls = [reg.add(Call(main.services())) for _ in range(3)]
    before = metrics.CALLS_REFUSED.get(reason="table_full")
    with pytest.raises(callstate.Busy):
        reg.add(Call(main.services()))
    assert all(reg.get(c.id) is c for c in calls)                   # nobody was pushed out
    assert metrics.CALLS_REFUSED.get(reason="table_full") == before + 1
    calls[0].ended = True
    reg.prune(now=time.time() + reg.ended_ttl + 1)                   # an ended call leaves after its grace time
    assert reg.get(calls[0].id) is None
    reg.add(Call(main.services()))                                   # ... which makes room


def test_idle_and_ended_calls_expire_on_their_own_clocks():
    reg = callstate.MemoryCalls(call_ttl=100, ended_ttl=10)
    talking, done = reg.add(Call(main.services())), reg.add(Call(main.services()))
    done.ended = True
    t = time.time()
    reg.prune(now=t + 50)
    assert reg.get(talking.id) is talking and reg.get(done.id) is None
    reg.prune(now=t + 101)
    assert reg.get(talking.id) is None


def test_the_api_answers_busy_with_retry_after(monkeypatch):
    monkeypatch.setattr(main, "_calls", callstate.MemoryCalls(max_calls=1))
    with TestClient(main.app) as c:
        assert c.post("/api/calls", json={"lang": "hi"}).status_code == 200
        r = c.post("/api/calls", json={"lang": "hi"})
        assert r.status_code == 503 and r.headers["retry-after"] == "2" and r.json()["error"] == "busy"


# ------------------------------------------------------------------ Redis: shared by instances, survives restarts
def test_two_instances_share_one_call():
    server = fakeredis.FakeServer()
    a, b = redis_calls(server), redis_calls(server)
    call = Call(main.services())
    call.start()
    a.add(call)
    turn(a, call.id, "हाँ")                          # instance A takes the consent
    on_b, _ = turn(b, call.id, request_text())       # instance B takes the next answer
    assert on_b is not call and on_b.consent and on_b.state == "ASK" and on_b.pending == "village"
    on_a = a.get(call.id)                            # A sees B's turn (newer version), not its own stale copy
    assert on_a.pending == "village" and on_a.f["job_card"] == on_b.f["job_card"]


def test_a_call_carries_on_after_a_restart_and_makes_its_receipt():
    server = fakeredis.FakeServer()
    before = redis_calls(server)
    call = Call(main.services())
    call.start()
    before.add(call)
    turn(before, call.id, "हाँ")
    turn(before, call.id, request_text())
    del before                                       # the app restarts: nothing of it is left in memory
    after = redis_calls(server)
    loads = metrics.CALL_LOADS.get()
    c2, r = turn(after, call.id, "रामपुर")
    assert metrics.CALL_LOADS.get() == loads + 1 and r["state"] == "READBACK"
    c2, r = turn(after, call.id, "हाँ")
    if r["state"] == "PAUSE_OFFER":
        c2, r = turn(after, call.id, "हाँ")
    assert r["state"] == "SHARE" and c2.request_id
    rec = main.store.get_request(c2.request_id)
    assert rec["village"] == "रामपुर" and rec["job_card"].startswith("BH-05-002-014-001")


def test_the_api_survives_a_restart_mid_call(monkeypatch):
    server = fakeredis.FakeServer()
    monkeypatch.setattr(main, "_calls", redis_calls(server))
    with TestClient(main.app) as c:
        cid = c.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
        t = lambda text: c.post(f"/api/calls/{cid}/turn", json={"transcript": text})
        assert t("हाँ").status_code == 200
        assert t(request_text()).json()["focus"] == "village"
        monkeypatch.setattr(main, "_calls", redis_calls(server))    # restart: a fresh, empty process
        r = t("रामपुर")
        assert r.status_code == 200 and r.json()["state"] == "READBACK"
        r = t("हाँ").json()
        if r["state"] == "PAUSE_OFFER":
            r = t("हाँ").json()
        assert r["state"] == "SHARE" and r["receipt"]["id"].startswith("KKR-")


def test_ended_calls_expire_from_redis():
    r = fakeredis.FakeRedis()
    reg = callstate.RedisCalls(r, make_services, call_ttl=7200, ended_ttl=60)
    call = reg.add(Call(main.services()))
    assert 7000 < r.ttl(f"kkr:call:{call.id}") <= 7200
    call.ended = True
    reg.save(call)
    assert 0 < r.ttl(f"kkr:call:{call.id}") <= 60


# ------------------------------------------------------------------ one turn at a time, across instances
def test_a_call_locked_on_one_instance_waits_on_another(monkeypatch):
    monkeypatch.setattr(callstate, "LOCK_WAIT", 0.3)
    server = fakeredis.FakeServer()
    a, b = redis_calls(server), redis_calls(server)
    call = a.add(Call(main.services()))
    with a.lock(call.id):
        t0 = time.monotonic()
        with pytest.raises(callstate.Busy):
            with b.lock(call.id):
                pass
        assert time.monotonic() - t0 >= 0.25
    with b.lock(call.id):                          # free again once A is done
        pass


def test_a_lock_is_released_only_by_its_owner():
    server = fakeredis.FakeServer()
    a = redis_calls(server)
    r = fakeredis.FakeRedis(server=server)
    call = a.add(Call(main.services()))
    key = f"kkr:call:lock:{call.id}"
    with a.lock(call.id):
        r.set(key, "someone-else", px=30000)         # A's lock expired and another instance took it
    assert r.get(key) == b"someone-else"             # A's release left the other instance's lock alone


def test_concurrent_turns_on_one_call_run_one_at_a_time():
    reg = redis_calls()
    call = reg.add(Call(main.services()))
    inside, peak, lock = [0], [0], threading.Lock()

    def work():
        with reg.lock(call.id):
            with lock:
                inside[0] += 1
                peak[0] = max(peak[0], inside[0])
            time.sleep(0.01)
            with lock:
                inside[0] -= 1
    threads = [threading.Thread(target=work) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(10)
    assert peak[0] == 1


# ------------------------------------------------------------------ Redis trouble never ends a call
def test_redis_outage_keeps_serving_this_instances_calls_and_writes_back_later():
    good = fakeredis.FakeRedis()
    reg = callstate.RedisCalls(good, make_services)
    call = Call(main.services())
    call.start()
    reg.add(call)
    reg.r = dead_client()                            # Redis goes away mid-call
    before = metrics.FALLBACKS.get(dependency="redis", reason="call_state")
    c, r = turn(reg, call.id, "हाँ")
    assert c is call and r["state"] == "REQUEST"     # the caller noticed nothing
    assert metrics.FALLBACKS.get(dependency="redis", reason="call_state") > before
    assert call.id in reg._dirty
    reg.r = good                                     # Redis is back
    assert reg.flush_dirty() == 1 and not reg._dirty
    fresh = callstate.RedisCalls(good, make_services).get(call.id)
    assert fresh.consent and fresh.state == "REQUEST"


def test_a_call_lost_by_redis_is_written_back_not_dropped():
    r = fakeredis.FakeRedis()
    reg = callstate.RedisCalls(r, make_services)
    call = Call(main.services())
    call.start()
    reg.add(call)
    r.flushall()                                     # e.g. Redis restarted without persistence
    assert reg.get(call.id) is call
    assert r.exists(f"kkr:call:{call.id}")


def test_phone_side_tables_are_shared_too():
    server = fakeredis.FakeServer()
    a = callstate.SharedMap(fakeredis.FakeRedis(server=server), "kkr:phonemeta:")
    b = callstate.SharedMap(fakeredis.FakeRedis(server=server), "kkr:phonemeta:")
    a["c1"] = {"hops": 1, "started": 5.0}
    a["c1"]["hops"] = 2
    a.save("c1")
    assert b["c1"] == {"hops": 2, "started": 5.0}
    assert b.get("missing") is None and "missing" not in b


# ------------------------------------------------------------------ v1.12.0: outages answer "try again", never "gone"
def test_redis_outage_on_a_call_this_instance_never_served_answers_busy_not_missing():
    server = fakeredis.FakeServer()
    a = callstate.RedisCalls(fakeredis.FakeRedis(server=server), make_services)
    call = Call(main.services())
    call.start()
    a.add(call)
    b = callstate.RedisCalls(dead_client(), make_services)   # another instance, while Redis is away
    with pytest.raises(callstate.Busy):
        b.get(call.id)                                       # 503 + Retry-After, not 404 "call not found"
    assert call.id not in b                                  # (membership stays a plain yes/no)
    b.r = fakeredis.FakeRedis(server=server)                 # Redis is back: the retry finds the call
    assert b.get(call.id).id == call.id


def test_the_api_answers_503_when_redis_is_away_and_the_call_lives_elsewhere(monkeypatch):
    server = fakeredis.FakeServer()
    reg = callstate.RedisCalls(fakeredis.FakeRedis(server=server), make_services)
    monkeypatch.setattr(main, "_calls", reg)
    with TestClient(main.app) as c:
        cid = c.post("/api/calls", json={"kind": "request", "lang": "hi"}).json()["call_id"]
        monkeypatch.setattr(main, "_calls", callstate.RedisCalls(dead_client(), make_services))  # another instance
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"})
        assert r.status_code == 503 and r.headers["retry-after"] == "2"
        monkeypatch.setattr(main, "_calls", reg)
        assert c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"}).json()["state"] == "REQUEST"


def test_calls_saved_during_an_outage_are_written_back_without_waiting_for_a_turn():
    good = fakeredis.FakeRedis()
    reg = callstate.RedisCalls(good, make_services)
    call = Call(main.services())
    call.start()
    reg.add(call)
    reg.r = dead_client()
    turn(reg, call.id, "हाँ")                                # saved only here while Redis is away
    assert call.id in reg._dirty
    reg.r = good
    reg.start_flusher(interval=0.05)
    try:
        end = time.time() + 3
        while reg._dirty and time.time() < end:
            time.sleep(0.02)
        assert not reg._dirty                                # written back by the flusher, no request needed
        assert callstate.RedisCalls(good, make_services).get(call.id).consent
    finally:
        reg.stop_flusher()


def test_the_flusher_leaves_a_call_alone_while_its_turn_is_running():
    good = fakeredis.FakeRedis()
    reg = callstate.RedisCalls(good, make_services)
    call = Call(main.services())
    call.start()
    reg.add(call)
    reg._dirty.add(call.id)
    with reg._local_lock(call.id):
        assert reg.flush_dirty() == 0 and call.id in reg._dirty  # mid-turn: its lock saves it at the end
    assert reg.flush_dirty() == 1 and not reg._dirty


# ------------------------------------------------------------------ v1.12.0: what else instances must share
def test_any_instance_voices_a_line_another_instance_said(monkeypatch):
    from app import speech

    async def synthesize(text, lang, timeout=None):
        return b"RIFF-fake-wav"

    monkeypatch.setattr(speech, "enabled", lambda: True)
    monkeypatch.setattr(speech, "synthesize", synthesize)
    server = fakeredis.FakeServer()
    monkeypatch.setattr(main, "_calls", callstate.RedisCalls(fakeredis.FakeRedis(server=server), make_services))
    with TestClient(main.app) as c:
        line = c.post("/api/calls", json={"lang": "hi"}).json()["agent"][0]
        main._spoken.clear()             # the TTS request reaches another instance, which never said this line
        main._tts_cache.clear()
        ok = c.post("/api/tts", json={"text": line["speak"], "lang": line["lang"]})
        assert ok.status_code == 200 and ok.content == b"RIFF-fake-wav"
        other = c.post("/api/tts", json={"text": "कुछ भी बोलो, मुफ़्त में", "lang": "hi"})
        assert other.status_code == 403  # still only the agent's own lines, on every instance


def test_trial_console_tickets_hold_on_every_instance():
    t = main._trial_ticket("/phone/turn", "abc123def456", "CA" + "1" * 32)
    assert t == main._trial_ticket("/phone/turn", "abc123def456", "CA" + "1" * 32)  # no per-process random key
    assert t != main._trial_ticket("/phone/lang", "abc123def456", "CA" + "1" * 32)


# ------------------------------------------------------------------ v1.12.0: finished calls make room
def test_a_table_full_of_finished_calls_makes_room_for_new_ones():
    """Found by the 1,000-session soak test: 1.11.0 kept ended calls their full 30 minutes, so under sustained load
    the table filled with finished calls and refused every new one ("start call: HTTP 503")."""
    reg = callstate.MemoryCalls(max_calls=3)
    done = [reg.add(Call(main.services())) for _ in range(3)]
    for c in done:
        c.ended = True
    new = reg.add(Call(main.services()))                       # no Busy: a finished call made room
    assert reg.get(new.id) is new and reg.get(done[0].id) is None and len(reg) == 3


def test_ended_calls_make_room_but_a_call_in_progress_never_does():
    reg = callstate.MemoryCalls(max_calls=3)
    a, b, c = (reg.add(Call(main.services())) for _ in range(3))
    b.ended = True
    reg.add(Call(main.services()))
    assert reg.get(a.id) is a and reg.get(c.id) is c and reg.get(b.id) is None
    with pytest.raises(callstate.Busy):                        # now three live calls: the next one waits
        reg.add(Call(main.services()))


def test_with_redis_the_instance_copy_is_a_cache_that_never_refuses_while_redis_has_the_calls():
    r = fakeredis.FakeRedis()
    reg = callstate.RedisCalls(r, make_services, max_calls=3)
    first = [reg.add(Call(main.services())) for _ in range(3)]
    extra = reg.add(Call(main.services()))                     # live calls all, still room: they are safe in Redis
    assert len(reg) == 3 and reg.get(extra.id) is extra
    back = reg.get(first[0].id)                                # the one that left the cache is loaded again
    assert back is not None and back.id == first[0].id


def test_with_redis_away_unsaved_calls_are_never_dropped_from_the_cache():
    reg = callstate.RedisCalls(fakeredis.FakeRedis(), make_services, max_calls=2)
    reg.r = dead_client()
    kept = [reg.add(Call(main.services())) for _ in range(2)]  # written nowhere else: they must stay here
    with pytest.raises(callstate.Busy):
        reg.add(Call(main.services()))
    assert all(reg.get(c.id) is c for c in kept)
