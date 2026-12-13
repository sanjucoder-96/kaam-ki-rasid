"""v1.10.0: the optional scale-out pieces. Sign-in state in memory or Redis (shared lockout, sign-out revocation,
Redis outage falls back to memory) and background jobs on an RQ worker or a thread (Redis outage falls back to a
thread). Redis here is fakeredis, the same commands in memory; a dead port stands in for a Redis outage."""
import os
import tempfile
import time

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))
os.environ.pop("SARVAM_API_KEY", None)
os.environ.pop("LLM_API_KEY", None)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import authstate, config, main, metrics, tasks  # noqa: E402

fakeredis = pytest.importorskip("fakeredis")
redis = pytest.importorskip("redis")
rq = pytest.importorskip("rq")

DEAD_REDIS = "redis://127.0.0.1:1/0"  # nothing listens on port 1: every command fails like an outage


def dead_client():
    return redis.Redis.from_url(DEAD_REDIS, socket_connect_timeout=0.5, socket_timeout=0.5)


# ------------------------------------------------------------------ sign-in state: one contract, two stores
@pytest.fixture(params=["memory", "redis"])
def state(request):
    if request.param == "memory":
        return authstate.MemoryAuthState()
    return authstate.RedisAuthState(fakeredis.FakeRedis())


def test_wrong_pins_are_counted_and_cleared(state):
    assert state.failures("10.0.0.1") == 0
    for _ in range(authstate.MAX_FAILED):
        state.add_failure("10.0.0.1")
    assert state.failures("10.0.0.1") == authstate.MAX_FAILED
    assert state.failures("10.0.0.2") == 0           # per address
    state.clear_failures("10.0.0.1")
    assert state.failures("10.0.0.1") == 0


def test_a_revoked_session_stays_revoked_until_it_expires(state):
    assert not state.revoked("sig-a")
    state.revoke("sig-a", 60)
    assert state.revoked("sig-a") and not state.revoked("sig-b")
    state.clear()
    assert not state.revoked("sig-a")


def test_redis_counter_expires_with_the_window():
    r = fakeredis.FakeRedis()
    s = authstate.RedisAuthState(r)
    s.add_failure("10.0.0.9")
    s.add_failure("10.0.0.9")
    ttl = r.ttl("kkr:auth:failed:10.0.0.9")
    assert 0 < ttl <= authstate.WINDOW                 # the second wrong PIN did not restart the window
    assert 0 < r.ttl("kkr:auth:failed:10.0.0.9") <= authstate.WINDOW


def test_two_instances_share_one_lockout_and_one_sign_out():
    server = fakeredis.FakeServer()
    a = authstate.RedisAuthState(fakeredis.FakeRedis(server=server))
    b = authstate.RedisAuthState(fakeredis.FakeRedis(server=server))
    for _ in range(3):
        a.add_failure("10.0.0.3")
    for _ in range(2):
        b.add_failure("10.0.0.3")
    assert a.failures("10.0.0.3") == b.failures("10.0.0.3") == 5   # an attacker can't spread tries over instances
    a.revoke("sig-x", 60)
    assert b.revoked("sig-x")                                       # signed out on A = signed out on B


def test_redis_outage_falls_back_to_memory_and_never_raises():
    s = authstate.RedisAuthState(dead_client())
    before = metrics.FALLBACKS.get(dependency="redis", reason="auth_state")
    for _ in range(authstate.MAX_FAILED):
        s.add_failure("10.0.0.4")
    assert s.failures("10.0.0.4") == authstate.MAX_FAILED   # the lockout still holds on this instance
    s.revoke("sig-y", 60)
    assert s.revoked("sig-y")
    s.clear_failures("10.0.0.4")
    assert s.failures("10.0.0.4") == 0
    assert metrics.FALLBACKS.get(dependency="redis", reason="auth_state") > before


def test_make_picks_the_store_from_redis_url(monkeypatch):
    monkeypatch.setattr(config, "REDIS_URL", "")
    assert isinstance(authstate.make(), authstate.MemoryAuthState)
    monkeypatch.setattr(config, "REDIS_URL", DEAD_REDIS)
    assert isinstance(authstate.make(), authstate.RedisAuthState)   # no connection is made until it is used


