"""Live call state: every call in progress, kept so that no call is ever dropped to make room for another.

Two stores behind one interface (v1.11.0):

* MemoryCalls (default): calls live in this process. An ended call leaves ENDED_TTL seconds after its last answer,
  an abandoned one after CALL_TTL seconds of silence. When the table is full (MAX_LIVE_CALLS) a NEW call is refused
  with "busy, try again" (HTTP 503) instead of evicting a call that is still talking. (Up to v1.10.0 the 201st call
  silently pushed out the oldest one.)
* RedisCalls (CALL_STATE=redis with REDIS_URL): each call is a JSON document in Redis with a version number and an
  expiry, shared by every app instance and surviving an app restart. A per-call distributed lock (SET NX PX with a
  random token, released only by its owner) lets exactly one instance work on a call at a time. Each instance keeps
  the calls it served in a local cache and reuses its own object while the version in Redis is unchanged, so a turn
  costs one small GET and one SET. If Redis stops answering, the instance carries on with its cached calls and
  writes them back when Redis returns: a Redis outage never ends a call this instance is serving.

What is stored is plain data (the dataclass fields of dialogue.Call, dates tagged), never pickled objects, so the
store can be read by tools and can never be made to run code. The services a call uses (saving a receipt, the clock,
the letters) are rebuilt from the call's origin and demo date when another instance loads it.
"""
from __future__ import annotations

import json
import logging
import threading
import time
import uuid
from collections import OrderedDict
from contextlib import contextmanager
from dataclasses import fields as dc_fields
from datetime import date, datetime

from . import config, metrics
from .dialogue import Call

log = logging.getLogger("kkr.calls")
SCHEMA = 1
LOCK_MS = 30_000        # a lock frees itself after 30 s even if its holder died mid-turn
LOCK_WAIT = 15.0        # how long a turn waits for the same call's previous turn before answering "busy"
FIELDS = [f.name for f in dc_fields(Call) if f.name != "svc"]


class Busy(Exception):
    """The table is full (new calls) or the call is busy in another request for too long (turns): try again."""


# ------------------------------------------------------------------ plain-data form of a call
def _enc(o):
    if isinstance(o, datetime):
        return {"__dt__": o.isoformat()}
    if isinstance(o, date):
        return {"__date__": o.isoformat()}
    if isinstance(o, (set, frozenset)):
        return {"__set__": sorted(o, key=str)}
    if isinstance(o, tuple):
        return list(o)
    raise TypeError(f"not storable: {type(o).__name__}")


def _dec(d: dict):
    if len(d) == 1:
        if "__date__" in d:
            return date.fromisoformat(d["__date__"])
        if "__dt__" in d:
            return datetime.fromisoformat(d["__dt__"])
        if "__set__" in d:
            return set(d["__set__"])
    return d


def dump(call: Call, version: int) -> str:
    """The call as JSON: its fields, where it came from (origin, demo date) and its version."""
    ctx = {"origin": getattr(call.svc, "origin", "") or "", "as_of": getattr(call.svc, "demo_date", None)}
    return json.dumps({"schema": SCHEMA, "version": version, "ctx": ctx, "saved_at": time.time(),
                       "call": {k: getattr(call, k) for k in FIELDS}}, default=_enc, ensure_ascii=False,
                      separators=(",", ":"))


def parse(text: str | bytes) -> dict:
    return json.loads(text, object_hook=_dec)


def build(doc: dict, make_services) -> Call:
    """A Call from its stored form, with fresh services (the clock, the store, the letters) for this instance."""
    ctx = doc.get("ctx") or {}
    as_of = ctx.get("as_of")
    if isinstance(as_of, str):
        as_of = date.fromisoformat(as_of)
    data = {k: v for k, v in (doc.get("call") or {}).items() if k in FIELDS}
    return Call(make_services(ctx.get("origin") or "", as_of), **data)


def load(text: str | bytes, make_services) -> tuple[Call, int]:
    doc = parse(text)
    return build(doc, make_services), int(doc.get("version") or 0)


