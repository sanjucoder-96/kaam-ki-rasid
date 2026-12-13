"""Prometheus metrics, with no extra dependency.

`GET /metrics` serves the Prometheus text format (version 0.0.4), so Prometheus scrapes the app directly and Grafana
charts it (`deploy/prometheus`, `deploy/grafana`, `docker compose --profile observability up`). Who may read it: with
METRICS_TOKEN set, a request carrying `Authorization: Bearer <token>`; without it, this computer and its local
network only (the same rule as the dashboard), which includes a Prometheus container next to the app.

What is measured, and why it matters for this service:
* kkr_http_requests_total / kkr_http_request_duration_seconds: traffic, errors and latency per route template
  (`/api/calls/{cid}/turn`, never a raw path, so the number of series stays fixed);
* kkr_calls_started_total: calls by channel (web / phone) and language;
* kkr_receipts_total: receipts made, by channel and language: the product's core outcome;
* kkr_fallbacks_total: every time Sarvam or the LLM was slow or failed and the call carried on without it, by
  dependency and reason: the early warning that a provider is degrading;
* kkr_live_calls: calls in progress in this process;
* kkr_build_info: the running version.
"""
from __future__ import annotations

import math
import threading
import time

CONTENT_TYPE = "text/plain; version=0.0.4; charset=utf-8"
_LOCK = threading.Lock()
_REGISTRY: list["_Metric"] = []


def _esc(v: str) -> str:
    return str(v).replace("\\", "\\\\").replace("\n", "\\n").replace('"', '\\"')


def _labels(names: tuple[str, ...], values: tuple[str, ...], extra: str = "") -> str:
    parts = [f'{n}="{_esc(v)}"' for n, v in zip(names, values)]
    if extra:
        parts.append(extra)
    return "{" + ",".join(parts) + "}" if parts else ""


def _num(v: float) -> str:
    if v == math.inf:
        return "+Inf"
    return repr(float(v)) if not float(v).is_integer() else str(int(v))


class _Metric:
    kind = ""

    def __init__(self, name: str, help_: str, labels: tuple[str, ...] = ()):
        self.name, self.help, self.label_names = name, help_, labels
        _REGISTRY.append(self)

    def _key(self, labels: dict) -> tuple[str, ...]:
        if set(labels) != set(self.label_names):
            raise ValueError(f"{self.name} takes labels {self.label_names}, got {tuple(labels)}")
        return tuple(str(labels[n]) for n in self.label_names)

    def header(self) -> list[str]:
        return [f"# HELP {self.name} {self.help}", f"# TYPE {self.name} {self.kind}"]


class Counter(_Metric):
    kind = "counter"

    def __init__(self, name: str, help_: str, labels: tuple[str, ...] = ()):
        super().__init__(name, help_, labels)
        self.values: dict[tuple[str, ...], float] = {}

    def inc(self, amount: float = 1.0, **labels) -> None:
        k = self._key(labels)
        with _LOCK:
            self.values[k] = self.values.get(k, 0.0) + amount

    def get(self, **labels) -> float:
        return self.values.get(self._key(labels), 0.0)

    def lines(self) -> list[str]:
        return [f"{self.name}{_labels(self.label_names, k)} {_num(v)}" for k, v in sorted(self.values.items())]


class Gauge(_Metric):
    kind = "gauge"

    def __init__(self, name: str, help_: str, labels: tuple[str, ...] = (), read=None):
        super().__init__(name, help_, labels)
        self.values: dict[tuple[str, ...], float] = {}
        self.read = read  # a function giving the current value at scrape time (no labels)

    def set(self, value: float, **labels) -> None:
        with _LOCK:
            self.values[self._key(labels)] = float(value)

    def lines(self) -> list[str]:
        if self.read is not None:
            try:
                return [f"{self.name} {_num(self.read())}"]
            except Exception:  # noqa: BLE001 - a metric must never break a scrape
                return []
        return [f"{self.name}{_labels(self.label_names, k)} {_num(v)}" for k, v in sorted(self.values.items())]


