"""v1.13.0: a turn that a database outage stops half-way is undone and answered 503 "try again"; the call screen's
retry (same Idempotency-Key) then runs on the same question. Found by tools/chaos_test.py: during a 10 s PostgreSQL
outage, 45 of 726 calls were moved on by a turn that then failed, so the caller's repeat answered the next question
and the call ended in "we will call you back". A bug (not an outage) still gets "sorry, say that again"."""
import os
import sqlite3
import tempfile
from datetime import timedelta

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))
os.environ.pop("SARVAM_API_KEY", None)
os.environ.pop("LLM_API_KEY", None)

from fastapi.testclient import TestClient  # noqa: E402

from app import main, rules  # noqa: E402

REQ = ("मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 / 245 है। मुझे और मेरी पत्नी सुनीता को {d} से "
       "14 दिन काम चाहिए।")
HI_MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]


def request_text() -> str:
    d = main.now().date() + timedelta(days=2)
    while rules.pause_window("Bihar", d, rules.DEFAULT_SETTINGS):
        d += timedelta(days=1)
    return REQ.format(d=f"{d.day} {HI_MONTHS[d.month - 1]}")


class FlakyDB:
    """The store's connection, failing like an unreachable database on statements that start with `fail_on`."""

    def __init__(self, real):
        self._real, self.fail_on, self.failed = real, None, 0

    def __getattr__(self, k):
        return getattr(self._real, k)

    def __enter__(self):
        return self._real.__enter__()

    def __exit__(self, *a):
        return self._real.__exit__(*a)

    def execute(self, sql, params=()):
        if self.fail_on and sql.lstrip().startswith(self.fail_on):
            self.failed += 1
            raise sqlite3.OperationalError("database is locked")
        return self._real.execute(sql, params)


def snapshot(call):
    return (call.state, call.pending, call.focus if hasattr(call, "focus") else None, dict(call.f),
            len(call.transcript), call.request_id, call.strikes if hasattr(call, "strikes") else None)


def test_an_outage_in_the_receipt_turn_undoes_it_and_the_retry_seals_one_receipt(monkeypatch):
    flaky = FlakyDB(main.store.db)
    monkeypatch.setattr(main.store, "db", flaky)
    with TestClient(main.app) as c:
        cid = c.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
        n = iter(range(100))
        t = lambda text, key=None: c.post(f"/api/calls/{cid}/turn", json={"transcript": text},
                                          headers={"Idempotency-Key": key or f"t-{next(n)}"})
        t("हाँ"); t(request_text()); t("रामपुर")
        call = main._calls[cid]
        assert call.state == "READBACK"
        before, lines = snapshot(call), len(main.store.chain_all())

        flaky.fail_on = "INSERT INTO chain"                 # the record book is out of reach mid-receipt
        r = t("हाँ", "proof")
        assert r.status_code == 503 and r.headers.get("Retry-After")
        assert flaky.failed == 1
        call = main._calls[cid]
        assert snapshot(call) == before                     # nothing moved: same question, same answers
        assert len(main.store.chain_all()) == lines         # nothing half-saved

        flaky.fail_on = None                                # back again: the call screen resends the same turn
        r = t("हाँ", "proof")
        assert r.status_code == 200
        body = r.json()
        if body["state"] == "PAUSE_OFFER":
            body = t("हाँ").json()
        assert body["state"] == "SHARE" and body["request_id"]
        assert len(main.store.chain_all()) == lines + 1     # exactly one receipt
        assert t("नहीं").json()["ended"]


def test_an_outage_early_in_a_turn_is_try_again_not_say_again(monkeypatch):
    flaky = FlakyDB(main.store.db)
    monkeypatch.setattr(main.store, "db", flaky)
    with TestClient(main.app) as c:
        cid = c.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
        call = main._calls[cid]
        before = snapshot(call)
        flaky.fail_on = "SELECT key, value FROM settings"
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"}, headers={"Idempotency-Key": "c1"})
        assert r.status_code == 503
        assert snapshot(main._calls[cid]) == before
        flaky.fail_on = None
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"}, headers={"Idempotency-Key": "c1"})
        assert r.status_code == 200 and r.json()["state"] == "REQUEST"


def test_a_bug_in_a_turn_is_still_say_again(monkeypatch):
    with TestClient(main.app) as c:
        cid = c.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
        call = main._calls[cid]

        def boom(*a, **k):
            raise ValueError("a bug, not an outage")

        monkeypatch.setattr(type(call), "turn", boom)
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"})
        assert r.status_code == 200 and not r.json()["ended"]
