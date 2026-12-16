from __future__ import annotations

import base64
import binascii
import datetime as dt
import hashlib
import io
import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Literal, Optional

import email_validator
import pypdfium2 as pdfium
from email_validator import EmailNotValidError, validate_email
from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator

from . import __version__, callbacks, convert, pages, pdfgen, storage
from . import nif as nif_utils
from .security import hash_token, new_link_token, require_surface, user_email, verify_token
from .settings import get_settings
from .validation import (
    FIELD_PREFIX,
    HIDDEN,
    DocumentError,
    FieldBox,
    SheetSlot,
    SignatureRejected,
    Slot,
    describe,
    finalize,
    has_signature_field,
    load_trust,
    prepare_document,
    verify_signed_revision,
)

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
PAGE_RENDER_SCALE = 1.5
# Los tests sustituyen la TSA por una local; en producción se usa DOCSIGN_TSA_URL.
TIMESTAMPER = None
NO_STORE = {"Cache-Control": "no-store", "Referrer-Policy": "no-referrer", "X-Frame-Options": "DENY"}
CERT_FILTERS = (
    "filters.1=nonexpired:;issuer.rfc2254:(O=DIRECCION GENERAL DE LA POLICIA);keyusage.nonrepudiation:true\n"
    "filters.2=nonexpired:;issuer.rfc2254:(O=FNMT-RCM)\n"
)
# Formato Properties: «\n» dentro del valor es un salto de línea. El nombre sale de
# GIVENNAME/SURNAME porque el CN de los certificados FNMT incluye el NIF.
SIGNATURE_STAMP = (
    "layer2Text=Firmado digitalmente por $$GIVENNAME$$ $$SURNAME$$\\n"
    "Fecha: $$SIGNDATE=dd/MM/yyyy HH:mm$$\\nEmisor: $$ISSUERCN$$\n"
    "layer2FontFamily=1\n"
    "layer2FontSize=8\n"
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    storage.init()
    app.state.trust = load_trust(settings)
    yield


app = FastAPI(
    title="Brain Document Signature",
    version=__version__,
    description=(
        "Circuitos de firma electrónica de PDF con DNIe y certificados FNMT mediante "
        "AutoFirma. Cada firma se valida (PAdES, cadena DNIe/FNMT, revocación, NIF del "
        "firmante y huella de la versión firmada) y el documento final se sella (PAdES-LTA)."
    ),
    lifespan=lifespan,
)
if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
bearer = HTTPBearer(auto_error=False)
# Los directorios Active Directory usan con frecuencia dominios .local, que
# email_validator trata como reservados aunque no se compruebe la entrega.
email_validator.SPECIAL_USE_DOMAIN_NAMES = [d for d in email_validator.SPECIAL_USE_DOMAIN_NAMES if d != "local"]


# --- modelos ----------------------------------------------------------------

class BrainFile(BaseModel):
    """Fichero que Brain resuelve desde el workspace o un artefacto."""

    model_config = ConfigDict(json_schema_extra={"x-brain-file": True})

    filename: str = Field(min_length=1, max_length=255)
    mime_type: str = Field(default="application/octet-stream", max_length=200)
    content_base64: str = Field(min_length=1)


class SignatureBox(BaseModel):
    """Posición fija de la firma visible, en puntos PDF (A4 = 595 × 842) desde la esquina inferior izquierda."""

    page: int | None = Field(default=None, ge=1, description="Página (1 = primera); si se omite, la última")
    x: float = Field(ge=0, le=5000, description="Distancia al borde izquierdo, en puntos")
    y: float = Field(ge=0, le=5000, description="Distancia al borde inferior, en puntos")
    width: float = Field(default=180, ge=60, le=600)
    height: float = Field(default=60, ge=30, le=300)


class SignerSpec(BaseModel):
    email: str = Field(max_length=320)
    role: Literal["sign", "approve"] = Field(
        default="sign", description="sign = firma; approve = aprobación (también con certificado)"
    )
    nif: str | None = Field(
        default=None,
        description=(
            "NIF/NIE esperado. Solo para firmantes que no hayan vinculado su certificado en Brain "
            "(p. ej. externos); si se omite, se exige la vinculación previa."
        ),
    )
    box: SignatureBox | None = Field(
        default=None, description="Posición fija de su firma visible; tiene prioridad sobre placement"
    )

    @field_validator("email")
    @classmethod
    def _valid_email(cls, value: str) -> str:
        try:
            parsed = validate_email(value.strip(), check_deliverability=False, globally_deliverable=False)
        except EmailNotValidError as exc:
            raise ValueError(f"correo no válido: {exc}") from exc
        return parsed.normalized.lower()

    @field_validator("nif")
    @classmethod
    def _valid_nif(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        normalized = nif_utils.normalize(value)
        if not normalized:
            raise ValueError("NIF/NIE no válido")
        return normalized


class CreateSignatureRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    document: BrainFile
    signers: list[SignerSpec] = Field(min_length=1, max_length=20)
    ordered: bool = Field(default=True, description="true = cada firmante espera al anterior")
    message: str = Field(default="", max_length=2000, description="Texto que verán los firmantes")
    placement: Literal["signer", "signature_page"] = Field(
        default="signer",
        description=(
            "Dónde aparece la firma visible de quien no tenga box: signer = cada firmante marca la zona "
            "en AutoFirma al firmar; signature_page = Brain añade al final una hoja de firmas con un "
            "recuadro por firmante"
        ),
    )
    callback_url: str | None = Field(
        default=None,
        max_length=500,
        pattern=r"^https?://",
        description=(
            "Uso interno de Brain: URL a la que el servicio avisa (POST) cuando la solicitud se "
            "completa, se rechaza o se cancela. No la indiques al pedir una firma desde el chat."
        ),
    )


class VerifyRequest(BaseModel):
    document: BrainFile


class SignedSubmission(BaseModel):
    signed_pdf_base64: str = Field(min_length=1)


class Rejection(BaseModel):
    reason: str = Field(min_length=1, max_length=1000)


# --- dependencias -----------------------------------------------------------

def api_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
    claims = verify_token(credentials.credentials if credentials else "")
    require_surface(claims, "api")
    return user_email(claims)


def public_base(request: Request) -> str:
    return get_settings().public_url or str(request.base_url).rstrip("/")


def _trust(request: Request):
    return request.app.state.trust


def _load_request(conn, request_id: str) -> dict[str, Any]:
    if not storage.REQUEST_ID.fullmatch(request_id):
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    found = storage.get_request(conn, request_id)
    if not found:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    return found


def _visible_to(request: dict[str, Any], email: str) -> bool:
    return request["owner"] == email or any(s["email"] == email for s in request["signers"])


def _summary(request: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": request["id"],
        "title": request["title"],
        "status": request["status"],
        "owner": request["owner"],
        "filename": request["filename"],
        "ordered": request["ordered"],
        "revision": request["revision"],
        "created_at": request["created_at"],
        "completed_at": request["completed_at"],
        "warnings": request["warnings"],
        "next_signer": next((s["email"] for s in request["signers"] if s["status"] == "pending"), None)
        if request["status"] == "pending"
        else None,
        "signers": [
            {
                "position": s["position"],
                "email": s["email"],
                "role": s["role"],
                "status": s["status"],
                "signed_at": s["signed_at"],
                "reason": s["reason"],
                "signer": s["evidence"],
            }
            for s in request["signers"]
        ],
    }


def _link(conn, base: str, request_id: str, position: int) -> dict[str, str]:
    token, token_hash = new_link_token()
    expires = storage.add_link(conn, token_hash, request_id, position, get_settings().link_ttl_hours)
    return {"sign_url": f"{base}/sign/{token}", "expires_at": expires}


def _artifact(request: dict[str, Any]) -> dict[str, Any]:
    return {
        "handler": "docsign",
        "external_id": request["id"],
        "mime": "application/pdf",
        "name": request["filename"],
        "uri": f"docsign://{request['id']}",
        "description": f"Circuito de firma: {request['title']}",
    }


def _decode_pdf(content_base64: str) -> bytes:
    try:
        data = base64.b64decode(content_base64, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(status_code=400, detail="El PDF firmado no es base64 válido") from exc
    if len(data) > get_settings().max_bytes:
        raise HTTPException(status_code=413, detail="El PDF firmado supera el tamaño máximo")
    return data


# --- salud ------------------------------------------------------------------

@app.api_route("/health", methods=["GET", "HEAD"], include_in_schema=False)
def health() -> dict[str, Any]:
    settings = get_settings()
    return {
        "status": "ok",
        "version": __version__,
        "tsa": bool(settings.tsa_url),
        "revocation_mode": settings.revocation_mode,
        "min_level": settings.min_level,
    }


# --- tools (Brain firma cada llamada con el email del usuario) -------------

@app.get("/v1/profile", operation_id="get_my_signature_profile", tags=["Firma"])
def get_my_signature_profile(email: str = Depends(api_user)) -> dict[str, Any]:
    """Estado de vinculación del certificado del usuario actual."""
    with storage.connect() as conn:
        signer = storage.get_signer(conn, email)
    if not signer:
        return {
            "email": email,
            "enrolled": False,
            "hint": "Llama a start_enrollment para vincular el DNIe o el certificado FNMT.",
        }
    return {
        "email": email,
        "enrolled": True,
        "nif_hint": signer["nif_hint"],
        "name": signer["name"],
        "issuer": signer["issuer"],
        "level": signer["level"],
        "enrolled_at": signer["enrolled_at"],
    }


@app.post("/v1/enrollments", operation_id="start_enrollment", tags=["Firma"])
def start_enrollment(request: Request, email: str = Depends(api_user)) -> dict[str, Any]:
    """Crea un enlace para que el usuario firme un documento de vinculación con su
    certificado; al firmarlo, su NIF queda asociado a su usuario de Brain."""
    settings = get_settings()
    token, token_hash = new_link_token()
    created = storage.now()
    expires = storage.iso(created + dt.timedelta(minutes=settings.enroll_ttl_minutes))
    challenge = pdfgen.text_pdf(
        "Vinculación de certificado con Brain",
        [
            f"Usuario de Brain: {email}",
            f"Fecha: {storage.iso(created)}",
            f"Código de vinculación: {token_hash[:16]}",
            "Al firmar este documento declaro que el certificado con el que firmo es mío y "
            "autorizo que Brain asocie su NIF a mi usuario para verificar mis firmas futuras.",
        ],
    )
    storage.write_bytes(storage.enrollment_path(token_hash), prepare_document(challenge, [HIDDEN]))
    with storage.connect() as conn:
        conn.execute(
            "INSERT INTO enrollments (token_hash, email, expires_at) VALUES (?, ?, ?)",
            (token_hash, email, expires),
        )
    return {
        "enroll_url": f"{public_base(request)}/enroll/{token}",
        "expires_at": expires,
        "instructions": "Abre el enlace en tu navegador con AutoFirma instalado y firma con tu DNIe o certificado FNMT.",
    }


@app.post("/v1/requests", operation_id="create_signature_request", tags=["Firma"])
def create_signature_request(
    body: CreateSignatureRequest, request: Request, email: str = Depends(api_user)
) -> dict[str, Any]:
    """Inicia un circuito de firma. Convierte a PDF si hace falta, fija la versión
    exacta que se firmará y devuelve un enlace de firma por firmante."""
    emails = [str(s.email).lower() for s in body.signers]
    if len(set(emails)) != len(emails):
        raise HTTPException(status_code=422, detail="Hay firmantes repetidos")
    try:
        data = convert.decode(body.document.content_base64)
        pdf, filename = convert.to_pdf(body.document.filename, data)
        slots = [
            _slot(body.placement, position, spec, signer_email)
            for position, (spec, signer_email) in enumerate(zip(body.signers, emails), start=1)
        ]
        prepared = prepare_document(pdf, slots, body.title)
    except DocumentError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    settings = get_settings()
    request_id = storage.new_request_id()
    created = storage.iso(storage.now())
    storage.write_bytes(storage.revision_path(request_id, 0), prepared)
    base = public_base(request)
    warnings = []
    links = []
    with storage.connect() as conn:
        conn.execute(
            """INSERT INTO requests (id, title, owner, message, status, filename, source_sha256, revision,
                 ordered, warnings, created_at, updated_at, callback_url)
               VALUES (?, ?, ?, ?, 'pending', ?, ?, 0, ?, '[]', ?, ?, ?)""",
            (
                request_id,
                body.title,
                email,
                body.message,
                filename,
                _sha256(prepared),
                int(body.ordered),
                created,
                created,
                body.callback_url,
            ),
        )
        for position, (spec, signer_email) in enumerate(zip(body.signers, emails), start=1):
            expected = nif_utils.digest(spec.nif, settings.nif_pepper) if spec.nif else None
            conn.execute(
                """INSERT INTO request_signers (request_id, position, email, role, expected_nif_hmac,
                     expected_nif_hint, status) VALUES (?, ?, ?, ?, ?, ?, 'pending')""",
                (
                    request_id,
                    position,
                    signer_email,
                    spec.role,
                    expected,
                    nif_utils.hint(spec.nif) if spec.nif else None,
                ),
            )
            if not expected and not storage.get_signer(conn, signer_email):
                warnings.append(
                    f"{signer_email} aún no ha vinculado su DNIe o certificado FNMT en Brain; "
                    "debe hacerlo antes de firmar, o indica su NIF al crear la solicitud"
                )
            links.append({"position": position, "email": signer_email, **_link(conn, base, request_id, position)})
        storage.touch(conn, request_id, warnings=json.dumps(warnings, ensure_ascii=False))
        created_request = storage.get_request(conn, request_id)
    return {
        "request": _summary(created_request),
        "signing_links": links,
        "artifact": _artifact(created_request),
        "note": "Envía a cada firmante su enlace. Con orden secuencial, solo puede firmar quien tenga el turno.",
    }


def _slot(placement: str, position: int, spec: SignerSpec, email: str) -> Slot:
    if spec.box:
        return FieldBox(spec.box.page, spec.box.x, spec.box.y, spec.box.width, spec.box.height)
    if placement == "signature_page":
        return SheetSlot(f"{position}. {'Aprueba' if spec.role == 'approve' else 'Firma'}: {email}")
    return None


@app.get("/v1/requests", operation_id="list_signature_requests", tags=["Firma"])
def list_signature_requests(
    status: Literal["pending", "completed", "rejected", "cancelled"] | None = None,
    email: str = Depends(api_user),
) -> dict[str, Any]:
    """Solicitudes iniciadas por el usuario o en las que participa."""
    with storage.connect() as conn:
        found = [storage.get_request(conn, rid) for rid in storage.request_ids_for(conn, email)]
    items = [_summary(r) for r in found if r and (status is None or r["status"] == status)]
    return {"requests": items[:100], "total": len(items)}


@app.get("/v1/requests/{request_id}", operation_id="get_signature_request", tags=["Firma"])
def get_signature_request(request_id: str, email: str = Depends(api_user)) -> dict[str, Any]:
    with storage.connect() as conn:
        found = _load_request(conn, request_id)
    if not _visible_to(found, email):
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    return _summary(found)


@app.get("/v1/pending", operation_id="get_my_pending_signatures", tags=["Firma"])
def get_my_pending_signatures(request: Request, email: str = Depends(api_user)) -> dict[str, Any]:
    """Documentos que el usuario puede firmar ahora, con un enlace de firma nuevo."""
    base = public_base(request)
    items = []
    with storage.connect() as conn:
        for rid in storage.request_ids_for(conn, email):
            found = storage.get_request(conn, rid)
            for signer in found["signers"]:
                if signer["email"] == email and storage.can_sign_now(found, signer["position"]):
                    items.append(
                        {
                            "request_id": rid,
                            "title": found["title"],
                            "owner": found["owner"],
                            "role": signer["role"],
                            **_link(conn, base, rid, signer["position"]),
                        }
                    )
    return {"pending": items}


class LinksRequest(BaseModel):
    position: int | None = Field(default=None, ge=1, description="Firmante concreto; si se omite, todos los pendientes")


@app.post("/v1/requests/{request_id}/links", operation_id="create_signing_links", tags=["Firma"])
def create_signing_links(
    request_id: str, body: LinksRequest, request: Request, email: str = Depends(api_user)
) -> dict[str, Any]:
    """Genera enlaces nuevos para los firmantes pendientes (solo quien inició la solicitud)."""
    base = public_base(request)
    with storage.connect() as conn:
        found = _load_request(conn, request_id)
        if found["owner"] != email:
            raise HTTPException(status_code=403, detail="Solo quien inició la solicitud puede generar enlaces")
        if found["status"] != "pending":
            raise HTTPException(status_code=409, detail="La solicitud ya no está pendiente")
        links = [
            {"position": s["position"], "email": s["email"], **_link(conn, base, request_id, s["position"])}
            for s in found["signers"]
            if s["status"] == "pending" and (body.position is None or s["position"] == body.position)
        ]
    return {"signing_links": links}


@app.post("/v1/requests/{request_id}/cancel", operation_id="cancel_signature_request", tags=["Firma"])
def cancel_signature_request(request_id: str, email: str = Depends(api_user)) -> dict[str, Any]:
    with storage.request_lock(request_id), storage.connect() as conn:
        found = _load_request(conn, request_id)
        if found["owner"] != email:
            raise HTTPException(status_code=403, detail="Solo quien inició la solicitud puede cancelarla")
        if found["status"] != "pending":
            raise HTTPException(status_code=409, detail="La solicitud ya no está pendiente")
        storage.touch(conn, request_id, status="cancelled")
        conn.execute("DELETE FROM links WHERE request_id = ?", (request_id,))
        found = storage.get_request(conn, request_id)
    callbacks.notify(found)
    return _summary(found)


@app.post("/v1/verify", operation_id="verify_pdf_signatures", tags=["Firma"])
def verify_pdf_signatures(body: VerifyRequest, request: Request, _email: str = Depends(api_user)) -> dict[str, Any]:
    """Informe de las firmas y sellos de cualquier PDF (confianza: DNIe y FNMT)."""
    try:
        data = convert.decode(body.document.content_base64)
    except DocumentError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if not data.startswith(b"%PDF-"):
        raise HTTPException(status_code=422, detail="El documento no es un PDF")
    report = describe(data, _trust(request), get_settings())
    report["filename"] = body.document.filename
    return report


# --- vinculación (página pública con token de un solo uso) -----------------

def _spent_link_page(detail: str) -> HTMLResponse:
    # Los enlaces se borran al usarse, así que no se distingue un enlace usado de uno caducado.
    return HTMLResponse(
        pages.message("Enlace ya utilizado o caducado", detail), status_code=410, headers=NO_STORE
    )


def _enrollment(token: str) -> dict[str, Any]:
    with storage.connect() as conn:
        row = conn.execute("SELECT * FROM enrollments WHERE token_hash = ?", (hash_token(token),)).fetchone()
    if not row or row["used_at"] or row["expires_at"] < storage.iso(storage.now()):
        raise HTTPException(status_code=404, detail="Enlace de vinculación no válido o caducado")
    return dict(row)


@app.get("/enroll/{token}", response_class=HTMLResponse, include_in_schema=False)
def enroll_view(token: str) -> HTMLResponse:
    try:
        enrollment = _enrollment(token)
    except HTTPException:
        return _spent_link_page(
            "Si ya vinculaste tu certificado, no tienes que hacer nada más. Si no, pide a Brain un enlace nuevo."
        )
    cfg = {
        "documentUrl": f"/enroll/{token}/document.pdf",
        "submitUrl": f"/enroll/{token}/submit",
        "params": _autofirma_params(1, "Vinculación de certificado con Brain", has_field=True),
    }
    return HTMLResponse(pages.enroll_page(enrollment["email"], cfg), headers=NO_STORE)


@app.get("/enroll/{token}/document.pdf", include_in_schema=False)
def enroll_document(token: str) -> FileResponse:
    enrollment = _enrollment(token)
    return FileResponse(
        storage.enrollment_path(enrollment["token_hash"]),
        media_type="application/pdf",
        headers={**NO_STORE, "X-Frame-Options": "SAMEORIGIN"},
    )


@app.post("/enroll/{token}/submit", include_in_schema=False)
def enroll_submit(token: str, body: SignedSubmission, request: Request) -> JSONResponse:
    enrollment = _enrollment(token)
    settings = get_settings()
    challenge = storage.enrollment_path(enrollment["token_hash"]).read_bytes()
    try:
        evidence = verify_signed_revision(challenge, _decode_pdf(body.signed_pdf_base64), _trust(request), settings)
    except SignatureRejected as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    with storage.connect() as conn:
        updated = conn.execute(
            "UPDATE enrollments SET used_at = ? WHERE token_hash = ? AND used_at IS NULL",
            (storage.iso(storage.now()), enrollment["token_hash"]),
        ).rowcount
        if not updated:
            raise HTTPException(status_code=409, detail="El enlace ya se ha usado")
        storage.upsert_signer(
            conn,
            email=enrollment["email"],
            nif_hmac=nif_utils.digest(evidence.nif, settings.nif_pepper),
            nif_hint=nif_utils.hint(evidence.nif),
            name=evidence.name,
            issuer=evidence.issuer,
            level=evidence.level,
            cert_sha256=evidence.cert_sha256,
            enrolled_at=storage.iso(storage.now()),
        )
    return JSONResponse(
        {
            "message": f"Certificado vinculado: {evidence.name} (NIF {nif_utils.hint(evidence.nif)}). Ya puedes cerrar esta página.",
            "nif_hint": nif_utils.hint(evidence.nif),
            "level": evidence.level,
        },
        headers=NO_STORE,
    )


# --- firma (página pública con enlace del firmante) -------------------------

def _resolve_sign_link(token: str) -> tuple[str, int]:
    with storage.connect() as conn:
        resolved = storage.resolve_link(conn, hash_token(token))
    if not resolved:
        raise HTTPException(status_code=404, detail="Enlace de firma no válido o caducado")
    return resolved


def _autofirma_params(position: int, reason: str, *, has_field: bool) -> str:
    """Con campo previo AutoFirma lo rellena (visible si tiene recuadro); sin él, el firmante
    marca la zona en la vista previa. AutoFirma ignora esa zona si también recibe ``signatureField``."""
    placement = f"signatureField={FIELD_PREFIX}{position}\n" if has_field else "visibleSignature=want\n"
    return (
        f"{placement}"
        "alwaysCreateRevision=true\n"
        "compressPdf=false\n"
        f"signReason={reason.replace(chr(10), ' ')}\n"
        f"{SIGNATURE_STAMP}"
        f"{CERT_FILTERS}"
    )


@app.get("/sign/{token}", response_class=HTMLResponse, include_in_schema=False)
def sign_view(token: str) -> HTMLResponse:
    try:
        request_id, position = _resolve_sign_link(token)
    except HTTPException:
        return _spent_link_page(
            "Si ya firmaste o rechazaste el documento, no tienes que hacer nada más; puedes consultar su "
            "estado en Brain. Si no, pide a Brain un enlace nuevo."
        )
    with storage.connect() as conn:
        found = _load_request(conn, request_id)
        signer = found["signers"][position - 1]
        enrolled = storage.get_signer(conn, signer["email"])
    if found["status"] != "pending":
        label = pages.STATUS_LABEL.get(found["status"], found["status"])
        return HTMLResponse(pages.message(found["title"], f"La solicitud está {label.lower()}."), headers=NO_STORE)
    if signer["status"] != "pending":
        return HTMLResponse(pages.message(found["title"], "Ya has respondido a esta solicitud."), headers=NO_STORE)
    if not storage.can_sign_now(found, position):
        return HTMLResponse(
            pages.message(found["title"], "Aún no es tu turno: firmarás cuando lo hagan los anteriores."),
            headers=NO_STORE,
        )
    notice = ""
    if not signer["expected_nif_hmac"] and not enrolled:
        notice = (
            "Tu certificado no está vinculado a tu usuario de Brain. Pídele a Brain que lo vincule "
            "(\"vincula mi DNIe\") y vuelve a esta página."
        )
    reason = "Aprobado" if signer["role"] == "approve" else "Firma"
    current = storage.revision_path(request_id, found["revision"]).read_bytes()
    has_field = has_signature_field(current, f"{FIELD_PREFIX}{position}")
    cfg = {
        "documentUrl": f"/sign/{token}/document.pdf",
        "submitUrl": f"/sign/{token}/submit",
        "rejectUrl": f"/sign/{token}/reject",
        "params": _autofirma_params(position, f"{reason}: {found['title']}", has_field=has_field),
        "choosePlacement": not has_field,
    }
    return HTMLResponse(pages.sign_page(found, signer, cfg, notice), headers=NO_STORE)


@app.get("/sign/{token}/document.pdf", include_in_schema=False)
def sign_document(token: str) -> FileResponse:
    request_id, _position = _resolve_sign_link(token)
    with storage.connect() as conn:
        found = _load_request(conn, request_id)
    return FileResponse(
        storage.revision_path(request_id, found["revision"]),
        media_type="application/pdf",
        headers={**NO_STORE, "X-Frame-Options": "SAMEORIGIN"},
    )


@app.post("/sign/{token}/submit", include_in_schema=False)
def sign_submit(token: str, body: SignedSubmission, request: Request) -> JSONResponse:
    request_id, position = _resolve_sign_link(token)
    settings = get_settings()
    signed = _decode_pdf(body.signed_pdf_base64)
    with storage.request_lock(request_id):
        with storage.connect() as conn:
            found = _load_request(conn, request_id)
            signer = found["signers"][position - 1]
            enrolled = storage.get_signer(conn, signer["email"])
        if not storage.can_sign_now(found, position):
            raise HTTPException(status_code=409, detail="Esta firma ya no está pendiente o no es tu turno")
        expected = signer["expected_nif_hmac"] or (enrolled or {}).get("nif_hmac")
        if not expected:
            raise HTTPException(
                status_code=409,
                detail="Tu certificado no está vinculado a tu usuario de Brain; vincúlalo antes de firmar",
            )
        previous = storage.revision_path(request_id, found["revision"]).read_bytes()
        try:
            evidence = verify_signed_revision(previous, signed, _trust(request), settings)
        except SignatureRejected as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        if nif_utils.digest(evidence.nif, settings.nif_pepper) != expected:
            raise HTTPException(
                status_code=422,
                detail=f"El certificado (NIF {nif_utils.hint(evidence.nif)}) no corresponde a {signer['email']}",
            )

        revision = found["revision"] + 1
        storage.write_bytes(storage.revision_path(request_id, revision), signed)
        signed_at = storage.iso(storage.now())
        with storage.connect() as conn:
            conn.execute(
                """UPDATE request_signers SET status = 'signed', signed_at = ?, evidence = ?
                   WHERE request_id = ? AND position = ?""",
                (signed_at, json.dumps(evidence.public(), ensure_ascii=False), request_id, position),
            )
            storage.touch(conn, request_id, revision=revision)
            conn.execute("DELETE FROM links WHERE request_id = ? AND position = ?", (request_id, position))
            found = storage.get_request(conn, request_id)

        if storage.next_position(found) is not None:
            callbacks.notify(found)
            return JSONResponse(
                {
                    "message": "Firma verificada y registrada. Ya puedes cerrar esta página.",
                    "status": "pending",
                    "signers": pages.signer_states(found),
                },
                headers=NO_STORE,
            )
        final, warnings = finalize(signed, _trust(request), settings, TIMESTAMPER)
        storage.write_bytes(storage.request_dir(request_id) / "final.pdf", final)
        report = describe(final, _trust(request), settings)
        storage.write_bytes(
            storage.request_dir(request_id) / "report.json",
            json.dumps(report, ensure_ascii=False, indent=2).encode(),
        )
        with storage.connect() as conn:
            storage.touch(
                conn,
                request_id,
                status="completed",
                completed_at=storage.iso(storage.now()),
                warnings=json.dumps(found["warnings"] + warnings, ensure_ascii=False),
            )
            conn.execute("DELETE FROM links WHERE request_id = ?", (request_id,))
            found = storage.get_request(conn, request_id)
    callbacks.notify(found)
    return JSONResponse(
        {
            "message": "Firma verificada. Era la última: el documento está completo y sellado.",
            "status": "completed",
            "warnings": warnings,
            "signers": pages.signer_states(found),
        },
        headers=NO_STORE,
    )


@app.post("/sign/{token}/reject", include_in_schema=False)
def sign_reject(token: str, body: Rejection) -> JSONResponse:
    request_id, position = _resolve_sign_link(token)
    with storage.request_lock(request_id), storage.connect() as conn:
        found = _load_request(conn, request_id)
        if not storage.can_sign_now(found, position):
            raise HTTPException(status_code=409, detail="Esta firma ya no está pendiente o no es tu turno")
        conn.execute(
            """UPDATE request_signers SET status = 'rejected', signed_at = ?, reason = ?
               WHERE request_id = ? AND position = ?""",
            (storage.iso(storage.now()), body.reason, request_id, position),
        )
        storage.touch(conn, request_id, status="rejected")
        conn.execute("DELETE FROM links WHERE request_id = ?", (request_id,))
        found = storage.get_request(conn, request_id)
    callbacks.notify(found)
    return JSONResponse(
        {"message": "Rechazo registrado. Se ha detenido el circuito.", "signers": pages.signer_states(found)},
        headers=NO_STORE,
    )


# --- visor del artefacto (token preview de Brain) ---------------------------

def _preview_request(token: str, request_id: str, *, download: bool = False) -> dict[str, Any]:
    claims = verify_token(token)
    if not (download and claims.get("surface") == "download"):
        require_surface(claims, "preview")
    if str(claims.get("external_id") or "") != request_id:
        raise HTTPException(status_code=403, detail="El token pertenece a otro artefacto")
    with storage.connect() as conn:
        found = _load_request(conn, request_id)
    if not _visible_to(found, user_email(claims)):
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    return found


@app.get("/viewer/{request_id}", response_class=HTMLResponse, include_in_schema=False)
def viewer(request_id: str, token: str = Query(...)) -> HTMLResponse:
    found = _preview_request(token, request_id)
    path, _ = _pdf_version(found, None)
    pdf = pdfium.PdfDocument(str(path))
    try:
        page_count = len(pdf)
    finally:
        pdf.close()
    return HTMLResponse(
        pages.viewer_page(found, token, page_count), headers={"Cache-Control": "no-store"}
    )


PdfVersion = Optional[Literal["final", "current", "original"]]


def _pdf_version(found: dict[str, Any], version: PdfVersion) -> tuple[Path, str]:
    """Ruta y nombre del PDF. Sin ``version``: el firmado si el circuito terminó; si no, la revisión actual."""
    request_id = found["id"]
    version = version or ("final" if found["status"] == "completed" else "current")
    if version == "final":
        if found["status"] != "completed":
            raise HTTPException(status_code=409, detail="El circuito aún no ha terminado")
        name = found["filename"].removesuffix(".pdf") + "-firmado.pdf"
        return storage.request_dir(request_id) / "final.pdf", name
    if version == "original":
        return storage.revision_path(request_id, 0), found["filename"]
    return storage.revision_path(request_id, found["revision"]), found["filename"]


@app.get("/requests/{request_id}/download", include_in_schema=False)
def download(request_id: str, token: str = Query(...), version: PdfVersion = None) -> FileResponse:
    found = _preview_request(token, request_id, download=True)
    path, name = _pdf_version(found, version)
    return FileResponse(path, media_type="application/pdf", filename=name, headers={"Cache-Control": "no-store"})


@app.get("/requests/{request_id}/pages/{page}.png", include_in_schema=False)
def page_image(request_id: str, page: int, token: str = Query(...), version: PdfVersion = None) -> Response:
    """Página renderizada en el servidor: Chrome no muestra PDF dentro de un iframe con sandbox."""
    found = _preview_request(token, request_id)
    path, _ = _pdf_version(found, version)
    pdf = pdfium.PdfDocument(str(path))
    # El sello visible de la firma es un widget de formulario; sin init_forms no se pinta.
    pdf.init_forms()
    try:
        if not 1 <= page <= len(pdf):
            raise HTTPException(status_code=404, detail="Página fuera de rango")
        image = pdf[page - 1].render(scale=PAGE_RENDER_SCALE).to_pil()
    finally:
        pdf.close()
    buf = io.BytesIO()
    image.save(buf, format="PNG", optimize=True)
    return Response(buf.getvalue(), media_type="image/png", headers={"Cache-Control": "no-store"})


@app.get("/requests/{request_id}/report", include_in_schema=False)
def report(request_id: str, token: str = Query(...)) -> JSONResponse:
    found = _preview_request(token, request_id)
    path = storage.request_dir(request_id) / "report.json"
    if found["status"] != "completed" or not path.is_file():
        raise HTTPException(status_code=409, detail="El circuito aún no ha terminado")
    return JSONResponse(json.loads(path.read_text()), headers={"Cache-Control": "no-store"})


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
