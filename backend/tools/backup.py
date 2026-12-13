"""Back up, restore and verify Kaam Ki Rasid's data: receipts, the record book, settings, counters, the SMS outbox, the
call-to-receipt links and every file (application PDFs, photos, recordings), on SQLite or PostgreSQL.

    cd backend
    python tools/backup.py backup /backups/kkr-2026-12-13.tar.gz      # DATA_DIR and DATABASE_URL from the environment
    python tools/backup.py verify                                       # checks the live data in place
    python tools/backup.py restore /backups/kkr-2026-12-13.tar.gz --data /srv/kkr-restored
    DATABASE_URL=postgresql://... python tools/backup.py restore kkr.tar.gz --data /data   # SQLite -> PostgreSQL

The archive is logical, one JSON line per row, so it restores into either database: restoring a SQLite backup with
DATABASE_URL set is the migration path to PostgreSQL (and back). The rows are read in one snapshot (a read transaction
on SQLite, REPEATABLE READ on PostgreSQL), so a backup taken while the app is running is consistent. Each table's
SHA-256 and the record book's head are written to manifest.json.

Restore refuses a data folder that already holds receipts or record-book lines (nothing is ever overwritten) and an
archive whose tables do not match their manifest. It loads every table in one transaction, moves file paths to the
new folder, then verifies. Verify walks the record book from line 1, checks every receipt's details and every
fingerprinted file (job card, stamped copy, recordings), check-in and complaint against its line, and exits 1 on any
mismatch. The session key (DATA_DIR/session.key, which signs helper sign-ins) is left out unless
--with-session-key; an archive with it must be kept secret.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import time
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
TABLES = [("counters", "name"), ("settings", "key"), ("requests", "id"), ("chain", "seq"), ("sms", "id"),
          ("receipt_calls", "call_id")]
DB_FILES = re.compile(r"^kaam-ki-rasid\.db(-wal|-shm|-journal)?$")   # the SQLite file: its rows are in db/*.jsonl
FORMAT = 1


def _store(data: Path):
    """The app's own store for this folder (PostgreSQL if DATABASE_URL is set, else the SQLite file)."""
    if str(BACKEND) not in sys.path:
        sys.path.insert(0, str(BACKEND))
    from app.store import Store

    return Store(Path(data))


def _is_pg(st) -> bool:
    return type(st.db).__name__ == "PgConnection"


def _snapshot(st) -> dict[str, list[dict]]:
    """Every table, read in one consistent snapshot."""
    out = {}
    with st.lock:
        if _is_pg(st):
            import psycopg

            conn = st.db.conn
            conn.rollback()
            old = conn.isolation_level
            conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
            try:
                for t, key in TABLES:
                    out[t] = [dict(r) for r in st.db.execute(f"SELECT * FROM {t} ORDER BY {key}").fetchall()]
            finally:
                conn.rollback()
                conn.isolation_level = old
        else:
            st.db.execute("BEGIN")
            try:
                for t, key in TABLES:
                    out[t] = [dict(r) for r in st.db.execute(f"SELECT * FROM {t} ORDER BY {key}").fetchall()]
            finally:
                st.db.execute("COMMIT")
    return out


def _jsonl(rows: list[dict]) -> bytes:
    return "".join(json.dumps(r, ensure_ascii=False, sort_keys=True, default=str) + "\n" for r in rows).encode()


def backup(data: Path, out: Path, with_session_key: bool = False) -> dict:
    from app import seal

    data = Path(data).resolve()
    st = _store(data)
    tables = _snapshot(st)
    chain = seal.check_chain(tables["chain"])
    manifest = {"format": FORMAT, "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "backend": "postgresql" if _is_pg(st) else "sqlite", "data_dir": str(data),
                "rows": {t: len(rows) for t, rows in tables.items()}, "sha256": {},
                "chain": {"ok": chain["ok"], "entries": chain["entries"], "head": chain["head"]}, "files": 0}
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".part")
    with tarfile.open(tmp, "w:gz") as tar:
        for t, rows in tables.items():
            blob = _jsonl(rows)
            manifest["sha256"][t] = hashlib.sha256(blob).hexdigest()
            info = tarfile.TarInfo(f"db/{t}.jsonl")
            info.size, info.mtime = len(blob), int(time.time())
            tar.addfile(info, io.BytesIO(blob))
        for p in sorted(data.rglob("*")):
            rel = p.relative_to(data)
            top = rel.parent == Path(".")
            if not p.is_file() or p.is_symlink() or (top and DB_FILES.match(rel.name)):
                continue
            if top and rel.name == "session.key" and not with_session_key:
                continue
            tar.add(p, arcname=f"files/{rel.as_posix()}", recursive=False)
            manifest["files"] += 1
        blob = json.dumps(manifest, indent=2).encode()
        info = tarfile.TarInfo("manifest.json")
        info.size, info.mtime = len(blob), int(time.time())
        tar.addfile(info, io.BytesIO(blob))
    os.replace(tmp, out)
    return manifest


def _safe_members(tar: tarfile.TarFile):
    for m in tar.getmembers():
        name = m.name
        if name.startswith("/") or ".." in Path(name).parts or not (m.isfile() or m.isdir()):
            raise SystemExit(f"refusing archive member {name!r}")
        yield m


