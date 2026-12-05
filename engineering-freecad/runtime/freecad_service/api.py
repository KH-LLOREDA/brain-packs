from __future__ import annotations

import asyncio
import html
import os
import shutil
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Literal

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from . import storage
from .runner import FreeCADRunError, FreeCADRunner
from .security import require_surface, user_id, verify_token

runner = FreeCADRunner()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    # Con workers aislados, solo root (la API) entra en /data, también en
    # volúmenes creados por versiones que corrían como otro usuario.
    if runner.isolated:
        storage.DATA_ROOT.mkdir(parents=True, exist_ok=True)
        os.chown(storage.DATA_ROOT, 0, 0)
        os.chmod(storage.DATA_ROOT, 0o700)
    yield


app = FastAPI(
    title="Brain FreeCAD Engineering",
    version="0.1.1",
    description=(
        "CAD paramétrico headless sobre la API Python oficial de FreeCAD. "
        "Los documentos y artefactos se aíslan por el subject firmado por Brain."
    ),
    lifespan=lifespan,
)
bearer = HTTPBearer(auto_error=False)
_locks: dict[tuple[str, str], asyncio.Lock] = {}


class CreateDocumentRequest(BaseModel):
    label: str = Field(default="Pieza FreeCAD", min_length=1, max_length=120)


class ExecutePythonRequest(BaseModel):
    code: str = Field(min_length=1, max_length=100_000)
    recompute: bool = True
    save: bool = True
    timeout_seconds: int = Field(default=45, ge=1, le=120)


class ExportDocumentRequest(BaseModel):
    format: Literal["step", "stl", "3mf", "obj"]
    object_names: list[str] = Field(default_factory=list, max_length=100)
    filename: str = Field(default="freecad-export", max_length=100)


def claims_dependency(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> dict[str, Any]:
    claims = verify_token(credentials.credentials if credentials else "")
    require_surface(claims, "api")
    return claims


def subject_dependency(claims: dict[str, Any] = Depends(claims_dependency)) -> str:
    return user_id(claims)


def document_lock(subject: str, document_id: str) -> asyncio.Lock:
    key = (storage.owner_key(subject), document_id)
    if key not in _locks:
        _locks[key] = asyncio.Lock()
    return _locks[key]


async def run_worker(payload: dict[str, Any], **options: Any) -> dict[str, Any]:
    try:
        result = await runner.run(payload, **options)
    except FreeCADRunError as exc:
        raise HTTPException(
            status_code=422,
            detail={"message": str(exc), **exc.result},
        ) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"No se pudo ejecutar FreeCAD: {exc}") from exc
    if not result.get("success"):
        raise HTTPException(status_code=422, detail=result)
    return result


def saved_document_result(subject: str, metadata: dict[str, Any], result: dict[str, Any]) -> dict[str, Any]:
    storage.save_document_metadata(subject, metadata)
    result["document_id"] = metadata["id"]
    result["artifact"] = storage.source_artifact(subject, metadata)
    return result


@app.api_route("/health", methods=["GET", "HEAD"], include_in_schema=False)
async def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": "brain-freecad",
        "freecad_command_available": Path(runner.command).is_file() or shutil.which(runner.command) is not None,
        "data_root_writable": os.access(storage.DATA_ROOT, os.W_OK),
    }


@app.get("/v1/status", operation_id="get_status", tags=["FreeCAD"])
async def get_status(_subject: str = Depends(subject_dependency)) -> dict[str, Any]:
    """Devuelve la versión real de FreeCAD y los formatos soportados."""
    return await run_worker({"command": "status"})


@app.get("/v1/documents", operation_id="list_documents", tags=["FreeCAD"])
async def list_documents(subject: str = Depends(subject_dependency)) -> dict[str, Any]:
    """Lista solo los documentos FCStd pertenecientes al usuario autenticado."""
    documents = storage.list_documents(subject)
    return {"documents": documents, "count": len(documents)}


@app.post("/v1/documents", operation_id="create_document", tags=["FreeCAD"])
async def create_document(
    request: CreateDocumentRequest,
    subject: str = Depends(subject_dependency),
) -> dict[str, Any]:
    """Crea y guarda un documento paramétrico vacío; devuelve su document_id y FCStd."""
    metadata = storage.create_document(subject, request.label.strip())
    document_id = metadata["id"]
    payload = {
        "command": "create",
        "document_id": document_id,
        "label": metadata["label"],
    }
    try:
        result = await run_worker(
            payload,
            document=storage.document_source(subject, document_id),
            save=True,
        )
    except HTTPException:
        shutil.rmtree(storage.document_dir(subject, document_id), ignore_errors=True)
        raise
    return saved_document_result(subject, metadata, result)


@app.get(
    "/v1/documents/{document_id}",
    operation_id="inspect_document",
    tags=["FreeCAD"],
)
async def inspect_document(
    document_id: str,
    subject: str = Depends(subject_dependency),
) -> dict[str, Any]:
    """Inspecciona objetos, estados, sólidos, volumen y bounding box sin modificar el FCStd."""
    metadata = storage.get_document(subject, document_id)
    async with document_lock(subject, document_id):
        result = await run_worker(
            {"command": "inspect"},
            document=storage.document_source(subject, document_id),
        )
    result["document_id"] = document_id
    result["label"] = metadata["label"]
    return result


