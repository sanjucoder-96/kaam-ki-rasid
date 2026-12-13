"""The database connection: SQLite by default, PostgreSQL when DATABASE_URL is set.

SQLite (one file in DATA_DIR) is the zero-setup default: a laptop at a panchayat or a single container runs with no
database server. PostgreSQL (`DATABASE_URL=postgresql://user:pass@host:5432/kkr`) is for a deployment that serves a
district or more: a managed, replicated, backed-up database that several app instances share.

`store.Store` is written once against the small sqlite3-style interface below (execute, executescript, rows that
answer both row[0] and row["name"], `with db:` as one transaction). For PostgreSQL, `PgConnection` gives the same
interface over psycopg 3 and translates the few SQLite-only phrases the store uses:

* `?` placeholders -> `%s`;
* `INSERT OR IGNORE` -> `ON CONFLICT DO NOTHING`, `INSERT OR REPLACE` -> `ON CONFLICT (key) DO UPDATE`;
* `INTEGER PRIMARY KEY AUTOINCREMENT` -> `BIGSERIAL PRIMARY KEY`, and `lastrowid` via `RETURNING id`;
* the record book's "read the last line, then append" runs under a transaction-scoped advisory lock, so app
  instances that share one database still write one unbroken chain.

Each data folder gets its own PostgreSQL schema (`kkr_<hash of DATA_DIR>`), so one database can hold several
independent deployments (or test runs) side by side.
"""
from __future__ import annotations

import hashlib
import re
import sqlite3
from pathlib import Path

from . import config

CHAIN_LOCK_KEY = 0x4B4B52  # "KKR": the advisory lock that serialises record-book appends across instances


def connect(data_dir: Path):
    """The connection for this data folder: PostgreSQL if DATABASE_URL is set, else the SQLite file."""
    url = config.DATABASE_URL
    if url:
        return PgConnection(url, schema_for(data_dir))
    db = sqlite3.connect(str(Path(data_dir) / "kaam-ki-rasid.db"), check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


def schema_for(data_dir: Path) -> str:
    return "kkr_" + hashlib.sha256(str(Path(data_dir).resolve()).encode()).hexdigest()[:12]


class Row(tuple):
    """A row that answers row[0] and row["name"], and turns into a dict with dict(row), like sqlite3.Row."""

    def __new__(cls, values, names):
        r = super().__new__(cls, values)
        r._names = names
        return r

    def keys(self):
        return list(self._names)

    def __getitem__(self, k):
        if isinstance(k, str):
            return tuple.__getitem__(self, self._names.index(k))
        return tuple.__getitem__(self, k)


class _Cursor:
    def __init__(self, cur, lastrowid=None, rows=None):
        self._cur, self.lastrowid, self._rows = cur, lastrowid, rows

    def fetchone(self):
        if self._rows is not None:
            return self._rows.pop(0) if self._rows else None
        return self._cur.fetchone() if self._cur.description else None

    def fetchall(self):
        if self._rows is not None:
            rows, self._rows = self._rows, []
            return rows
        return self._cur.fetchall() if self._cur.description else []


def _row_factory(cursor):
    names = [c.name for c in cursor.description] if cursor.description else []
    return lambda values: Row(values, names)


_UPSERT = re.compile(r"^\s*INSERT OR REPLACE INTO (\w+)\s*\(([^)]*)\)\s*VALUES\s*(\(.*\))\s*$", re.S | re.I)


def translate(sql: str) -> tuple[str, bool]:
    """SQLite -> PostgreSQL for the statements store.py uses. Returns (sql, returns_id)."""
    s = sql.replace("?", "%s")
    s = re.sub(r"INTEGER PRIMARY KEY AUTOINCREMENT", "BIGSERIAL PRIMARY KEY", s, flags=re.I)
    m = _UPSERT.match(s)
    if m:
        table, cols, values = m.group(1), [c.strip() for c in m.group(2).split(",")], m.group(3)
        sets = ", ".join(f"{c} = EXCLUDED.{c}" for c in cols[1:])
        s = f"INSERT INTO {table}({', '.join(cols)}) VALUES {values} ON CONFLICT ({cols[0]}) DO UPDATE SET {sets}"
    if re.match(r"^\s*INSERT OR IGNORE INTO", s, re.I):
        s = re.sub(r"INSERT OR IGNORE INTO", "INSERT INTO", s, count=1, flags=re.I).rstrip().rstrip(";")
        s += " ON CONFLICT DO NOTHING"
    returns_id = bool(re.match(r"^\s*INSERT INTO sms\b", s, re.I))
    if returns_id:
        s = s.rstrip().rstrip(";") + " RETURNING id"
    return s, returns_id


class PgConnection:
    """sqlite3-style access to PostgreSQL (psycopg 3). One connection per Store; Store's lock serialises its use."""

    def __init__(self, url: str, schema: str):
        import psycopg  # only needed when DATABASE_URL is set (pip install -r requirements-scale.txt)

        self.conn = psycopg.connect(url, autocommit=False)
        self.schema = schema
        with self.conn.cursor() as cur:
            cur.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema}"')
            cur.execute(f'SET search_path TO "{schema}"')
        self.conn.commit()

    def execute(self, sql: str, params=()):
        from psycopg.pq import TransactionStatus

        if self.conn.info.transaction_status == TransactionStatus.INERROR:
            self.conn.rollback()  # a failed statement outside `with db:` must not poison the next one
        if re.match(r"^\s*SELECT seq, hash FROM chain ORDER BY seq DESC LIMIT 1", sql):
            with self.conn.cursor() as lock:  # the record book stays one chain across app instances
                lock.execute("SELECT pg_advisory_xact_lock(%s)", (CHAIN_LOCK_KEY,))
        s, returns_id = translate(sql)
        cur = self.conn.cursor(row_factory=_row_factory)
        cur.execute(s, tuple(params))
        if returns_id:
            return _Cursor(cur, lastrowid=cur.fetchone()[0], rows=[])
        return _Cursor(cur)

    def executescript(self, script: str) -> None:
        for stmt in script.split(";"):
            if stmt.strip():
                self.execute(stmt)

    def commit(self) -> None:
        self.conn.commit()

    def rollback(self) -> None:
        self.conn.rollback()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            self.conn.commit()
        else:
            self.conn.rollback()
        return False


def is_unique_violation(e: Exception) -> bool:
    """True if `e` is a duplicate-key error from SQLite or PostgreSQL (a lost race on a unique key)."""
    if isinstance(e, sqlite3.IntegrityError):
        return "UNIQUE" in str(e).upper()
    return type(e).__name__ == "UniqueViolation" or getattr(e, "sqlstate", None) == "23505"