def restore(archive: Path, data: Path) -> dict:
    data = Path(data).resolve()
    data.mkdir(parents=True, exist_ok=True)
    st = _store(data)
    with st.lock:
        busy = st.db.execute("SELECT (SELECT COUNT(*) FROM requests) + (SELECT COUNT(*) FROM chain)").fetchone()[0]
    if busy:
        raise SystemExit(f"{data} already holds {busy} receipts or record-book lines: restore only into a new folder")
    work = Path(tempfile.mkdtemp(prefix="kkr-restore-"))
    try:
        with tarfile.open(archive, "r:gz") as tar:
            tar.extractall(work, members=list(_safe_members(tar)))
        manifest = json.loads((work / "manifest.json").read_text())
        if manifest.get("format") != FORMAT:
            raise SystemExit(f"unknown backup format {manifest.get('format')}")
        tables = {}
        for t, _ in TABLES:
            blob = (work / "db" / f"{t}.jsonl").read_bytes()
            if hashlib.sha256(blob).hexdigest() != manifest["sha256"].get(t):
                raise SystemExit(f"db/{t}.jsonl does not match the manifest: the archive is damaged or was changed")
            tables[t] = [json.loads(line) for line in blob.decode().splitlines() if line.strip()]
        old, new = manifest["data_dir"].rstrip("/\\"), str(data)
        if old != new:  # file paths in the records point into the data folder: move them to the new one
            for r in tables["requests"]:
                for ascii_only in (False, True):
                    r["data"] = r["data"].replace(json.dumps(old + os.sep, ensure_ascii=ascii_only)[1:-1],
                                                  json.dumps(new + os.sep, ensure_ascii=ascii_only)[1:-1])
        files = work / "files"
        if files.is_dir():
            for p in files.rglob("*"):
                if p.is_file():
                    dest = data / p.relative_to(files)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    if not dest.exists():
                        shutil.copy2(p, dest)
        with st.lock, st.db:
            for t, _ in TABLES:
                st.db.execute(f"DELETE FROM {t}")
                for r in tables[t]:
                    cols = list(r)
                    if not all(re.fullmatch(r"[a-z_]+", c) for c in cols):
                        raise SystemExit(f"unexpected column in {t}")
                    st.db.execute(f"INSERT INTO {t} ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                                  tuple(r[c] for c in cols))
            if _is_pg(st):  # explicit ids were inserted: the next SMS id must come after them
                st.db.execute("SELECT setval(pg_get_serial_sequence('sms', 'id'), "
                              "(SELECT COALESCE(MAX(id), 0) + 1 FROM sms), false)")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    result = verify(data)
    result["restored_from"] = str(archive)
    result["head_matches_backup"] = result["chain"]["head"] == manifest["chain"]["head"]
    result["ok"] = result["ok"] and result["head_matches_backup"]
    return result


def verify(data: Path) -> dict:
    from app import seal

    st = _store(Path(data).resolve())
    chain = seal.check_chain(st.chain_all())
    with st.lock:
        rows = [(r[0], bool(r[1])) for r in st.db.execute("SELECT id, sample FROM requests ORDER BY id").fetchall()]
    ids = [rid for rid, _ in rows]
    results: dict[str, int] = {}
    bad = []
    for rid, sample in rows:
        entries = st.chain_for(rid)
        first = next((e for e in entries if e["kind"] == "request"), None)
        if first is None:
            # the labelled SAMPLE receipts are stored with no fingerprint by design (store.save_request); any other
            # receipt with no line in the book was added behind the app's back
            res = "sample_not_sealed" if sample else "not_sealed"
        else:
            res = seal.check_receipt(rid, st.get_request(rid), entries, chain, first["hash"], None,
                                     st.media_dir)["result"]
        results[res] = results.get(res, 0) + 1
        if res not in ("ok", "deleted", "sample_not_sealed"):
            bad.append({"receipt": rid, "result": res})
    ok = chain["ok"] and not bad
    return {"ok": ok, "chain": {"ok": chain["ok"], "entries": chain["entries"], "head": chain["head"],
                                "broken_at": chain["broken_at"]},
            "receipts": len(ids), "results": results, "problems": bad[:20]}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("backup", help="write a .tar.gz of every table and file")
    b.add_argument("archive")
    b.add_argument("--data", default=os.environ.get("DATA_DIR", "data"))
    b.add_argument("--with-session-key", action="store_true")
    r = sub.add_parser("restore", help="load a backup into a new data folder, then verify it")
    r.add_argument("archive")
    r.add_argument("--data", required=True)
    v = sub.add_parser("verify", help="check the record book, every receipt and every fingerprinted file")
    v.add_argument("--data", default=os.environ.get("DATA_DIR", "data"))
    args = ap.parse_args()
    os.environ["DATA_DIR"] = str(Path(args.data).resolve())
    if args.cmd == "backup":
        out = backup(Path(args.data), Path(args.archive), args.with_session_key)
        print(json.dumps({k: out[k] for k in ("backend", "rows", "files", "chain")}, indent=2))
        return 0 if out["chain"]["ok"] else 1
    out = restore(Path(args.archive), Path(args.data)) if args.cmd == "restore" else verify(Path(args.data))
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
