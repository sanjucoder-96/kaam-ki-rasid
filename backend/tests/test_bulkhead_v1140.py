"""v1.14.0: a hanging LLM costs at most LLM_MAX_INFLIGHT turns their timeout. Found by tools/chaos_test.py
(llm_outage): while the LLM hung, turns queued behind the hanging requests and each waited out the whole 8 s until the
breaker had counted three failures (29 of 220 details turns took over 4 s). Now a turn that finds every slot taken
goes to the rules at once, counted as kkr_fallbacks_total{dependency="llm",reason="busy"}."""
import threading
import time
from datetime import date

from app import config, llm, metrics


def test_when_every_llm_slot_is_waiting_the_next_turn_uses_the_rules_at_once(monkeypatch):
    monkeypatch.setattr(config, "llm_provider", lambda: "openai")
    monkeypatch.setattr(llm, "_slots", threading.BoundedSemaphore(1))
    gate = threading.Event()

    def hang(*a, **k):
        gate.wait(5)
        return None
    monkeypatch.setattr(llm, "_extract", hang)
    first = threading.Thread(target=llm.extract, args=("मेरा नाम रमेश है", None, date(2026, 12, 13), "hi"),
                             kwargs={"timeout": 3})
    first.start()
    time.sleep(0.1)                                            # the only slot is now waiting on the LLM
    before = metrics.FALLBACKS.get(dependency="llm", reason="busy")
    t = time.perf_counter()
    assert llm.extract("मेरा नाम सीता है", None, date(2026, 12, 13), "hi", timeout=3) is None
    assert time.perf_counter() - t < 0.2                       # no waiting behind the hanging request
    assert metrics.FALLBACKS.get(dependency="llm", reason="busy") == before + 1
    gate.set()
    first.join(5)
    time.sleep(0.05)                                           # the finished request gives its slot back
    assert llm._slots.acquire(blocking=False)
    llm._slots.release()


def test_a_slot_comes_back_even_when_the_request_fails(monkeypatch):
    monkeypatch.setattr(config, "llm_provider", lambda: "openai")
    monkeypatch.setattr(llm, "_slots", threading.BoundedSemaphore(1))

    def boom(*a, **k):
        raise RuntimeError("provider error")
    monkeypatch.setattr(llm, "_extract", boom)
    for _ in range(2):                                         # the breaker allows these (3 failures open it)
        assert llm.extract("मेरा नाम रमेश है", None, date(2026, 12, 13), "hi", timeout=1) is None
    time.sleep(0.05)
    assert llm._slots.acquire(blocking=False)
    llm._slots.release()
