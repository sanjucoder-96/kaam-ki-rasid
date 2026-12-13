import os
import tempfile
import time

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))
os.environ.pop("SARVAM_API_KEY", None)
os.environ.pop("LLM_API_KEY", None)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import config, main  # noqa: E402


@pytest.fixture
def pin(monkeypatch):
    monkeypatch.setattr(config, "HELPER_PIN", "2468")
    main._failed.clear()
    yield "2468"
    main._failed.clear()


def sign_in(c: TestClient, pin: str) -> str:
    r = c.post("/api/login", json={"pin": pin})
    assert r.status_code == 200
    return r.cookies[main.AUTH_COOKIE]


def with_cookie(token: str) -> dict:
    return {"Cookie": f"{main.AUTH_COOKIE}={token}"}


def test_open_when_no_pin(monkeypatch):
    monkeypatch.setattr(config, "HELPER_PIN", "")
    with TestClient(main.app) as c:
        cfg = c.get("/api/config").json()
        assert cfg["auth"] is False and cfg["signed_in"] is True
        assert c.get("/api/requests").status_code == 200


def test_pin_locks_the_api(pin):
    with TestClient(main.app) as c:
        cfg = c.get("/api/config").json()
        assert cfg == {"app": "Kaam Ki Rasid", "version": main.app.version, "auth": True, "signed_in": False}
        assert c.get("/api/health").status_code == 200
        assert c.get("/").status_code == 200  # the page loads, then asks for the PIN
        for method, path in [("get", "/api/requests"), ("get", "/api/settings"), ("delete", "/api/requests/KKR-9001"),
                             ("post", "/api/calls"), ("get", "/api/requests/KKR-9001/files/application.pdf"),
                             ("delete", "/api/samples"), ("post", "/api/tts"), ("post", "/api/stt")]:
            assert getattr(c, method)(path).status_code == 401, path
        assert c.post("/api/login", json={"pin": "0000"}).status_code == 401
        r = c.post("/api/login", json={"pin": pin})
        assert r.status_code == 200 and main.AUTH_COOKIE in r.cookies
        cookie = r.headers["set-cookie"].lower()
        assert "httponly" in cookie and "samesite=strict" in cookie
        assert c.get("/api/requests").status_code == 200
        assert c.get("/api/config").json()["signed_in"] is True
        c.post("/api/logout")
        assert c.get("/api/requests").status_code == 401


def test_cookie_is_https_only_behind_an_https_host(pin):
    with TestClient(main.app) as c:
        r = c.post("/api/login", json={"pin": pin}, headers={"X-Forwarded-Proto": "https"})
        assert "secure" in r.headers["set-cookie"].lower()
        r = c.post("/api/login", json={"pin": pin})
        assert "secure" not in r.headers["set-cookie"].lower()  # plain http://localhost still works


def test_pin_with_spaces_around_it_works(pin):
    with TestClient(main.app) as c:
        assert c.post("/api/login", json={"pin": f" {pin} "}).status_code == 200


def test_sign_in_survives_a_restart(pin):
    with TestClient(main.app) as c:
        token = sign_in(c, pin)
    main._secret = None  # a restart: the key is read again from the data folder
    with TestClient(main.app) as c:
        assert c.get("/api/requests", headers=with_cookie(token)).status_code == 200
    assert (config.DATA_DIR / "session.key").stat().st_mode & 0o077 == 0  # only the app can read the key


def test_changing_the_pin_signs_everyone_out(pin, monkeypatch):
    with TestClient(main.app) as c:
        token = sign_in(c, pin)
        monkeypatch.setattr(config, "HELPER_PIN", "1357")
        assert c.get("/api/requests", headers=with_cookie(token)).status_code == 401


def test_forged_or_expired_cookies_are_refused(pin):
    with TestClient(main.app) as c:
        token = sign_in(c, pin)
    exp, _, sig = token.partition(".")
    later = int(exp) + 3600
    past = int(time.time()) - 10
    for bad in [f"{later}.{sig}",              # stretched expiry with the old signature
                f"{exp}.{'0' * len(sig)}",     # made-up signature
                f"{past}.{main._sign(past)}",  # properly signed but expired
                "abc", f"{exp}.", f".{sig}"]:
        with TestClient(main.app) as fresh:
            assert fresh.get("/api/requests", headers=with_cookie(bad)).status_code == 401, bad


def test_wrong_pin_is_rate_limited(pin):
    with TestClient(main.app) as c:
        for _ in range(5):
            assert c.post("/api/login", json={"pin": "1111"}).status_code == 401
        assert c.post("/api/login", json={"pin": pin}).status_code == 429


def test_calls_do_not_share_a_lock():
    # v1.11.0: _lock_for(cid) is a context manager per call (with CALL_STATE=redis, a distributed lock as well).
    import threading
    got_b = []
    with main._lock_for("call-a"):
        assert main._calls._local_lock("call-a").locked()        # call-a is held ...
        t = threading.Thread(target=lambda: main._lock_for("call-b").__enter__() or got_b.append(True))
        t.start()
        t.join(5)
        assert got_b == [True]                                     # ... and call-b is not blocked by it
    assert not main._calls._local_lock("call-a").locked()
