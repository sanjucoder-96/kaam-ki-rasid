"""v1.9.1: Prometheus metrics at /metrics: the format, what is counted, and who may read it."""
from __future__ import annotations

import re
import time
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app import config, llm, main, metrics
from test_seal import make_receipt

LINE = re.compile(r'^[a-zA-Z_:][a-zA-Z0-9_:]*(\{([a-zA-Z_][a-zA-Z0-9_]*="([^"\\]|\\.)*",?)*\})? -?[0-9.e+Inf]+$')


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(config, "HELPER_PIN", "")
    monkeypatch.setattr(config, "METRICS_TOKEN", "")
    monkeypatch.setattr(config, "DEMO_TOOLS", True)
    main._checks.clear()
    with TestClient(main.app) as c:
        yield c


def scrape(c, **headers) -> str:
    r = c.get("/metrics", headers=headers)
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("text/plain; version=0.0.4")
    return r.text


def value(text: str, name: str, **labels) -> float:
    for line in text.splitlines():
        if line.startswith(name + "{") or line.startswith(name + " "):
            if all(f'{k}="{v}"' in line for k, v in labels.items()):
                return float(line.rsplit(" ", 1)[1])
    return 0.0


def test_every_line_is_valid_prometheus_text(client):
    client.get("/api/health")
    text = scrape(client)
    for line in text.strip().splitlines():
        assert line.startswith("# HELP ") or line.startswith("# TYPE ") or LINE.match(line), line
    assert 'kkr_build_info{version="' + main.app.version + '"} 1' in text
    assert "# TYPE kkr_http_request_duration_seconds histogram" in text
    assert "kkr_live_calls " in text


def test_requests_are_counted_by_route_template_not_raw_path(client):
    before = value(scrape(client), "kkr_http_requests_total", route="/api/calls/{cid}/turn", status="200")
    make_receipt(client, caller="+91 90000 77001")
    text = scrape(client)
    assert value(text, "kkr_http_requests_total", route="/api/calls/{cid}/turn", status="200") >= before + 4
    assert "/api/calls/c" not in text  # no call ids in label values: a fixed number of series
    assert value(text, "kkr_http_request_duration_seconds_count", route="/api/calls/{cid}/turn") >= 4


def test_a_whole_call_counts_one_call_and_one_receipt(client):
    text = scrape(client)
    calls = value(text, "kkr_calls_started_total", channel="web", kind="request", lang="hi")
    receipts = value(text, "kkr_receipts_total", channel="web", lang="hi")
    make_receipt(client, caller="+91 90000 77002")
    text = scrape(client)
    assert value(text, "kkr_calls_started_total", channel="web", kind="request", lang="hi") == calls + 1
    assert value(text, "kkr_receipts_total", channel="web", lang="hi") == receipts + 1


def test_histogram_buckets_are_cumulative_and_end_in_inf(client):
    client.get("/api/health")
    text = scrape(client)
    rows = [ln for ln in text.splitlines() if ln.startswith('kkr_http_request_duration_seconds_bucket{route="/api/health"')]
    counts = [float(r.rsplit(" ", 1)[1]) for r in rows]
    assert counts == sorted(counts) and 'le="+Inf"' in rows[-1]
    assert counts[-1] == value(text, "kkr_http_request_duration_seconds_count", route="/api/health")


def test_a_slow_llm_is_counted_as_a_fallback(monkeypatch):
    monkeypatch.setattr(config, "llm_provider", lambda: "openai")
    monkeypatch.setattr(llm, "_extract", lambda *a, **k: time.sleep(0.5) or {"village": "x"})
    before = metrics.FALLBACKS.get(dependency="llm", reason="timeout")
    assert llm.extract("गाँव रामपुर", "village", date(2026, 12, 13), "hi", timeout=0.05) is None
    assert metrics.FALLBACKS.get(dependency="llm", reason="timeout") == before + 1


def test_an_llm_with_no_usable_answer_is_counted(monkeypatch):
    monkeypatch.setattr(config, "llm_provider", lambda: "openai")
    monkeypatch.setattr(llm, "_extract", lambda *a, **k: None)
    before = metrics.FALLBACKS.get(dependency="llm", reason="no_answer")
    assert llm.extract("गाँव रामपुर", "village", date(2026, 12, 13), "hi", timeout=1) is None
    assert metrics.FALLBACKS.get(dependency="llm", reason="no_answer") == before + 1


def test_a_good_llm_answer_is_not_a_fallback(monkeypatch):
    monkeypatch.setattr(config, "llm_provider", lambda: "openai")
    monkeypatch.setattr(llm, "_extract", lambda *a, **k: {"village": "रामपुर"})
    before = sum(metrics.FALLBACKS.values.values())
    assert llm.extract("गाँव रामपुर", "village", date(2026, 12, 13), "hi", timeout=1) == {"village": "रामपुर"}
    assert sum(metrics.FALLBACKS.values.values()) == before


def test_without_a_token_metrics_are_local_only(client):
    assert client.get("/metrics").status_code == 200
    r = client.get("/metrics", headers={"X-Forwarded-For": "203.0.113.9"})  # came through a tunnel or proxy
    assert r.status_code == 403 and "kkr_" not in r.text


def test_with_a_token_only_the_bearer_reads_metrics(client, monkeypatch):
    monkeypatch.setattr(config, "METRICS_TOKEN", "s3cret-scrape-token")
    assert client.get("/metrics").status_code == 401
    assert client.get("/metrics", headers={"Authorization": "Bearer wrong"}).status_code == 401
    r = client.get("/metrics", headers={"Authorization": "Bearer s3cret-scrape-token",
                                        "X-Forwarded-For": "203.0.113.9"})
    assert r.status_code == 200 and "kkr_build_info" in r.text


def test_metrics_never_carry_personal_data(client):
    make_receipt(client, caller="+91 90000 77003")
    text = scrape(client)
    assert "90000" not in text and "रामपुर" not in text and "KKR-" not in text


def test_label_values_are_escaped():
    c = metrics.Counter("kkr_test_escape_total", "test only", ("x",))
    c.inc(x='a"b\\c\nd')
    assert 'kkr_test_escape_total{x="a\\"b\\\\c\\nd"} 1' in metrics.render()
    metrics._REGISTRY.remove(c)


def test_wrong_labels_are_a_programming_error():
    with pytest.raises(ValueError):
        metrics.RECEIPTS.inc(channel="web")
