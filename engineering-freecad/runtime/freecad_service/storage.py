from __future__ import annotations

import hashlib
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import HTTPException

DATA_ROOT = Path(os.environ.get("FREECAD_DATA_DIR", "/data")).resolve()
DOCUMENT_ID = re.compile(r"^[a-f0-9]{32}$")
ARTIFACT_ID = re.compile(r"^[a-f0-9]{32}$")
SAFE_FILENAME = re.compile(r"[^A-Za-z0-9._-]+")

MIME_BY_FORMAT = {
    "fcstd": "application/vnd.freecad.fcstd",
    "step": "application/step",
    "stl": "model/stl",
    "3mf": "model/3mf",
    "obj": "model/obj",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def owner_key(subject: str) -> str:
    return hashlib.sha256(subject.strip().lower().encode("utf-8")).hexdigest()[:32]


def _write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + f".{uuid.uuid4().hex}.tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def document_dir(subject: str, document_id: str) -> Path:
    if not DOCUMENT_ID.fullmatch(document_id):
        raise HTTPException(status_code=404, detail="Documento no encontrado")
    return DATA_ROOT / "users" / owner_key(subject) / "documents" / document_id


def document_source(subject: str, document_id: str) -> Path:
    return document_dir(subject, document_id) / "document.FCStd"


def create_document(subject: str, label: str) -> dict[str, Any]:
    document_id = uuid.uuid4().hex
    now = utc_now()
    metadata = {
        "id": document_id,
        "label": label,
        "created_at": now,
        "updated_at": now,
        "source_artifact_id": uuid.uuid4().hex,
        "exports": [],
    }
    _write_json(document_dir(subject, document_id) / "metadata.json", metadata)
    return metadata


def get_document(subject: str, document_id: str) -> dict[str, Any]:
    path = document_dir(subject, document_id) / "metadata.json"
    if not path.is_file() or not document_source(subject, document_id).is_file():
        raise HTTPException(status_code=404, detail="Documento no encontrado")
    return _read_json(path)


def save_document_metadata(subject: str, metadata: dict[str, Any]) -> None:
    metadata["updated_at"] = utc_now()
    _write_json(
        document_dir(subject, metadata["id"]) / "metadata.json",
        metadata,
    )


def list_documents(subject: str) -> list[dict[str, Any]]:
    root = DATA_ROOT / "users" / owner_key(subject) / "documents"
    if not root.is_dir():
        return []
    documents = []
    for metadata_path in root.glob("*/metadata.json"):
        try:
            item = _read_json(metadata_path)
            item["source_exists"] = (metadata_path.parent / "document.FCStd").is_file()
            documents.append(item)
        except (OSError, ValueError):
            continue
    return sorted(documents, key=lambda item: item.get("updated_at", ""), reverse=True)


def safe_filename(value: str, extension: str) -> str:
    stem = SAFE_FILENAME.sub("_", value.strip()).strip("._")[:100] or "freecad-export"
    return f"{stem}.{extension}"


def new_export_path(subject: str, document_id: str, filename: str) -> tuple[str, Path]:
    export_id = uuid.uuid4().hex
    return export_id, document_dir(subject, document_id) / "exports" / export_id / filename


def register_artifact(
    *,
    artifact_id: str,
    subject: str,
    document_id: str,
    path: Path,
    name: str,
    mime: str,
    kind: str,
) -> dict[str, Any]:
    record = {
        "id": artifact_id,
        "owner": owner_key(subject),
        "document_id": document_id,
        "path": str(path.resolve()),
        "name": name,
        "mime": mime,
        "kind": kind,
        "created_at": utc_now(),
    }
    _write_json(DATA_ROOT / "artifacts" / f"{artifact_id}.json", record)
    return artifact_block(record)


def artifact_block(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "handler": "freecad",
        "external_id": record["id"],
        "mime": record["mime"],
        "name": record["name"],
        "uri": f"freecad://{record['id']}",
        "description": f"Archivo {record['kind']} generado con FreeCAD",
    }


def get_artifact(subject: str, artifact_id: str) -> dict[str, Any]:
    if not ARTIFACT_ID.fullmatch(artifact_id):
        raise HTTPException(status_code=404, detail="Artefacto no encontrado")
    path = DATA_ROOT / "artifacts" / f"{artifact_id}.json"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Artefacto no encontrado")
    record = _read_json(path)
    file_path = Path(record.get("path", "")).resolve()
    if record.get("owner") != owner_key(subject) or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Artefacto no encontrado")
    expected_root = (DATA_ROOT / "users" / owner_key(subject) / "documents").resolve()
    if expected_root not in file_path.parents:
        raise HTTPException(status_code=404, detail="Artefacto no encontrado")
    record["file_path"] = file_path
    return record


def source_artifact(subject: str, metadata: dict[str, Any]) -> dict[str, Any]:
    document_id = metadata["id"]
    return register_artifact(
        artifact_id=metadata["source_artifact_id"],
        subject=subject,
        document_id=document_id,
        path=document_source(subject, document_id),
        name=f"{metadata['label']}.FCStd",
        mime=MIME_BY_FORMAT["fcstd"],
        kind="source",
    )
