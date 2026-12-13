"""Circuit breakers for the outside services a call leans on (the LLM, Sarvam speech-to-text and text-to-speech).

v1.12.0. Timeouts already cap every request, but during an outage each request still waited its full timeout, so a
dead LLM added up to LLM_TIMEOUT_SECONDS to every turn. A breaker opens after CIRCUIT_FAILURES failures in a row and
skips the service for CIRCUIT_COOLDOWN_SECONDS (the call goes straight to its fallback: the rules extractor, the
browser's own voice); then one trial request is let through, and a success closes it again. A request that only
returned nothing useful (no JSON in an LLM reply) is not a failure of the service.
"""
from __future__ import annotations

import threading
import time

from . import config, metrics


class CircuitBreaker:
    def __init__(self, name: str, failures: int | None = None, cooldown: float | None = None, clock=time.monotonic):
        self.name = name
        self.threshold = failures if failures is not None else config.CIRCUIT_FAILURES
        self.cooldown = cooldown if cooldown is not None else config.CIRCUIT_COOLDOWN_SECONDS
        self.clock = clock
        self._fails = 0
        self._opened_at: float | None = None
        self._trial = False
        self._mx = threading.Lock()

    @property
    def state(self) -> str:
        with self._mx:
            return self._state()

    def _state(self) -> str:
        if self._opened_at is None:
            return "closed"
        return "half_open" if self.clock() - self._opened_at >= self.cooldown else "open"

    def allow(self) -> bool:
        """May a request go out now? Open: no (counted). Half-open: exactly one trial request."""
        if self.threshold <= 0:
            return True
        with self._mx:
            st = self._state()
            if st == "closed":
                return True
            if st == "half_open" and not self._trial:
                self._trial = True
                return True
        metrics.CIRCUIT_SKIPS.inc(dependency=self.name)
        return False

    def success(self) -> None:
        with self._mx:
            self._fails, self._opened_at, self._trial = 0, None, False
        metrics.CIRCUIT_OPEN.set(0, dependency=self.name)

    def failure(self) -> None:
        if self.threshold <= 0:
            return
        with self._mx:
            self._fails += 1
            reopen = self._trial or self._fails >= self.threshold
            if reopen:
                self._opened_at, self._trial = self.clock(), False
        if reopen:
            metrics.CIRCUIT_OPEN.set(1, dependency=self.name)

    def reset(self) -> None:
        self.success()


LLM = CircuitBreaker("llm")
SARVAM_STT = CircuitBreaker("sarvam_stt")
SARVAM_TTS = CircuitBreaker("sarvam_tts")
ALL = (LLM, SARVAM_STT, SARVAM_TTS)


def reset_all() -> None:
    for b in ALL:
        b.reset()