class Histogram(_Metric):
    kind = "histogram"
    # Seconds. A call turn is milliseconds; a receipt with its PDF is about half a second alone, seconds under a burst.
    BUCKETS = (0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0)

    def __init__(self, name: str, help_: str, labels: tuple[str, ...] = (), buckets: tuple[float, ...] | None = None):
        super().__init__(name, help_, labels)
        self.buckets = tuple(buckets or self.BUCKETS)
        self.data: dict[tuple[str, ...], list] = {}  # key -> [bucket counts..., sum, count]

    def observe(self, seconds: float, **labels) -> None:
        k = self._key(labels)
        with _LOCK:
            d = self.data.setdefault(k, [0] * len(self.buckets) + [0.0, 0])
            for i, b in enumerate(self.buckets):
                if seconds <= b:
                    d[i] += 1
            d[-2] += seconds
            d[-1] += 1

    def count(self, **labels) -> int:
        d = self.data.get(self._key(labels))
        return d[-1] if d else 0

    def lines(self) -> list[str]:
        out = []
        for k, d in sorted(self.data.items()):
            for i, b in enumerate(self.buckets):
                le = 'le="' + _num(b) + '"'
                out.append(self.name + "_bucket" + _labels(self.label_names, k, le) + " " + str(d[i]))
            out.append(self.name + "_bucket" + _labels(self.label_names, k, 'le="+Inf"') + " " + str(d[-1]))
            out.append(self.name + "_sum" + _labels(self.label_names, k) + " " + _num(round(d[-2], 6)))
            out.append(self.name + "_count" + _labels(self.label_names, k) + " " + str(d[-1]))
        return out


def render() -> str:
    """The whole registry in the Prometheus text format."""
    with _LOCK:
        lines: list[str] = []
        for m in _REGISTRY:
            body = m.lines()
            if body or m.kind != "counter":
                lines += m.header() + body
    return "\n".join(lines) + "\n"


class Timer:
    """with Timer() as t: ...; t.seconds"""

    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.seconds = time.perf_counter() - self.t0
        return False


HTTP_REQUESTS = Counter("kkr_http_requests_total", "HTTP requests by method, route template and status code.",
                        ("method", "route", "status"))
HTTP_LATENCY = Histogram("kkr_http_request_duration_seconds", "Server time per HTTP request, by route template.",
                         ("route",))
CALLS = Counter("kkr_calls_started_total", "Calls started, by channel (web, phone), kind and language.",
                ("channel", "kind", "lang"))
RECEIPTS = Counter("kkr_receipts_total", "Receipts made and sealed, by channel and language.", ("channel", "lang"))
FALLBACKS = Counter("kkr_fallbacks_total", "A provider was slow or failed and the call carried on without it.",
                    ("dependency", "reason"))
JOBS = Counter("kkr_background_jobs_total", "Background jobs submitted, by job and where they ran (rq, thread).",
               ("job", "ran_on"))
CALLS_REFUSED = Counter("kkr_calls_refused_total", "New calls or turns refused with 503 (table_full, lock_timeout, stale_copy).",
                        ("reason",))
CALLS_EXPIRED = Counter("kkr_calls_expired_total", "Ended or abandoned calls removed from live state after their TTL.")
CALL_LOADS = Counter("kkr_call_state_loads_total", "Calls loaded from Redis (another instance or a restart changed them).")
CALL_SAVES = Counter("kkr_call_state_saves_total", "Call states written to Redis.")
DUPLICATES = Counter("kkr_duplicates_suppressed_total",
                     "Retried or replayed requests answered from the first answer (turn, call_start, receipt).",
                     ("kind",))
PDF_RENDER = Histogram("kkr_pdf_render_seconds", "Time to draw a receipt's paper copy (PDF and preview), by kind.",
                       ("kind",), buckets=(0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10))
CIRCUIT_OPEN = Gauge("kkr_circuit_open", "1 while a dependency's circuit breaker is open (calls use their fallback).",
                     ("dependency",))
CIRCUIT_SKIPS = Counter("kkr_circuit_skips_total", "Requests not sent because the dependency's breaker was open.",
                        ("dependency",))
DB_RECONNECTS = Counter("kkr_db_reconnects_total", "PostgreSQL connections re-opened after the server or network dropped.")
LOGINS = Counter("kkr_logins_total", "Helper sign-in attempts, by result (ok, wrong_pin, locked).", ("result",))
BUILD = Gauge("kkr_build_info", "The running version (value is always 1).", ("version",))