@app.post(
    "/v1/documents/{document_id}/execute",
    operation_id="execute_python",
    tags=["FreeCAD"],
)
async def execute_python(
    document_id: str,
    request: ExecutePythonRequest,
    subject: str = Depends(subject_dependency),
) -> dict[str, Any]:
    """Ejecuta Python con doc/App/Part/Sketcher; `result` devuelve datos JSON al agente."""
    metadata = storage.get_document(subject, document_id)
    async with document_lock(subject, document_id):
        result = await run_worker(
            {
                "command": "execute",
                "code": request.code,
                "recompute": request.recompute,
                "save": request.save,
            },
            document=storage.document_source(subject, document_id),
            save=request.save,
            timeout_seconds=request.timeout_seconds,
        )
    if request.save:
        return saved_document_result(subject, metadata, result)
    result["document_id"] = document_id
    return result


@app.post(
    "/v1/documents/{document_id}/recompute",
    operation_id="recompute_document",
    tags=["FreeCAD"],
)
async def recompute_document(
    document_id: str,
    subject: str = Depends(subject_dependency),
) -> dict[str, Any]:
    """Recomputa y guarda el documento, devolviendo los errores de estado detectados."""
    metadata = storage.get_document(subject, document_id)
    async with document_lock(subject, document_id):
        result = await run_worker(
            {"command": "recompute"},
            document=storage.document_source(subject, document_id),
            save=True,
        )
    return saved_document_result(subject, metadata, result)


@app.post(
    "/v1/documents/{document_id}/export",
    operation_id="export_document",
    tags=["FreeCAD"],
)
async def export_document(
    document_id: str,
    request: ExportDocumentRequest,
    subject: str = Depends(subject_dependency),
) -> dict[str, Any]:
    """Exporta STEP/STL/3MF/OBJ y publica el archivo como artefacto descargable."""
    metadata = storage.get_document(subject, document_id)
    filename = storage.safe_filename(request.filename, request.format)
    export_id, output_path = storage.new_export_path(subject, document_id, filename)
    async with document_lock(subject, document_id):
        result = await run_worker(
            {
                "command": "export",
                "format": request.format,
                "object_names": request.object_names,
            },
            document=storage.document_source(subject, document_id),
            export_to=output_path,
        )

    artifact = storage.register_artifact(
        artifact_id=export_id,
        subject=subject,
        document_id=document_id,
        path=output_path,
        name=filename,
        mime=storage.MIME_BY_FORMAT[request.format],
        kind=request.format,
    )
    metadata.setdefault("exports", []).append(
        {
            "artifact_id": export_id,
            "format": request.format,
            "name": filename,
            "file_size_bytes": result["export"]["file_size_bytes"],
            "sha256": result["export"]["sha256"],
        }
    )
    storage.save_document_metadata(subject, metadata)
    result.update({"document_id": document_id, "artifact": artifact})
    return result


def embed_subject(token: str, artifact_id: str) -> str:
    claims = verify_token(token)
    require_surface(claims, "preview")
    if str(claims.get("external_id") or "") != artifact_id:
        raise HTTPException(status_code=403, detail="El token pertenece a otro artefacto")
    return user_id(claims)


@app.get("/viewer/{artifact_id}", response_class=HTMLResponse, include_in_schema=False)
async def viewer(artifact_id: str, token: str = Query(...)) -> HTMLResponse:
    subject = embed_subject(token, artifact_id)
    record = storage.get_artifact(subject, artifact_id)
    name = html.escape(record["name"])
    href = html.escape(f"/artifacts/{artifact_id}/download?token={token}", quote=True)
    body = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name}</title><style>
body{{margin:0;background:#101418;color:#e9eef2;font:16px system-ui;display:grid;place-items:center;min-height:100vh}}
main{{max-width:680px;padding:32px}}.badge{{color:#75d0a7;text-transform:uppercase;letter-spacing:.12em;font-size:12px}}
h1{{overflow-wrap:anywhere}}p{{color:#aab6bf}}a{{display:inline-block;background:#75d0a7;color:#102018;padding:12px 18px;border-radius:8px;text-decoration:none;font-weight:700}}
code{{color:#dce6ec}}</style></head><body><main><div class="badge">FreeCAD · {html.escape(record["kind"])}</div>
<h1>{name}</h1><p>Documento <code>{html.escape(record["document_id"])}</code></p>
<p>El FCStd conserva la parametría. STEP es el formato CAD; STL, 3MF y OBJ son mallas.</p>
<a href="{href}" download="{name}">Descargar archivo</a></main></body></html>"""
    return HTMLResponse(body)


@app.get("/artifacts/{artifact_id}/download", include_in_schema=False)
async def download_artifact(artifact_id: str, token: str = Query(...)) -> FileResponse:
    subject = embed_subject(token, artifact_id)
    record = storage.get_artifact(subject, artifact_id)
    return FileResponse(
        record["file_path"],
        media_type=record["mime"],
        filename=record["name"],
    )
