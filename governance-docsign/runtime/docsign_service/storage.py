"""Estado del servicio: SQLite en ``/data/docsign.db`` y PDFs en ``/data/files``.

Los NIF nunca se guardan en claro: solo su HMAC (con ``DOCSIGN_NIF_PEPPER``) y
las cuatro últimas posiciones para mostrarlas. Los tokens de enlace se guardan
como SHA-256.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import secrets
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from .settings import get_settings

REQUEST_ID = re.compile(r"^sr_[0-9a-f]{16}$")
_locks: dict[str, threading.Lock] = {}
_locks_guard = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS signers (
    email TEXT PRIMARY KEY,
    nif_hmac TEXT NOT NULL,
    nif_hint TEXT NOT NULL,
    name TEXT NOT NULL,
    issuer TEXT NOT NULL,
    level TEXT NOT NULL,
    cert_sha256 TEXT NOT NULL,
    enrolled_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS enrollments (
    token_hash TEXT PRIMARY KEY,
    email TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    used_at TEXT
);
CREATE TABLE IF NOT EXISTS requests (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    owner TEXT NOT NULL,
    message TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL,
    filename TEXT NOT NULL,
    source_sha256 TEXT NOT NULL,
    revision INTEGER NOT NULL DEFAULT 0,
    ordered INTEGER NOT NULL,
    warnings TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    completed_at TEXT,
    callback_url TEXT
);
CREATE TABLE IF NOT EXISTS request_signers (
    request_id TEXT NOT NULL REFERENCES requests(id),
    position INTEGER NOT NULL,
    email TEXT NOT NULL,
    role TEXT NOT NULL,
    expected_nif_hmac TEXT,
    expected_nif_hint TEXT,
    status TEXT NOT NULL,
    signed_at TEXT,
    reason TEXT,
    evidence TEXT,
    PRIMARY KEY (request_id, position)
);
CREATE INDEX IF NOT EXISTS request_signers_email ON request_signers(email);
CREATE TABLE IF NOT EXISTS links (
    token_hash TEXT PRIMARY KEY,
    request_id TEXT NOT NULL REFERENCES requests(id),
    position INTEGER NOT NULL,
    expires_at TEXT NOT NULL
);
"""


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def iso(value: dt.datetime) -> str:
    return value.isoformat(timespec="seconds")


def data_dir() -> Path:
    return get_settings().data_dir


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    path = data_dir() / "docsign.db"
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(requests)")}
        if "callback_url" not in columns:
            conn.execute("ALTER TABLE requests ADD COLUMN callback_url TEXT")


def request_lock(request_id: str) -> threading.Lock:
    with _locks_guard:
        return _locks.setdefault(request_id, threading.Lock())


def new_request_id() -> str:
    return f"sr_{secrets.token_hex(8)}"


# --- ficheros ---------------------------------------------------------------

def request_dir(request_id: str) -> Path:
    if not REQUEST_ID.fullmatch(request_id):
        raise ValueError("Identificador de solicitud no válido")
    return data_dir() / "files" / request_id


def revision_path(request_id: str, revision: int) -> Path:
    return request_dir(request_id) / f"v{revision}.pdf"


def write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def enrollment_path(token_hash: str) -> Path:
    return data_dir() / "enroll" / f"{token_hash}.pdf"


# --- firmantes vinculados ---------------------------------------------------

def get_signer(conn: sqlite3.Connection, email: str) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM signers WHERE email = ?", (email,)).fetchone()
    return dict(row) if row else None


def upsert_signer(conn: sqlite3.Connection, **values: Any) -> None:
    conn.execute(
        """INSERT INTO signers (email, nif_hmac, nif_hint, name, issuer, level, cert_sha256, enrolled_at)
           VALUES (:email, :nif_hmac, :nif_hint, :name, :issuer, :level, :cert_sha256, :enrolled_at)
           ON CONFLICT(email) DO UPDATE SET nif_hmac=excluded.nif_hmac, nif_hint=excluded.nif_hint,
             name=excluded.name, issuer=excluded.issuer, level=excluded.level,
             cert_sha256=excluded.cert_sha256, enrolled_at=excluded.enrolled_at""",
        values,
    )


# --- solicitudes ------------------------------------------------------------

def get_request(conn: sqlite3.Connection, request_id: str) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM requests WHERE id = ?", (request_id,)).fetchone()
    if not row:
        return None
    request = dict(row)
    request["ordered"] = bool(request["ordered"])
    request["warnings"] = json.loads(request["warnings"])
    request["signers"] = [
        _signer_row(r)
        for r in conn.execute(
            "SELECT * FROM request_signers WHERE request_id = ? ORDER BY position", (request_id,)
        )
    ]
    return request


def _signer_row(row: sqlite3.Row) -> dict[str, Any]:
    signer = dict(row)
    signer["evidence"] = json.loads(signer["evidence"]) if signer["evidence"] else None
    return signer


def request_ids_for(conn: sqlite3.Connection, email: str) -> list[str]:
    rows = conn.execute(
        """SELECT id FROM requests WHERE owner = :e
           UNION SELECT request_id FROM request_signers WHERE email = :e""",
        {"e": email},
    ).fetchall()
    ids = [r[0] for r in rows]
    if not ids:
        return []
    marks = ",".join("?" * len(ids))
    return [
        r[0]
        for r in conn.execute(f"SELECT id FROM requests WHERE id IN ({marks}) ORDER BY created_at DESC", ids)
    ]


def next_position(request: dict[str, Any]) -> int | None:
    pending = [s["position"] for s in request["signers"] if s["status"] == "pending"]
    return min(pending) if pending else None


def can_sign_now(request: dict[str, Any], position: int) -> bool:
    if request["status"] != "pending":
        return False
    signer = request["signers"][position - 1]
    if signer["status"] != "pending":
        return False
    return not request["ordered"] or next_position(request) == position


def touch(conn: sqlite3.Connection, request_id: str, **fields: Any) -> None:
    fields["updated_at"] = iso(now())
    sets = ", ".join(f"{k} = :{k}" for k in fields)
    conn.execute(f"UPDATE requests SET {sets} WHERE id = :id", {**fields, "id": request_id})


# --- enlaces ----------------------------------------------------------------

def add_link(conn: sqlite3.Connection, token_hash: str, request_id: str, position: int, hours: int) -> str:
    expires = iso(now() + dt.timedelta(hours=hours))
    conn.execute(
        "INSERT INTO links (token_hash, request_id, position, expires_at) VALUES (?, ?, ?, ?)",
        (token_hash, request_id, position, expires),
    )
    return expires


def resolve_link(conn: sqlite3.Connection, token_hash: str) -> tuple[str, int] | None:
    row = conn.execute("SELECT * FROM links WHERE token_hash = ?", (token_hash,)).fetchone()
    if not row or row["expires_at"] < iso(now()):
        return None
    return row["request_id"], row["position"]
