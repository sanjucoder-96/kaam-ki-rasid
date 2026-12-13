"""v1.12.0: backup, restore and verify (tools/backup.py), and the SQLite <-> PostgreSQL migration it doubles as.

A backup is logical (one JSON line per row, every file under DATA_DIR) with a manifest of SHA-256 sums and the record
book's head. A restore goes only into a new folder, refuses a changed archive, and verifies: the record book from
line 1, every receipt's details and every fingerprinted file against its line."""
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from datetime import timedelta
from pathlib import Path

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="kkr-test-"))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import config, main, rules  # noqa: E402
from app.store import Store  # noqa: E402

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
import backup as bk  # noqa: E402

REQ = ("मैं रमेश हूँ, मेरा जॉब कार्ड नंबर BH 05 002 014 001 / {tail} है। मुझे और मेरी पत्नी सुनीता को {d} से "
       "14 दिन काम चाहिए।")
HI_MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]


def _request(tail: int) -> str:
    d = main.now().date() + timedelta(days=2)
    while rules.pause_window("Bihar", d, rules.DEFAULT_SETTINGS):
        d += timedelta(days=1)
    return REQ.format(d=f"{d.day} {HI_MONTHS[d.month - 1]}", tail=tail)


@pytest.fixture
def source(monkeypatch):
    """A data folder of its own with three sealed receipts (with application PDFs) and one call recording."""
    data = Path(tempfile.mkdtemp(prefix="kkr-backup-src-"))
    monkeypatch.setattr(main, "store", Store(data))
    monkeypatch.setattr(config, "HELPER_PIN", "")
    monkeypatch.setattr(config, "SEED_SAMPLE_DATA", False)  # (samples are stored unsealed by design: see verify)
    ids = []
    with TestClient(main.app) as c:
        for n, village in enumerate(["रामपुर", "शिवगंज", "सीतापुर"]):
            cid = c.post("/api/calls", json={"lang": "hi"}).json()["call_id"]
            for text in ("हाँ", _request(200 + n), village, "हाँ"):
                r = c.post(f"/api/calls/{cid}/turn", json={"transcript": text}).json()
            ids.append(r["receipt"]["id"])
        up = c.post(f"/api/requests/{ids[0]}/audio", files={"file": ("call.webm", b"\x1aE\xdf\xa3fake-webm", "audio/webm")})
        assert up.status_code == 200
    return data, ids


def test_backup_restore_verify_round_trip(source):
    data, ids = source
    archive = Path(tempfile.mkdtemp()) / "kkr.tar.gz"
    m = bk.backup(data, archive)
    assert m["rows"]["requests"] == 3 and m["chain"]["ok"] and m["files"] >= 4  # 3 PDFs (+PNGs) and the recording
    with tarfile.open(archive) as tar:
        names = tar.getnames()
    assert "manifest.json" in names and "db/chain.jsonl" in names
    assert not any(n.endswith("kaam-ki-rasid.db") or n.endswith("session.key") for n in names)

    target = Path(tempfile.mkdtemp(prefix="kkr-backup-dst-"))
    out = bk.restore(archive, target)
    assert out["ok"] and out["head_matches_backup"], out
    assert out["receipts"] == 3 and out["results"] == {"ok": 3}
    restored = Store(target)
    rec = restored.get_request(ids[0])
    assert rec["village"] == "रामपुर" and str(target) in rec["audio"][0]["path"]   # paths moved to the new folder
    assert Path(rec["audio"][0]["path"]).read_bytes() == b"\x1aE\xdf\xa3fake-webm"


def test_restore_never_overwrites_a_folder_with_receipts(source):
    data, _ = source
    archive = Path(tempfile.mkdtemp()) / "kkr.tar.gz"
    bk.backup(data, archive)
    with pytest.raises(SystemExit, match="already holds"):
        bk.restore(archive, data)


def test_a_changed_archive_is_refused(source):
    data, _ = source
    archive = Path(tempfile.mkdtemp()) / "kkr.tar.gz"
    bk.backup(data, archive)
    changed = archive.with_name("changed.tar.gz")
    with tarfile.open(archive) as src, tarfile.open(changed, "w:gz") as dst:
        for m in src.getmembers():
            blob = src.extractfile(m).read() if m.isfile() else None
            if m.name == "db/requests.jsonl":
                blob = blob.replace("रामपुर".encode(), "श्यामपुर".encode())
                m.size = len(blob)
            dst.addfile(m, io.BytesIO(blob) if blob is not None else None)
    with pytest.raises(SystemExit, match="does not match the manifest"):
        bk.restore(changed, Path(tempfile.mkdtemp()))


def test_samples_are_reported_apart_and_an_unsealed_receipt_is_a_problem(source):
    data, ids = source
    st = Store(data)
    sample = dict(st.get_request(ids[2]), id="KKR-9101", sample=True, call_id=None)
    st.save_request(sample)                              # how the SAMPLE receipts are stored: no line in the book
    out = bk.verify(data)
    assert out["ok"] and out["results"] == {"ok": 3, "sample_not_sealed": 1}
    st.save_request(dict(sample, id="KKR-9102", sample=False))   # a receipt added behind the app's back
    out = bk.verify(data)
    assert not out["ok"] and out["problems"] == [{"receipt": "KKR-9102", "result": "not_sealed"}]


def test_verify_finds_a_receipt_changed_behind_the_apps_back(source):
    data, ids = source
    st = Store(data)
    assert bk.verify(data)["ok"]
    rec = st.get_request(ids[1])
    st.update_request(ids[1], {"village": "कहीं और"})   # a sealed field changed without a line in the book
    out = bk.verify(data)
    assert not out["ok"] and out["results"].get("changed") == 1 and out["problems"][0]["receipt"] == ids[1]
    st.update_request(ids[1], {"village": rec["village"]})
    assert bk.verify(data)["ok"]


@pytest.mark.skipif(not os.environ.get("KKR_MIGRATION_DATABASE_URL"),
                    reason="set KKR_MIGRATION_DATABASE_URL=postgresql://... to test the move between databases")
def test_a_backup_moves_between_sqlite_and_postgresql(source):
    """With DATABASE_URL unset the suite runs on SQLite and the restore goes to PostgreSQL; on a PostgreSQL run, the
    other way round. Either way the restored record book has the same head and every receipt verifies."""
    data, _ = source
    archive = Path(tempfile.mkdtemp()) / "kkr.tar.gz"
    m = bk.backup(data, archive)
    target = Path(tempfile.mkdtemp(prefix="kkr-migrated-"))
    env = {k: v for k, v in os.environ.items() if k != "DATABASE_URL"}
    if not config.DATABASE_URL:
        env["DATABASE_URL"] = os.environ["KKR_MIGRATION_DATABASE_URL"]
    p = subprocess.run([sys.executable, str(TOOLS / "backup.py"), "restore", str(archive), "--data", str(target)],
                       cwd=TOOLS.parent, env=env, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stdout[-2000:] + p.stderr[-2000:]
    out = json.loads(p.stdout)
    assert out["ok"] and out["chain"]["head"] == m["chain"]["head"] and out["results"] == {"ok": 3}
