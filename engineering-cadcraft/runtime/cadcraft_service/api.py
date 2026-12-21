from __future__ import annotations

import asyncio
import mimetypes
import os
from pathlib import Path
from typing import Any, Awaitable, TypeVar

from fastapi import Depends, FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles

from . import CADCRAFT_COMMIT, CADCRAFT_VERSION, __version__
from .bridge import BRIDGE_HTML
from .mcp import MCPError, MCPTimeoutError, StdioMCPClient
from .models import (
    CreateDrawingRequest,
    EditDrawingRequest,
    InspectDrawingRequest,
    RenderDrawingRequest,
)
from .operations import (
    DrawingError,
    SessionFactory,
    create_drawing,
    edit_drawing,
    inspect_drawing,
    redact_internal_paths,
    render_drawing,
)
from .security import require_surface, user_email, verify_token
from .settings import get_settings

mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("image/dxf", ".dxf")

app = FastAPI(
    title="Brain CADCraft 2D",
    version=__version__,
    description=(
        "Crea, edita, inspecciona y renderiza DXF con CADCraft MCP headless. "
        "Cada operación es temporal y el MVP no admite DWG."
    ),
)
app.state.mcp_session_factory = StdioMCPClient.session
bearer = HTTPBearer(auto_error=False)

# La aplicación estática no contiene documentos ni credenciales. El bridge y las
# tools sí validan el JWT. En una imagen Docker este directorio es el build WASM.
_static_dir = Path(
    os.environ.get(
        "CADCRAFT_STATIC_DIR", str(Path(__file__).resolve().parent.parent / "static")
    )
)
if _static_dir.is_dir():
    app.mount(
        "/app", StaticFiles(directory=_static_dir, html=True), name="cadcraft-web"
    )


def api_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
    claims = verify_token(credentials.credentials if credentials else "")
    require_surface(claims, "api")
    return user_email(claims)


def session_factory(request: Request) -> SessionFactory:
    return request.app.state.mcp_session_factory


T = TypeVar("T")


async def bounded(operation: Awaitable[T]) -> T:
    """Deadline total por operación, no 120 s multiplicados por cada comando."""
    try:
        return await asyncio.wait_for(
            operation, timeout=get_settings().operation_timeout_seconds
        )
    except TimeoutError as exc:
        raise DrawingError(
            504, "CADCraft agotó el tiempo total de la operación"
        ) from exc


@app.exception_handler(DrawingError)
async def drawing_error(_request: Request, exc: DrawingError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(MCPTimeoutError)
async def mcp_timeout(_request: Request, exc: MCPTimeoutError) -> JSONResponse:
    return JSONResponse(
        status_code=504, content={"detail": redact_internal_paths(str(exc))}
    )


@app.exception_handler(MCPError)
async def mcp_error(_request: Request, exc: MCPError) -> JSONResponse:
    detail = (
        f"CADCraft no pudo completar la operación: {redact_internal_paths(str(exc))}"
    )
    return JSONResponse(status_code=502, content={"detail": detail})


@app.exception_handler(RequestValidationError)
async def validation_error(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    # No devolver `input`: en un BrainFile podría repetir todo el base64.
    errors = [
        {"type": error.get("type"), "loc": error.get("loc"), "msg": error.get("msg")}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": errors})


@app.api_route("/health", methods=["GET", "HEAD"], include_in_schema=False)
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "version": __version__,
        "cadcraft_version": CADCRAFT_VERSION,
        "cadcraft_commit": CADCRAFT_COMMIT,
        "web_available": _static_dir.is_dir(),
        "formats": ["dxf"],
    }


@app.get("/bridge", include_in_schema=False, response_class=HTMLResponse)
def bridge(token: str = Query(min_length=1)) -> HTMLResponse:
    claims = verify_token(token)
    require_surface(claims, "preview", "editor")
    return HTMLResponse(
        BRIDGE_HTML,
        headers={
            "Cache-Control": "no-store",
            "Content-Security-Policy": (
                "default-src 'self'; script-src 'self' 'unsafe-inline'; "
                "style-src 'self' 'unsafe-inline'; frame-src 'self'; "
                "img-src 'self' data: blob:; font-src 'self' data:"
            ),
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "X-Content-Type-Options": "nosniff",
        },
    )


@app.post("/v1/drawings", operation_id="create_drawing", tags=["CADCraft 2D"])
async def create(
    payload: CreateDrawingRequest,
    request: Request,
    _email: str = Depends(api_user),
) -> dict[str, Any]:
    """Crea un DXF nuevo, ejecuta comandos CADCraft y devuelve bytes + inspección."""
    return await bounded(create_drawing(payload, session_factory(request)))


@app.post("/v1/drawings/edit", operation_id="edit_drawing", tags=["CADCraft 2D"])
async def edit(
    payload: EditDrawingRequest,
    request: Request,
    _email: str = Depends(api_user),
) -> dict[str, Any]:
    """Edita un DXF. Conserva external_id salvo que save_as cree una copia."""
    return await bounded(edit_drawing(payload, session_factory(request)))


@app.post("/v1/drawings/inspect", operation_id="inspect_drawing", tags=["CADCraft 2D"])
async def inspect(
    payload: InspectDrawingRequest,
    request: Request,
    _email: str = Depends(api_user),
) -> dict[str, Any]:
    """Inspecciona un DXF sin crear ni actualizar artefactos."""
    return await bounded(inspect_drawing(payload, session_factory(request)))


@app.post("/v1/drawings/render", operation_id="render_drawing", tags=["CADCraft 2D"])
async def render(
    payload: RenderDrawingRequest,
    request: Request,
    _email: str = Depends(api_user),
) -> dict[str, Any]:
    """Renderiza un DXF a PNG y devuelve además su inspección."""
    return await bounded(render_drawing(payload, session_factory(request)))
