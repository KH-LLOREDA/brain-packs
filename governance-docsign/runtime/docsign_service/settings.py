from __future__ import annotations

import os
import secrets
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

REVOCATION_MODES = ("soft-fail", "hard-fail", "require")
LEVELS = ("advanced", "qc", "qscd")


def _flag(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def _required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} no configurado")
    return value


@dataclass(frozen=True)
class Settings:
    api_secret: str
    nif_pepper: bytes
    data_dir: Path
    public_url: str
    tsa_url: str
    revocation_mode: str
    allow_fetching: bool
    min_level: str
    link_ttl_hours: int
    enroll_ttl_minutes: int
    max_bytes: int
    trust_dir: Path
    intermediates_dir: Path
    tsa_trust_dir: Path | None
    soffice: str


def _nif_pepper(data_dir: Path) -> bytes:
    """Clave del HMAC de los NIF. Debe sobrevivir a reinstalaciones del pack (Brain
    regenera sus ``generate_secrets``), así que vive en el volumen de datos."""
    if value := os.environ.get("DOCSIGN_NIF_PEPPER", "").strip():
        return value.encode()
    path = data_dir / ".nif_pepper"
    if not path.is_file():
        data_dir.mkdir(parents=True, exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as handle:
            handle.write(secrets.token_hex(32))
    return path.read_text().strip().encode()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    runtime_dir = Path(__file__).resolve().parent.parent
    data_dir = Path(os.environ.get("DOCSIGN_DATA_DIR", "/data"))
    revocation = os.environ.get("DOCSIGN_REVOCATION_MODE", "hard-fail").strip()
    if revocation not in REVOCATION_MODES:
        raise RuntimeError(f"DOCSIGN_REVOCATION_MODE debe ser uno de {REVOCATION_MODES}")
    min_level = os.environ.get("DOCSIGN_MIN_LEVEL", "qc").strip()
    if min_level not in LEVELS:
        raise RuntimeError(f"DOCSIGN_MIN_LEVEL debe ser uno de {LEVELS}")
    tsa_trust = os.environ.get("DOCSIGN_TSA_TRUST_DIR", "").strip()
    return Settings(
        api_secret=_required("DOCSIGN_API_SECRET"),
        nif_pepper=_nif_pepper(data_dir),
        data_dir=data_dir,
        public_url=os.environ.get("DOCSIGN_PUBLIC_URL", "").strip().rstrip("/"),
        tsa_url=os.environ.get("DOCSIGN_TSA_URL", "http://timestamp.digicert.com").strip(),
        revocation_mode=revocation,
        allow_fetching=_flag("DOCSIGN_ALLOW_FETCHING", True),
        min_level=min_level,
        link_ttl_hours=int(os.environ.get("DOCSIGN_LINK_TTL_HOURS", "168")),
        enroll_ttl_minutes=int(os.environ.get("DOCSIGN_ENROLL_TTL_MINUTES", "30")),
        max_bytes=int(float(os.environ.get("DOCSIGN_MAX_MB", "25")) * 1024 * 1024),
        trust_dir=Path(os.environ.get("DOCSIGN_TRUST_DIR", str(runtime_dir / "trust"))),
        intermediates_dir=Path(
            os.environ.get("DOCSIGN_INTERMEDIATES_DIR", str(runtime_dir / "intermediates"))
        ),
        tsa_trust_dir=Path(tsa_trust) if tsa_trust else None,
        soffice=os.environ.get("DOCSIGN_SOFFICE", "/usr/bin/soffice"),
    )