# ------------------------------------------------------------------ in-process store (default)
class MemoryCalls:
    def __init__(self, max_calls: int | None = None, call_ttl: float | None = None, ended_ttl: float | None = None):
        self.max_calls = max_calls or config.MAX_LIVE_CALLS
        self.call_ttl = call_ttl or config.CALL_TTL_SECONDS
        self.ended_ttl = ended_ttl or config.ENDED_CALL_TTL_SECONDS
        self._calls: "OrderedDict[str, Call]" = OrderedDict()
        self._seen: dict[str, float] = {}
        self._locks: dict[str, threading.Lock] = {}
        self._mx = threading.RLock()

    # dict-like reads, so existing code and tests keep working
    def get(self, cid: str | None, default=None):
        if not cid:
            return default
        with self._mx:
            return self._calls.get(cid, default)

    def __getitem__(self, cid: str) -> Call:
        call = self.get(cid)
        if call is None:
            raise KeyError(cid)
        return call

    def __contains__(self, cid) -> bool:
        return self.get(cid) is not None

    def __len__(self) -> int:
        with self._mx:
            return len(self._calls)

    def items(self):
        with self._mx:
            return list(self._calls.items())

    def live(self) -> int:
        """Calls held here that have not ended (with Redis, this process's copies: a call can be held by several)."""
        with self._mx:
            return sum(1 for c in self._calls.values() if not c.ended)

    def clear(self) -> None:
        with self._mx:
            self._calls.clear()
            self._seen.clear()
            self._locks.clear()

    # writes
    def _has_room(self) -> bool:
        """v1.12.0: room for one more call. Expired calls go first, then ENDED calls (finished, their receipts
        saved), oldest first; a call still in progress is never pushed out. (1.11.0 kept ended calls for their full
        30 minutes, so under sustained load a table full of finished calls refused new ones: found by the
        1,000-session soak test.)"""
        if len(self._calls) < self.max_calls:
            return True
        self.prune()
        if len(self._calls) >= self.max_calls:
            self._make_room()
        return len(self._calls) < self.max_calls

    def _make_room(self) -> None:
        spare = max(1, self.max_calls // 20)       # a little headroom, so not every new call scans the table
        gone = [cid for cid, c in self._calls.items() if c.ended and not self._busy(cid)][:spare]
        for cid in gone:
            self._forget(cid)
        if gone:
            metrics.CALLS_EXPIRED.inc(len(gone))

    def _busy(self, cid: str) -> bool:
        lk = self._locks.get(cid)
        return lk is not None and lk.locked()

    def add(self, call: Call) -> Call:
        """A new call. Never pushes out a call in progress: a table full of live calls answers Busy instead."""
        with self._mx:
            if call.id not in self._calls and not self._has_room():
                metrics.CALLS_REFUSED.inc(reason="table_full")
                raise Busy("Too many calls in progress. Please try again in a minute.")
            self._calls[call.id] = call
            self._seen[call.id] = time.time()
        self.save(call)
        return call

    def save(self, call: Call) -> None:
        with self._mx:
            if call.id in self._calls:
                self._seen[call.id] = time.time()
                self._calls.move_to_end(call.id)

    def prune(self, now: float | None = None) -> int:
        """Drop calls that ended ENDED_TTL ago or went silent CALL_TTL ago. Returns how many."""
        now = now or time.time()
        gone = []
        with self._mx:
            for cid, call in self._calls.items():
                idle = now - self._seen.get(cid, now)
                if idle > (self.ended_ttl if call.ended else self.call_ttl):
                    gone.append(cid)
            for cid in gone:
                self._forget(cid)
        if gone:
            metrics.CALLS_EXPIRED.inc(len(gone))
        return len(gone)

    def _forget(self, cid: str) -> None:
        self._calls.pop(cid, None)
        self._seen.pop(cid, None)
        lk = self._locks.get(cid)
        if lk is not None and not lk.locked():
            self._locks.pop(cid, None)

    def _local_lock(self, cid: str) -> threading.Lock:
        with self._mx:
            return self._locks.setdefault(cid, threading.Lock())

    def serving_own_copy(self, cid: str) -> bool:
        """v1.14.0: True while this instance answers a call from its own copy because the shared store is away
        (never for the in-process store, which is the only copy there is)."""
        return False

    def newer_copy_possible(self, cid: str) -> bool:
        """v1.15.0: can another instance hold a newer copy of this call than the one just loaded? Never for the
        in-process store, which is the only copy there is."""
        return False

    @contextmanager
    def lock(self, cid: str):
        """One request at a time per call; whatever the request changed is saved before the lock is released."""
        lk = self._local_lock(cid)
        if not lk.acquire(timeout=LOCK_WAIT):
            raise Busy("This call is still answering the previous turn.")
        try:
            yield
            call = self.get(cid)
            if call is not None:
                self.save(call)
        finally:
            lk.release()


# ------------------------------------------------------------------ Redis store: shared, survives restarts
class RedisCalls(MemoryCalls):
    def __init__(self, client, make_services, prefix: str = "kkr:call:", **kw):
        super().__init__(**kw)
        self.r, self.p, self.make_services = client, prefix, make_services
        self._ver: dict[str, int] = {}
        self._dirty: set[str] = set()
        self._own: set[str] = set()   # v1.14.0: calls last served from this instance's copy while Redis was away

    def _key(self, cid: str) -> str:
        return f"{self.p}{cid}"

    def _degraded(self, op: str, e: Exception) -> None:
        log.warning("Redis unavailable for call state (%s, %s): serving from this instance", op, type(e).__name__)
        metrics.FALLBACKS.inc(dependency="redis", reason="call_state")

    def get(self, cid: str | None, default=None):
        if not cid:
            return default
        try:
            raw = self.r.get(self._key(cid))
        except Exception as e:  # noqa: BLE001 - Redis down: the calls this instance serves carry on
            self._degraded("get", e)
            local = super().get(cid)
            if local is None:
                # v1.12.0: a call this instance has never served, while the shared store is away: "try again in a
                # moment" (HTTP 503 + Retry-After), never "no such call" (404), which would end it for good
                raise Busy("Call state is briefly unavailable. Please try again.") from e
            self._own.add(cid)
            return local
        self._own.discard(cid)
        if raw is None:
            local = super().get(cid)
            if local is not None and not local.ended:
                # Redis lost it (restarted without persistence, or flushed): never drop a live call; write it back
                log.warning("Call %s missing in Redis; restoring it from this instance", cid)
                self._write(local)
                return local
            if local is not None:
                with self._mx:
                    self._forget(cid)
            return default
        try:
            doc = parse(raw)
            version = int(doc.get("version") or 0)
        except (ValueError, TypeError):
            log.error("Call %s: unreadable state in Redis", cid)
            return super().get(cid, default)
        with self._mx:
            local = self._calls.get(cid)
            # Our own object while nobody else changed the call (or while our newer copy waits to be written back)
            if local is not None and (cid in self._dirty or self._ver.get(cid) == version):
                self._seen[cid] = time.time()
                return local
        call = build(doc, self.make_services)
        with self._mx:
            self._calls[cid] = call
            self._ver[cid] = version
            self._seen[cid] = time.time()
        metrics.CALL_LOADS.inc()
        return call

    def __len__(self) -> int:  # calls this instance is serving (the gauge says "in this process")
        return super().__len__()

    def serving_own_copy(self, cid: str) -> bool:
        return cid in self._own

    def newer_copy_possible(self, cid: str) -> bool:
        # an instance that served the call while Redis was away writes its copy back within a flusher tick
        return True

    def __contains__(self, cid) -> bool:
        try:
            return self.get(cid) is not None
        except Busy:  # Redis away and not served here: not known to this instance
            return False

    def start_flusher(self, interval: float = 2.0) -> None:
        """v1.12.0: write back calls saved while Redis was away as soon as it answers again, even if no request
        comes in for them meanwhile (until then only this instance has their latest state)."""
        if getattr(self, "_flusher", None) is not None:
            return
        self._stop = threading.Event()

        def loop():
            while not self._stop.wait(interval):
                if self._dirty:
                    try:
                        self.flush_dirty()
                    except Exception:  # noqa: BLE001 - tried again on the next tick
                        pass

        self._flusher = threading.Thread(target=loop, name="kkr-call-flusher", daemon=True)
        self._flusher.start()

    def stop_flusher(self) -> None:
        if getattr(self, "_flusher", None) is not None:
            self._stop.set()
            self._flusher = None

    def _make_room(self) -> None:
        """Here this instance's table is only a cache: every call written to Redis is safe there, live or ended, and
        is loaded again on its next turn. So the least recently used saved calls (ended ones first) leave the cache;
        only calls not yet written back (Redis away) and calls mid-turn must stay."""
        spare = max(1, self.max_calls // 20)
        clean = [cid for cid in self._calls if cid not in self._dirty and not self._busy(cid)]
        gone = ([cid for cid in clean if self._calls[cid].ended] + [cid for cid in clean
                                                                   if not self._calls[cid].ended])[:spare]
        for cid in gone:
            self._forget(cid)

    def add(self, call: Call) -> Call:
        with self._mx:
            if call.id not in self._calls and not self._has_room():
                metrics.CALLS_REFUSED.inc(reason="table_full")
                raise Busy("Too many calls in progress on this instance. Please try again in a minute.")
            self._calls[call.id] = call
            self._seen[call.id] = time.time()
            self._ver.setdefault(call.id, 0)
        self._write(call)
        return call

    def save(self, call: Call) -> None:
        with self._mx:
            if call.id not in self._calls:
                return
            self._seen[call.id] = time.time()
        self._write(call)

    def _write(self, call: Call) -> None:
        with self._mx:
            version = self._ver.get(call.id, 0) + 1
        text = dump(call, version)
        ttl = int(self.ended_ttl if call.ended else self.call_ttl)
        try:
            self.r.set(self._key(call.id), text, ex=max(ttl, 1))
        except Exception as e:  # noqa: BLE001 - kept here, written back on the next save that reaches Redis
            self._degraded("save", e)
            with self._mx:
                self._dirty.add(call.id)
            return
        with self._mx:
            self._ver[call.id] = version
            self._dirty.discard(call.id)
        metrics.CALL_SAVES.inc()

    def _forget(self, cid: str) -> None:
        super()._forget(cid)
        self._ver.pop(cid, None)
        self._dirty.discard(cid)
        self._own.discard(cid)

    def flush_dirty(self) -> int:
        """Write back calls saved while Redis was away. Returns how many were written."""
        with self._mx:  # (a call in the middle of a turn is skipped: its lock saves it when the turn ends)
            pending = [self._calls[c] for c in list(self._dirty)
                       if c in self._calls and not (c in self._locks and self._locks[c].locked())]
        written = 0
        for call in pending:
            self._write(call)
            with self._mx:
                written += call.id not in self._dirty
        return written

    @contextmanager
    def lock(self, cid: str):
        """This instance's lock, then the call's lock in Redis, so two instances never answer one call at once."""
        lk = self._local_lock(cid)
        if not lk.acquire(timeout=LOCK_WAIT):
            raise Busy("This call is still answering the previous turn.")
        key, token, held = f"{self.p}lock:{cid}", uuid.uuid4().hex, False
        try:
            deadline = time.monotonic() + LOCK_WAIT
            while True:
                try:
                    held = bool(self.r.set(key, token, nx=True, px=LOCK_MS))
                except Exception as e:  # noqa: BLE001 - Redis down: this instance's lock still holds
                    self._degraded("lock", e)
                    break
                if held:
                    break
                if time.monotonic() > deadline:
                    metrics.CALLS_REFUSED.inc(reason="lock_timeout")
                    raise Busy("This call is still answering the previous turn.")
                time.sleep(0.005)
            if self._dirty:
                self.flush_dirty()
            yield
            call = super().get(cid)
            if call is not None:
                self.save(call)
        finally:
            if held:
                self._release(key, token)
            lk.release()

    def _release(self, key: str, token: str) -> None:
        """Delete the lock only if it is still ours (it may have expired and been taken by another instance)."""
        try:
            with self.r.pipeline() as pipe:
                pipe.watch(key)
                current = pipe.get(key)
                if current is not None and (current.decode() if isinstance(current, bytes) else current) == token:
                    pipe.multi()
                    pipe.delete(key)
                    pipe.execute()
                else:
                    pipe.unwatch()
        except Exception as e:  # noqa: BLE001 - the lock expires by itself in LOCK_MS
            self._degraded("unlock", e)


class SharedMap(OrderedDict):
    """A small per-call side table (phone metadata, phone id -> call id) kept in this process and, with a Redis
    client, written through to Redis so another instance or a restarted one can read it."""

    def __init__(self, client=None, prefix: str = "", ttl: int = 7200):
        super().__init__()
        self.r, self.p, self.ttl = client, prefix, ttl

    def __setitem__(self, key, value) -> None:
        super().__setitem__(key, value)
        self._push(key, value)

    def _push(self, key, value) -> None:
        if self.r is None:
            return
        try:
            self.r.set(f"{self.p}{key}", json.dumps(value, default=_enc), ex=self.ttl)
        except Exception as e:  # noqa: BLE001
            log.warning("Redis unavailable for %s (%s)", self.p, type(e).__name__)
            metrics.FALLBACKS.inc(dependency="redis", reason="call_index")

    def save(self, key) -> None:
        """After changing a stored value in place (e.g. meta["hops"] += 1)."""
        if key in self:
            self._push(key, super().__getitem__(key))

    def get(self, key, default=None):
        if key is None:
            return default
        if super().__contains__(key):
            return super().__getitem__(key)
        if self.r is not None:
            try:
                raw = self.r.get(f"{self.p}{key}")
            except Exception:  # noqa: BLE001
                raw = None
            if raw is not None:
                value = json.loads(raw, object_hook=_dec)
                super().__setitem__(key, value)
                return value
        return default

    def __getitem__(self, key):
        value = self.get(key, _MISSING)
        if value is _MISSING:
            raise KeyError(key)
        return value

    def setdefault(self, key, default=None):
        value = self.get(key, _MISSING)
        if value is _MISSING:
            self[key] = default
            return default
        return value

    def trim(self, keep: int) -> None:
        """Bound this process's copy (oldest first); Redis copies expire on their own."""
        while len(self) > keep:
            self.popitem(last=False)


_MISSING = object()


def make(make_services):
    """CALL_STATE=redis (with REDIS_URL): calls in Redis; otherwise in this process."""
    if config.CALL_STATE == "redis" and config.REDIS_URL:
        from redis import Redis

        client = Redis.from_url(config.REDIS_URL, socket_timeout=2, socket_connect_timeout=2)
        calls = RedisCalls(client, make_services)
        calls.start_flusher()
        return calls, SharedMap(client, "kkr:phonemeta:"), SharedMap(client, "kkr:phonesid:")
    return MemoryCalls(), SharedMap(), SharedMap()
