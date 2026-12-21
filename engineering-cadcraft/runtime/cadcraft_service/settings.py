from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

MAX_FILE_BYTES = 25 * 1024 * 1024


def _required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} no configurado")
    return value


def _flag(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    api_secret: str
    cadcraft_bin: str
    static_dir: Path
    timeout_seconds: float
    operation_timeout_seconds: float
    max_bytes: int
    max_commands: int
    debug: bool


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    max_mb = float(os.environ.get("CADCRAFT_MAX_MB", "25"))
    if not 0 < max_mb <= 25:
        raise RuntimeError("CADCRAFT_MAX_MB debe ser mayor que 0 y no superar 25")
    timeout = float(os.environ.get("CADCRAFT_MCP_TIMEOUT_SECONDS", "120"))
    if not 1 <= timeout <= 600:
        raise RuntimeError("CADCRAFT_MCP_TIMEOUT_SECONDS debe estar entre 1 y 600")
    operation_timeout = float(
        os.environ.get("CADCRAFT_OPERATION_TIMEOUT_SECONDS", "150")
    )
    if not 5 <= operation_timeout <= 300:
        raise RuntimeError(
            "CADCRAFT_OPERATION_TIMEOUT_SECONDS debe estar entre 5 y 300"
        )
    max_commands = int(os.environ.get("CADCRAFT_MAX_COMMANDS", "100"))
    if not 1 <= max_commands <= 100:
        raise RuntimeError("CADCRAFT_MAX_COMMANDS debe estar entre 1 y 100")
    runtime_dir = Path(__file__).resolve().parent.parent
    return Settings(
        api_secret=_required("CADCRAFT_API_SECRET"),
        cadcraft_bin=os.environ.get(
            "CADCRAFT_CLI", "/usr/local/bin/cadcraft-cli"
        ).strip(),
        static_dir=Path(
            os.environ.get("CADCRAFT_STATIC_DIR", str(runtime_dir / "static"))
        ),
        timeout_seconds=timeout,
        operation_timeout_seconds=operation_timeout,
        max_bytes=min(MAX_FILE_BYTES, int(max_mb * 1024 * 1024)),
        max_commands=max_commands,
        debug=_flag("CADCRAFT_DEBUG"),
    )
