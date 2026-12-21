from __future__ import annotations

import base64
import binascii
import json
import re
import uuid
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, AsyncIterator, Callable

from .mcp import MCPBackend
from .models import (
    BrainFile,
    CreateDrawingRequest,
    EditDrawingRequest,
    InspectDrawingRequest,
    RenderDrawingRequest,
)
from .settings import get_settings

DXF_MIME = "image/dxf"
SessionFactory = Callable[[Path], AbstractAsyncContextManager[MCPBackend]]
_ABSOLUTE_PATH = re.compile(r"(?<![\w:])/(?:[^\s/]+/)*[^\s/]+")


class DrawingError(RuntimeError):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


@asynccontextmanager
async def isolated_session(
    factory: SessionFactory,
) -> AsyncIterator[tuple[MCPBackend, Path]]:
    """Un directorio y un proceso MCP por operación; ambos se liberan siempre."""
    with TemporaryDirectory(prefix="cadcraft-") as temporary:
        root = Path(temporary)
        async with factory(root) as backend:
            yield backend, root


def dxf_name(name: str, *, add_extension: bool = False) -> str:
    name = name.strip()
    if not name or name in {".", ".."} or "/" in name or "\\" in name or "\x00" in name:
        raise DrawingError(422, "El nombre debe ser un fichero simple, sin rutas")
    suffix = Path(name).suffix
    if not suffix and add_extension:
        name += ".dxf"
    elif suffix.lower() != ".dxf":
        raise DrawingError(
            422, "Formato no admitido: este MVP solo acepta ficheros .dxf"
        )
    if len(name) > 255:
        raise DrawingError(422, "El nombre del DXF supera 255 caracteres")
    return name


