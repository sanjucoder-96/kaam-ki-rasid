"""v1.12.0: circuit breakers for the LLM and Sarvam, and a PostgreSQL connection that comes back after the server
restarts. A breaker opens after repeated failures so calls use their fallback at once instead of waiting out a
timeout on every turn; one trial request after the cool-down closes it again."""
import asyncio
import os
import tempfile
import time

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))

import httpx  # noqa: E402
import pytest  # noqa: E402

from app import config, llm, metrics, resilience, speech  # noqa: E402


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def test_breaker_opens_after_repeated_failures_and_recovers_after_cooldown():
    clock = Clock()
    b = resilience.CircuitBreaker("test_dep", failures=3, cooldown=30, clock=clock)
    for _ in range(3):
        assert b.allow()
        b.failure()
    assert b.state == "open" and not b.allow()                # skipped at once while open
    clock.t += 31
    assert b.state == "half_open" and b.allow()                # one trial request ...
    assert not b.allow()                                       # ... and only one
    b.failure()
    assert b.state == "open"                                   # the trial failed: open again
    clock.t += 31
    assert b.allow()
    b.success()
    assert b.state == "closed" and b.allow()


def test_a_success_resets_the_count():
    b = resilience.CircuitBreaker("test_dep2", failures=3, cooldown=30)
    b.failure(); b.failure(); b.success(); b.failure(); b.failure()
    assert b.state == "closed"


def test_zero_threshold_turns_the_breaker_off():
    b = resilience.CircuitBreaker("test_dep3", failures=0, cooldown=30)
    for _ in range(10):
        b.failure()
    assert b.allow()


def test_a_dead_llm_costs_the_timeout_only_until_the_breaker_opens(monkeypatch):
    """Three slow failures, then every turn goes straight to the rules: no more waiting."""
    monkeypatch.setattr(config, "LLM_PROVIDER", "openai")
    monkeypatch.setattr(config, "LLM_API_KEY", "test")
    monkeypatch.setattr(config, "llm_provider", lambda: "openai")

    def hang(*a, **k):
        time.sleep(0.5)
        raise httpx.ReadTimeout("slow")
    monkeypatch.setattr(llm, "_post", hang)
    from datetime import date
    times = []
    for _ in range(6):
        t = time.perf_counter()
        assert llm.extract("मेरा नाम रमेश है", None, date(2026, 12, 13), "hi", timeout=0.2) is None
        times.append(time.perf_counter() - t)
    assert all(x >= 0.18 for x in times[:3])                   # waited out the timeout three times
    assert all(x < 0.05 for x in times[3:])                    # then the rules answer at once
    assert resilience.LLM.state == "open"
    assert metrics.FALLBACKS.get(dependency="llm", reason="circuit_open") >= 3


def test_an_llm_that_answers_429_opens_the_breaker(monkeypatch):
    monkeypatch.setattr(config, "llm_provider", lambda: "openai")

    def limited(*a, **k):
        raise httpx.HTTPStatusError("429", request=httpx.Request("POST", "http://x"),
                                    response=httpx.Response(429))
    monkeypatch.setattr(llm, "_post", limited)
    from datetime import date
    for _ in range(3):
        llm.extract("x", None, date(2026, 12, 13), "hi", timeout=1)
    assert resilience.LLM.state == "open"


def test_sarvam_breaker_skips_the_request_and_raises_speech_error(monkeypatch):
    async def failing():
        raise httpx.ConnectError("down")

    async def run():
        for _ in range(3):
            with pytest.raises(speech.SpeechError):
                await speech._capped(failing(), 1, "speech-to-text")
        t = time.perf_counter()
        with pytest.raises(speech.SpeechError, match="paused"):
            await speech._capped(asyncio.sleep(5), 1, "speech-to-text")
        return time.perf_counter() - t
    assert asyncio.run(run()) < 0.1
    assert resilience.SARVAM_STT.state == "open" and resilience.SARVAM_TTS.state == "closed"


@pytest.mark.skipif(not config.DATABASE_URL, reason="needs DATABASE_URL (PostgreSQL)")
def test_postgres_connection_comes_back_after_it_drops():
    from app.db import PgConnection, schema_for
    from pathlib import Path
    con = PgConnection(config.DATABASE_URL, schema_for(Path(tempfile.mkdtemp())))
    con.executescript("CREATE TABLE IF NOT EXISTS t (k TEXT PRIMARY KEY)")
    con.commit()
    con.conn.close()                                           # the server restarted / the network dropped
    with con:
        con.execute("INSERT INTO t VALUES (?)", ("a",))       # reconnected before the transaction began
    assert con.execute("SELECT count(*) FROM t").fetchone()[0] == 1 and con.reconnects == 1


# ------------------------------------------------------------------ the database out of reach: 503, not 500
def _client(monkeypatch):
    from fastapi.testclient import TestClient
    from app import main
    monkeypatch.setattr(config, "HELPER_PIN", "")
    return main, TestClient(main.app, raise_server_exceptions=False)


def test_a_locked_sqlite_answers_503_with_retry_after(monkeypatch):
    import sqlite3
    main, c = _client(monkeypatch)
    with c:
        monkeypatch.setattr(main.store, "list_requests", lambda *a, **k: (_ for _ in ()).throw(
            sqlite3.OperationalError("database is locked")))
        before = metrics.FALLBACKS.get(dependency="database", reason="unavailable")
        r = c.get("/api/requests")
        assert r.status_code == 503 and r.headers["retry-after"] == "2" and r.json()["error"] == "busy"
        assert metrics.FALLBACKS.get(dependency="database", reason="unavailable") == before + 1


def test_any_other_database_error_is_still_a_500(monkeypatch):
    import sqlite3
    main, c = _client(monkeypatch)
    with c:
        monkeypatch.setattr(main.store, "list_requests", lambda *a, **k: (_ for _ in ()).throw(
            sqlite3.OperationalError("no such table: requests")))
        assert c.get("/api/requests").status_code == 500   # a bug is not dressed up as "try again"


def test_postgres_out_of_reach_answers_503(monkeypatch):
    psycopg = pytest.importorskip("psycopg")
    main, c = _client(monkeypatch)
    with c:
        monkeypatch.setattr(main.store, "list_requests", lambda *a, **k: (_ for _ in ()).throw(
            psycopg.OperationalError("connection is lost")))
        r = c.get("/api/requests")
        assert r.status_code == 503 and r.headers["retry-after"] == "2"
