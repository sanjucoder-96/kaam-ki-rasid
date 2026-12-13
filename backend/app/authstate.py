"""Sign-in state that must hold across app instances: failed-PIN counts and signed-out sessions.

Sessions are stateless signed cookies (HMAC-SHA256, see main._sign), which any instance can check. Two things are
not stateless, and live here: the brute-force counter (5 wrong PINs per address in 5 minutes) and the list of
sessions ended by "sign out" before they expire (so a copied cookie stops working the moment its owner signs out).
With REDIS_URL set both are kept in Redis, shared by every instance and surviving a restart; without it, in this
process's memory.
"""
from __future__ import annotations

import logging
import threading
import time

from . import config, metrics

log = logging.getLogger("kkr.auth")

WINDOW = 300      # seconds: wrong PINs are counted over five minutes
MAX_FAILED = 5    # ... and the sixth try in that window gets 429


class MemoryAuthState:
    def __init__(self):
        self._failed: dict[str, list[float]] = {}
        self._revoked: dict[str, float] = {}
        self._lock = threading.Lock()

    def failures(self, ip: str) -> int:
        with self._lock:
            recent = [t for t in self._failed.get(ip, []) if t > time.time() - WINDOW]
            self._failed[ip] = recent
            return len(recent)

    def add_failure(self, ip: str) -> None:
        with self._lock:
            self._failed.setdefault(ip, []).append(time.time())

    def clear_failures(self, ip: str) -> None:
        with self._lock:
            self._failed.pop(ip, None)

    def revoke(self, session_id: str, seconds: float) -> None:
        with self._lock:
            now = time.time()
            self._revoked = {k: v for k, v in self._revoked.items() if v > now}  # drop expired entries
            self._revoked[session_id] = now + max(1.0, seconds)

    def revoked(self, session_id: str) -> bool:
        with self._lock:
            return self._revoked.get(session_id, 0) > time.time()

    def clear(self) -> None:
        with self._lock:
            self._failed.clear()
            self._revoked.clear()


class RedisAuthState:
    """The same contract in Redis: a fixed-window counter (SET NX EX + INCR) and revocation keys with the session's
    remaining lifetime. If Redis stops answering, each call falls back to this instance's memory, so sign-in keeps
    working through a Redis outage (the lockout is then per instance until Redis is back)."""

    def __init__(self, client, prefix: str = "kkr:auth:"):
        self.r, self.p = client, prefix
        self.local = MemoryAuthState()

    def _try(self, op: str, redis_call, local_call):
        try:
            return redis_call()
        except Exception as e:  # noqa: BLE001 - a Redis outage must not lock helpers out of the dashboard
            log.warning("Redis unavailable for sign-in state (%s, %s): using this instance's memory",
                        op, type(e).__name__)
            metrics.FALLBACKS.inc(dependency="redis", reason="auth_state")
            return local_call()

    def failures(self, ip: str) -> int:
        return self._try("failures", lambda: int(self.r.get(f"{self.p}failed:{ip}") or 0),
                         lambda: self.local.failures(ip))

    def add_failure(self, ip: str) -> None:
        def redis_call():
            key = f"{self.p}failed:{ip}"
            pipe = self.r.pipeline()
            pipe.set(key, 0, ex=WINDOW, nx=True)   # the window starts at the first wrong PIN
            pipe.incr(key)                         # INCR keeps the key's expiry
            pipe.execute()
        self._try("add_failure", redis_call, lambda: self.local.add_failure(ip))

    def clear_failures(self, ip: str) -> None:
        self.local.clear_failures(ip)
        self._try("clear_failures", lambda: self.r.delete(f"{self.p}failed:{ip}"), lambda: None)

    def revoke(self, session_id: str, seconds: float) -> None:
        self.local.revoke(session_id, seconds)     # this instance honours it even if Redis is down right now
        self._try("revoke", lambda: self.r.set(f"{self.p}revoked:{session_id}", "1", ex=max(1, int(seconds) + 1)),
                  lambda: None)

    def revoked(self, session_id: str) -> bool:
        if self.local.revoked(session_id):
            return True
        return bool(self._try("revoked", lambda: self.r.exists(f"{self.p}revoked:{session_id}"), lambda: False))

    def clear(self) -> None:
        self.local.clear()
        self._try("clear", lambda: [self.r.delete(k) for k in self.r.scan_iter(f"{self.p}*")], lambda: None)


def make():
    """Redis when REDIS_URL is set (shared by every instance), else memory."""
    if config.REDIS_URL:
        from redis import Redis  # pip install -r requirements-scale.txt

        return RedisAuthState(Redis.from_url(config.REDIS_URL))
    return MemoryAuthState()