def decode_document(document: BrainFile) -> tuple[str, bytes]:
    name = dxf_name(document.filename)
    try:
        data = base64.b64decode(document.content_base64, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise DrawingError(400, "content_base64 no es base64 válido") from exc
    if not data:
        raise DrawingError(422, "El DXF está vacío")
    if len(data) > get_settings().max_bytes:
        raise DrawingError(413, "El documento supera el límite de 25 MB")
    return name, data


def _read_dxf(path: Path) -> bytes:
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise DrawingError(502, "CADCraft no generó el DXF de salida") from exc
    if not data:
        raise DrawingError(502, "CADCraft generó un DXF vacío")
    if len(data) > get_settings().max_bytes:
        raise DrawingError(413, "El DXF generado supera el límite de 25 MB")
    return data


def redact_internal_paths(value: str) -> str:
    """Los errores pueden citar el TemporaryDirectory; nunca llega al llamador."""
    return _ABSOLUTE_PATH.sub("[ruta interna]", value)[:4000]


def _public(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _public(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_public(item) for item in value]
    if isinstance(value, str):
        return redact_internal_paths(value)
    return value


def _json_content(content: list[dict[str, Any]], tool: str) -> Any:
    block = next((item for item in content if item.get("type") == "text"), None)
    if block is None or not isinstance(block.get("text"), str):
        raise DrawingError(502, f"CADCraft no devolvió JSON para {tool}")
    try:
        return json.loads(block["text"])
    except json.JSONDecodeError as exc:
        raise DrawingError(502, f"CADCraft devolvió JSON inválido para {tool}") from exc


async def _inspect(
    backend: MCPBackend, *, entities: bool = False, limit: int = 100
) -> Any:
    content = await backend.call(
        "inspect_drawing", {"entities": entities, "limit": limit}
    )
    return _public(_json_content(content, "inspect_drawing"))


async def _execute(backend: MCPBackend, commands) -> None:
    if len(commands) > get_settings().max_commands:
        raise DrawingError(422, "La lista supera el máximo de 100 comandos")
    for item in commands:
        await backend.call("execute", {"command": item.command, "params": item.params})


def _artifact(
    name: str, data: bytes, external_id: str, description: str, artifact_id: str
) -> dict[str, Any]:
    return {
        "handler": "cadcraft",
        "external_id": external_id,
        "artifact_id": artifact_id,
        "name": name,
        "mime": DXF_MIME,
        "description": description,
        "content_base64": base64.b64encode(data).decode("ascii"),
    }


async def create_drawing(
    payload: CreateDrawingRequest, factory: SessionFactory
) -> dict[str, Any]:
    name = dxf_name(payload.name, add_extension=True)
    drawing_id = str(uuid.uuid4())
    async with isolated_session(factory) as (backend, root):
        await backend.call("new_drawing", {"metric": payload.metric})
        await _execute(backend, payload.commands)
        inspection = await _inspect(backend)
        output = root / "drawing.dxf"
        await backend.call("save", {"path": str(output)})
        data = _read_dxf(output)
    return {
        "inspection": inspection,
        "artifact": _artifact(
            name, data, drawing_id, "Dibujo DXF creado con CADCraft", drawing_id
        ),
    }


async def edit_drawing(
    payload: EditDrawingRequest, factory: SessionFactory
) -> dict[str, Any]:
    original_name, source_data = decode_document(payload.document)
    output_name = (
        dxf_name(payload.save_as, add_extension=True)
        if payload.save_as
        else original_name
    )
    if payload.document.handler not in {None, "", "cadcraft"}:
        raise DrawingError(422, "El documento de origen no pertenece a CADCraft")
    drawing_id = (
        str(uuid.uuid4())
        if payload.save_as
        else payload.document.artifact_id or str(uuid.uuid4())
    )
    external_id = (
        drawing_id if payload.save_as else payload.document.external_id or drawing_id
    )
    async with isolated_session(factory) as (backend, root):
        source = root / "source.dxf"
        source.write_bytes(source_data)
        await backend.call("open", {"path": str(source)})
        await _execute(backend, payload.commands)
        inspection = await _inspect(backend)
        output = root / "drawing.dxf"
        await backend.call("save", {"path": str(output)})
        data = _read_dxf(output)
    return {
        "inspection": inspection,
        "artifact": _artifact(
            output_name,
            data,
            external_id,
            "Dibujo DXF editado con CADCraft",
            drawing_id,
        ),
    }


async def inspect_drawing(
    payload: InspectDrawingRequest, factory: SessionFactory
) -> dict[str, Any]:
    _name, source_data = decode_document(payload.document)
    async with isolated_session(factory) as (backend, root):
        source = root / "source.dxf"
        source.write_bytes(source_data)
        await backend.call("open", {"path": str(source)})
        inspection = await _inspect(
            backend, entities=payload.entities, limit=payload.limit
        )
    return {"inspection": inspection}


async def render_drawing(
    payload: RenderDrawingRequest, factory: SessionFactory
) -> dict[str, Any]:
    name, source_data = decode_document(payload.document)
    async with isolated_session(factory) as (backend, root):
        source = root / "source.dxf"
        source.write_bytes(source_data)
        await backend.call("open", {"path": str(source)})
        inspection = await _inspect(backend)
        arguments: dict[str, Any] = {
            "width": payload.width,
            "background": payload.background,
        }
        if payload.height is not None:
            arguments["height"] = payload.height
        content = await backend.call("render", arguments)
        image = next(
            (
                item
                for item in content
                if item.get("type") == "image" and item.get("mimeType") == "image/png"
            ),
            None,
        )
        if image is None or not isinstance(image.get("data"), str):
            raise DrawingError(502, "CADCraft no devolvió una imagen PNG")
        try:
            png = base64.b64decode(image["data"], validate=True)
        except (binascii.Error, ValueError) as exc:
            raise DrawingError(502, "CADCraft devolvió PNG en base64 inválido") from exc
        if not png.startswith(b"\x89PNG\r\n\x1a\n"):
            raise DrawingError(502, "CADCraft devolvió una imagen que no es PNG")
        if len(png) > get_settings().max_bytes:
            raise DrawingError(413, "El PNG generado supera el límite de 25 MB")
    return {
        "inspection": inspection,
        "artifact": {
            "handler": "image",
            "external_id": str(uuid.uuid4()),
            "name": f"{Path(name).stem}.png",
            "mime": "image/png",
            "description": f"Vista renderizada de {name}",
            "content_base64": base64.b64encode(png).decode("ascii"),
        },
    }
