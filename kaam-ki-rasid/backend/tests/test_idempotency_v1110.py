"""v1.11.0: retries never duplicate anything. A turn re-sent with the same Idempotency-Key gets its first answer and is
not run again; a re-sent "start call" returns the same call; a call can make at most one receipt (enforced by the
database), so a retried turn, a replayed webhook or a second instance can never add a receipt or a record-book line."""
import os
import sqlite3
import tempfile
import threading
from datetime import timedelta

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))
os.environ.pop("SARVAM_API_KEY", None)
os.environ.pop("LLM_API_KEY", None)

from fastapi.testclient import TestClient  # noqa: E402

from app import db, main, metrics, rules, seal  # noqa: E402

REQ = ("मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 / 245 है। मुझे और मेरी पत्नी सुनीता को {d} से "
       "14 दिन काम चाहिए।")
HI_MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]


def request_text() -> str:
    d = main.now().date() + timedelta(days=2)
    while rules.pause_window("Bihar", d, rules.DEFAULT_SETTINGS):
        d += timedelta(days=1)
    return REQ.format(d=f"{d.day} {HI_MONTHS[d.month - 1]}")


def book_lines() -> int:
    return len(main.store.chain_all())


def test_a_retried_turn_is_answered_once():
    with TestClient(main.app) as c:
        cid = c.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
        t = lambda text, key: c.post(f"/api/calls/{cid}/turn", json={"transcript": text},
                                     headers={"Idempotency-Key": key})
        first = t("हाँ", "k-1")
        before = metrics.DUPLICATES.get(kind="turn")
        again = t("हाँ", "k-1")                           # the answer was lost on the network: same request again
        assert again.status_code == 200 and again.json() == first.json()
        assert metrics.DUPLICATES.get(kind="turn") == before + 1
        call = main._calls[cid]
        assert call.state == "REQUEST" and sum(1 for x in call.transcript if x["who"] == "caller") == 1
        nxt = t(request_text(), "k-2")                    # a new key is a new turn
        assert nxt.json()["focus"] == "village"


def test_the_turn_that_makes_the_receipt_can_be_retried_safely():
    with TestClient(main.app) as c:
        cid = c.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
        n = iter(range(100))
        t = lambda text: c.post(f"/api/calls/{cid}/turn", json={"transcript": text},
                                headers={"Idempotency-Key": f"t-{next(n)}"}).json()
        t("हाँ"); t(request_text()); t("रामपुर")
        lines = book_lines()
        r = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"}, headers={"Idempotency-Key": "proof"}).json()
        if r["state"] == "PAUSE_OFFER":
            r = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"},
                       headers={"Idempotency-Key": "proof-2"}).json()
            key = "proof-2"
        else:
            key = "proof"
        rid = r["receipt"]["id"]
        added = book_lines() - lines
        replay = c.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"}, headers={"Idempotency-Key": key}).json()
        assert replay["receipt"]["id"] == rid and replay["state"] == "SHARE"
        assert book_lines() - lines == added                 # no second line in the record book
        assert sum(1 for x in main.store.list_requests() if x.get("call_id") == cid) == 1


def test_a_retried_call_start_returns_the_same_call():
    with TestClient(main.app) as c:
        h = {"Idempotency-Key": "start-abc"}
        a = c.post("/api/calls", json={"lang": "hi"}, headers=h).json()
        before = metrics.DUPLICATES.get(kind="call_start")
        b = c.post("/api/calls", json={"lang": "hi"}, headers=h).json()
        assert a["call_id"] == b["call_id"] and metrics.DUPLICATES.get(kind="call_start") == before + 1
        assert c.post("/api/calls", json={"lang": "hi"}).json()["call_id"] != a["call_id"]


def _receipt(call_id: str) -> dict:
    return {"id": main.store.next_receipt_id(), "created_at": main.now().isoformat(), "status": "waiting",
            "phone": "98xxxx0009", "lang": "hi", "names": [{"name": "रमेश"}], "village": "रामपुर",
            "job_card": "BH-05-002-014-001/245", "transcript": [], "call_id": call_id, "channel": "web"}


def test_one_call_makes_at_most_one_receipt_in_the_database():
    lines = book_lines()
    first = main.store.save_new_receipt(_receipt("call-dup-1"))
    second = main.store.save_new_receipt(_receipt("call-dup-1"))     # e.g. a replayed phone webhook
    assert second["id"] == first["id"] and book_lines() - lines == 1
    assert main.store.receipt_for_call("call-dup-1")["id"] == first["id"]


def test_racing_saves_of_one_call_make_one_receipt():
    lines = book_lines()
    out, errors = [], []

    def save():
        try:
            out.append(main.store.save_new_receipt(_receipt("call-race-1"))["id"])
        except Exception as e:  # noqa: BLE001
            errors.append(e)
    threads = [threading.Thread(target=save) for _ in range(6)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(20)
    assert not errors and len(set(out)) == 1 and book_lines() - lines == 1
    assert seal.check_chain(main.store.chain_all())["ok"]             # the record book is still one unbroken chain


def test_deleting_a_receipt_frees_its_call_row():
    rec = main.store.save_new_receipt(_receipt("call-del-1"))
    assert main.store.delete_request(rec["id"])
    assert main.store.get_request(rec["id"]) is None and main.store.receipt_for_call("call-del-1") is None


def test_unique_violation_is_recognised():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE t (k TEXT PRIMARY KEY)")
    con.execute("INSERT INTO t VALUES ('a')")
    try:
        con.execute("INSERT INTO t VALUES ('a')")
    except Exception as e:  # noqa: BLE001
        assert db.is_unique_violation(e)
    assert not db.is_unique_violation(ValueError("x"))
