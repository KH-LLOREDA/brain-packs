"""NIF/NIE españoles: normalización, dígito de control y extracción del certificado."""

from __future__ import annotations

import hashlib
import hmac
import re

_LETTERS = "TRWAGMYFPDXBNJZSQVHLCKE"
_DNI = re.compile(r"^(\d{8})([A-Z])$")
_NIE = re.compile(r"^([XYZ])(\d{7})([A-Z])$")
_IN_TEXT = re.compile(r"\b([XYZ]?\d{7,8}[A-Z])\b")


def normalize(raw: str | None) -> str | None:
    """NIF/NIE en mayúsculas sin prefijo ``IDCES-``/``IDCES``; ``None`` si no es válido."""
    if not raw:
        return None
    value = re.sub(r"[\s.\-]", "", str(raw).upper())
    if value.startswith("IDCES"):
        value = value[5:]
    if (m := _DNI.match(value)) and _LETTERS[int(m.group(1)) % 23] == m.group(2):
        return value
    if m := _NIE.match(value):
        number = "XYZ".index(m.group(1)) * 10_000_000 + int(m.group(2))
        if _LETTERS[number % 23] == m.group(3):
            return value
    return None


def from_subject(subject: dict[str, str]) -> str | None:
    """NIF del subject: ``serialNumber`` primero; si no, el CN (``APELLIDOS NOMBRE - NIF``)."""
    if nif := normalize(subject.get("serial_number")):
        return nif
    for candidate in _IN_TEXT.findall(str(subject.get("common_name", "")).upper()):
        if nif := normalize(candidate):
            return nif
    return None


def digest(nif: str, pepper: bytes) -> str:
    return hmac.new(pepper, nif.encode(), hashlib.sha256).hexdigest()


def hint(nif: str) -> str:
    return f"****{nif[-4:]}"
