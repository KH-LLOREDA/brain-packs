"""Conversión a PDF con LibreOffice headless para documentos ofimáticos."""

from __future__ import annotations

import base64
import binascii
import subprocess
import tempfile
from pathlib import Path

from .settings import get_settings
from .validation import DocumentError

OFFICE_EXTENSIONS = {".docx", ".doc", ".odt", ".rtf", ".xlsx", ".xls", ".ods", ".pptx", ".ppt", ".odp", ".txt"}


def decode(content_base64: str) -> bytes:
    try:
        data = base64.b64decode(content_base64, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise DocumentError("El contenido no es base64 válido") from exc
    if not data:
        raise DocumentError("El documento está vacío")
    if len(data) > get_settings().max_bytes:
        raise DocumentError("El documento supera el tamaño máximo")
    return data


def to_pdf(filename: str, data: bytes) -> tuple[bytes, str]:
    """Devuelve (PDF, nombre .pdf). Los PDF pasan tal cual; el resto se convierte."""
    stem = Path(filename).stem or "documento"
    if data.startswith(b"%PDF-"):
        return data, f"{stem}.pdf"
    suffix = Path(filename).suffix.lower()
    if suffix not in OFFICE_EXTENSIONS:
        raise DocumentError(
            f"Formato no admitido ({suffix or 'sin extensión'}); usa PDF o un documento ofimático"
        )
    with tempfile.TemporaryDirectory(prefix="docsign-") as tmp:
        work = Path(tmp)
        source = work / f"input{suffix}"
        source.write_bytes(data)
        try:
            subprocess.run(
                [
                    get_settings().soffice,
                    f"-env:UserInstallation=file://{work / 'profile'}",
                    "--headless",
                    "--norestore",
                    "--convert-to",
                    "pdf",
                    "--outdir",
                    str(work / "out"),
                    str(source),
                ],
                check=True,
                capture_output=True,
                timeout=120,
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError) as exc:
            raise DocumentError(f"No se pudo convertir el documento a PDF: {exc}") from exc
        output = work / "out" / "input.pdf"
        if not output.is_file():
            raise DocumentError("LibreOffice no generó el PDF")
        return output.read_bytes(), f"{stem}.pdf"