# ------------------------------------------------------------------ the API: lockout and sign-out revocation
@pytest.fixture(params=["memory", "redis"])
def pin(request, monkeypatch):
    store = authstate.MemoryAuthState() if request.param == "memory" else \
        authstate.RedisAuthState(fakeredis.FakeRedis())
    monkeypatch.setattr(main, "_failed", store)
    monkeypatch.setattr(config, "HELPER_PIN", "2468")
    return "2468"


def test_sixth_wrong_pin_is_locked_out(pin):
    with TestClient(main.app) as c:
        for _ in range(authstate.MAX_FAILED):
            assert c.post("/api/login", json={"pin": "0000"}).status_code == 401
        assert c.post("/api/login", json={"pin": pin}).status_code == 429   # even the right PIN, for 5 minutes


def test_sign_out_kills_a_copied_cookie(pin):
    with TestClient(main.app) as c:
        r = c.post("/api/login", json={"pin": pin})
        token = r.cookies[main.AUTH_COOKIE]
    copied = {"Cookie": f"{main.AUTH_COOKIE}={token}"}
    with TestClient(main.app) as other:
        assert other.get("/api/requests", headers=copied).status_code == 200
        assert other.post("/api/logout", headers=copied).status_code == 200
        assert other.get("/api/requests", headers=copied).status_code == 401   # the copy is dead too
    with TestClient(main.app) as c:                                            # a fresh sign-in still works
        assert c.post("/api/login", json={"pin": pin}).status_code == 200


def test_sign_in_survives_a_redis_outage(monkeypatch):
    monkeypatch.setattr(main, "_failed", authstate.RedisAuthState(dead_client()))
    monkeypatch.setattr(config, "HELPER_PIN", "2468")
    with TestClient(main.app) as c:
        assert c.post("/api/login", json={"pin": "0000"}).status_code == 401
        r = c.post("/api/login", json={"pin": "2468"})
        assert r.status_code == 200
        assert c.get("/api/requests").status_code == 200


# ------------------------------------------------------------------ background jobs
@pytest.fixture
def clean_queue(monkeypatch):
    monkeypatch.setattr(tasks, "_queue", None)
    yield
    tasks._queue = None


def test_default_runs_jobs_on_a_thread(clean_queue, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "BACKGROUND_JOBS", "thread")
    target = tmp_path / "made-by-thread"
    assert tasks.submit(os.makedirs, str(target)) == "thread"
    for _ in range(50):
        if target.exists():
            break
        time.sleep(0.02)
    assert target.exists()


def test_rq_mode_puts_jobs_on_the_worker_queue(clean_queue, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "REDIS_URL", "redis://fake")
    monkeypatch.setattr(config, "BACKGROUND_JOBS", "rq")
    q = rq.Queue(tasks.QUEUE_NAME, connection=fakeredis.FakeRedis(), is_async=False)  # runs each job at once
    monkeypatch.setattr(tasks, "_queue", q)
    target = tmp_path / "made-by-worker"
    before = metrics.JOBS.get(job="makedirs", ran_on="rq")
    assert tasks.submit(os.makedirs, str(target)) == "rq"
    assert target.exists()
    assert metrics.JOBS.get(job="makedirs", ran_on="rq") == before + 1


def test_rq_mode_with_redis_down_still_runs_the_job(clean_queue, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "REDIS_URL", DEAD_REDIS)
    monkeypatch.setattr(config, "BACKGROUND_JOBS", "rq")
    monkeypatch.setattr(tasks, "_queue", rq.Queue(tasks.QUEUE_NAME, connection=dead_client()))
    target = tmp_path / "made-anyway"
    assert tasks.submit(os.makedirs, str(target)) == "thread"
    for _ in range(50):
        if target.exists():
            break
        time.sleep(0.02)
    assert target.exists()


def test_redis_url_alone_never_sends_jobs_to_a_queue(clean_queue, monkeypatch):
    """REDIS_URL for shared sign-in state must not strand recordings waiting for a worker nobody started."""
    monkeypatch.setattr(config, "REDIS_URL", DEAD_REDIS)
    monkeypatch.setattr(config, "BACKGROUND_JOBS", "thread")
    assert tasks.submit(time.sleep, 0) == "thread"
