"""Validación PAdES de cada revisión firmada y cierre PAdES-LTA con pyHanko.

Cada firma se acepta solo si el PDF subido es una revisión incremental exacta de
la versión enviada a firmar, añade una única firma, esa revisión no cambia el
contenido (análisis de diferencias de pyHanko), todas las firmas siguen intactas
y el certificado encadena con las raíces fijadas (DNIe/FNMT) sin estar revocado.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal, Sequence

from asn1crypto import core, pem
from asn1crypto import x509 as asn1_x509
from cryptography import x509
from pyhanko.pdf_utils import generic
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.pdf_utils.reader import HistoricalResolver, PdfFileReader, RawPdfPath
from pyhanko.pdf_utils.writer import copy_into_new_writer
from pyhanko.sign import fields, signers
from pyhanko.sign.diff_analysis import DEFAULT_DIFF_POLICY, ModificationLevel, StandardDiffPolicy
from pyhanko.sign.diff_analysis.policy_api import SuspiciousModification
from pyhanko.sign.diff_analysis.rules_api import Context, ReferenceUpdate, WhitelistRule
from pyhanko.sign.timestamps import HTTPTimeStamper, TimeStamper
from pyhanko.sign.validation import add_validation_info, validate_pdf_signature, validate_pdf_timestamp
from pyhanko_certvalidator import ValidationContext

from . import nif as nif_utils
from . import pdfgen
from .settings import LEVELS, Settings

FIELD_PREFIX = "docsign_"
QC_STATEMENTS = x509.ObjectIdentifier("1.3.6.1.5.5.7.1.3")
QC_COMPLIANCE = "0.4.0.1862.1.1"
QC_SSCD = "0.4.0.1862.1.4"
PINS_FILE = "fingerprints.txt"


class DocumentError(ValueError):
    """El documento no puede entrar en un circuito de firma."""


class SignatureRejected(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


class ITextPagesMarkerRule(WhitelistRule):
    """Admite que AutoFirma (iText 2.1.7) reescriba ``/Pages`` solo para añadir ``/ITXT``.

    El resto del diccionario debe ser idéntico al de la revisión anterior; cualquier
    otro cambio en el árbol de páginas sigue sin justificar.
    """

    def apply(self, old: HistoricalResolver, new: HistoricalResolver):
        old_ref = old.root.raw_get("/Pages")
        new_ref = new.root.raw_get("/Pages")
        if not isinstance(old_ref, generic.IndirectObject) or old_ref != new_ref:
            return
        old_pages, new_pages = old_ref.get_object(), new.get_object(new_ref.reference)
        if not isinstance(old_pages, generic.DictionaryObject) or not isinstance(new_pages, generic.DictionaryObject):
            return
        if "/ITXT" in old_pages or not isinstance(new_pages.get("/ITXT"), generic.TextStringObject):
            return
        if set(new_pages) - {"/ITXT"} != set(old_pages):
            return
        if any(_raw(old_pages.raw_get(key)) != _raw(new_pages.raw_get(key)) for key in old_pages):
            return
        yield ReferenceUpdate(
            new_ref.reference, context_checked=Context.from_absolute(old, RawPdfPath("/Root", "/Pages"))
        )


def _raw(value: Any) -> Any:
    if isinstance(value, generic.IndirectObject):
        return ("ref", value.idnum, value.generation)
    if isinstance(value, generic.ArrayObject):
        return [_raw(item) for item in value]
    if isinstance(value, generic.DictionaryObject):
        return {key: _raw(value.raw_get(key)) for key in value}
    return value


DIFF_POLICY = StandardDiffPolicy(
    global_rules=[*DEFAULT_DIFF_POLICY.global_rules, ITextPagesMarkerRule().as_qualified(ModificationLevel.LTA_UPDATES)],
    form_rule=DEFAULT_DIFF_POLICY.form_rule,
)


class _QcStatement(core.Sequence):
    _fields = [("statement_id", core.ObjectIdentifier), ("statement_info", core.Any, {"optional": True})]


class _QcStatements(core.SequenceOf):
    _child_spec = _QcStatement


@dataclass(frozen=True)
class Trust:
    roots: list[asn1_x509.Certificate]
    intermediates: list[asn1_x509.Certificate]
    tsa_roots: list[asn1_x509.Certificate] | None


@dataclass
class SignerEvidence:
    """Lo que se sabe del firmante. ``nif`` nunca se persiste en claro."""

    nif: str | None
    name: str
    issuer: str
    level: str
    non_repudiation: bool
    signing_time: str | None
    cert_sha256: str
    cert_serial: str
    field_name: str
    warnings: list[str] = field(default_factory=list)

    def public(self) -> dict[str, Any]:
        data = asdict(self)
        data.pop("nif")
        data["nif_hint"] = nif_utils.hint(self.nif) if self.nif else None
        return data


def load_trust(settings: Settings) -> Trust:
    roots = _load_pinned(settings.trust_dir)
    if not roots:
        raise RuntimeError(f"No hay raíces de confianza en {settings.trust_dir}")
    intermediates = _load_pinned(settings.intermediates_dir) if settings.intermediates_dir.is_dir() else []
    tsa_roots = _load_pinned(settings.tsa_trust_dir) if settings.tsa_trust_dir else None
    return Trust(roots, intermediates, tsa_roots)


def _load_pinned(directory: Path) -> list[asn1_x509.Certificate]:
    """Carga los PEM del directorio; cada uno debe figurar en ``fingerprints.txt``."""
    pins_path = directory / PINS_FILE
    if not pins_path.is_file():
        raise RuntimeError(f"Falta {pins_path}: las huellas de confianza son obligatorias")
    pins = {
        line.split()[0].replace(":", "").lower()
        for line in pins_path.read_text().splitlines()
        if line.strip() and not line.startswith("#")
    }
    certs = []
    for path in sorted(directory.glob("*.pem")):
        raw = path.read_bytes()
        der = pem.unarmor(raw)[2] if pem.detect(raw) else raw
        fingerprint = hashlib.sha256(der).hexdigest()
        if fingerprint not in pins:
            raise RuntimeError(f"{path.name} no coincide con ninguna huella de {PINS_FILE}")
        certs.append(asn1_x509.Certificate.load(der))
    return certs


def signer_context(trust: Trust, settings: Settings, *, revocation_mode: str | None = None) -> ValidationContext:
    return ValidationContext(
        trust_roots=trust.roots,
        other_certs=trust.intermediates,
        allow_fetching=settings.allow_fetching,
        revocation_mode=revocation_mode or settings.revocation_mode,
    )


def tsa_context(trust: Trust, settings: Settings) -> ValidationContext:
    # Sin raíces propias, pyhanko-certvalidator usa el almacén del sistema
    # (ca-certificates), donde están las raíces de DigiCert.
    return ValidationContext(
        trust_roots=trust.tsa_roots,
        allow_fetching=settings.allow_fetching,
        revocation_mode="soft-fail",
    )


@dataclass(frozen=True)
class FieldBox:
    """Recuadro visible en una página del documento, en puntos PDF con origen abajo a la izquierda."""

    page: int | None  # 1 = primera; None = última
    x: float
    y: float
    width: float
    height: float


@dataclass(frozen=True)
class SheetSlot:
    """Recuadro con ``label`` en la hoja de firmas que se añade al final del documento."""

    label: str


HIDDEN = "hidden"
# None: sin campo previo; el firmante marca la zona en AutoFirma, que crea su propio campo.
Slot = FieldBox | SheetSlot | Literal["hidden"] | None


def prepare_document(pdf: bytes, slots: Sequence[Slot], title: str = "") -> bytes:
    """PDF 1.7 con ``/AcroForm`` y ``/SigFlags 3``, más el campo ``docsign_<n>`` que pida cada firmante.

    Sin formulario previo el análisis de diferencias de pyHanko no puede evaluar
    la primera firma. AutoFirma rellena el campo con ``signatureField``.
    """
    try:
        reader = PdfFileReader(io.BytesIO(pdf), strict=False)
        if reader.encrypted:
            raise DocumentError("El PDF está cifrado o protegido con contraseña")
        if reader.embedded_signatures:
            raise DocumentError(
                "El PDF ya contiene firmas; súbelo sin firmar para iniciar el circuito"
            )
        writer = copy_into_new_writer(reader)
        writer.output_version = (1, 7)
        document_pages = int(writer.root["/Pages"]["/Count"])
        sheet = [(pos, slot.label) for pos, slot in enumerate(slots, start=1) if isinstance(slot, SheetSlot)]
        sheet_boxes = _append_signature_sheet(writer, title, sheet) if sheet else {}
        for position, slot in enumerate(slots, start=1):
            name = f"{FIELD_PREFIX}{position}"
            if slot == HIDDEN:
                spec = fields.SigFieldSpec(sig_field_name=name)
            elif isinstance(slot, SheetSlot):
                page_ix, box = sheet_boxes[position]
                spec = fields.SigFieldSpec(sig_field_name=name, on_page=page_ix, box=box)
            elif isinstance(slot, FieldBox):
                page_ix = (slot.page or document_pages) - 1
                spec = fields.SigFieldSpec(
                    sig_field_name=name, on_page=page_ix, box=_checked_box(writer, page_ix, document_pages, slot)
                )
            else:
                continue
            fields.append_signature_field(writer, spec)
        if "/AcroForm" not in writer.root:
            writer.root["/AcroForm"] = writer.add_object(generic.DictionaryObject({"/Fields": generic.ArrayObject()}))
        writer.root["/AcroForm"]["/SigFlags"] = generic.NumberObject(3)
        out = io.BytesIO()
        writer.write(out)
        return out.getvalue()
    except DocumentError:
        raise
    except Exception as exc:
        raise DocumentError(f"No se pudo leer el PDF: {exc}") from exc


def has_signature_field(pdf: bytes, name: str) -> bool:
    reader = PdfFileReader(io.BytesIO(pdf), strict=False)
    return any(True for _ in fields.enumerate_sig_fields(reader, with_name=name))


def _checked_box(writer, page_ix: int, page_count: int, box: FieldBox) -> tuple[int, int, int, int]:
    if not 0 <= page_ix < page_count:
        raise DocumentError(f"La página {page_ix + 1} no existe: el documento tiene {page_count}")
    page_ref, _resources = writer.find_page_for_modification(page_ix)
    llx, lly, urx, ury = (float(v) for v in _inherited(page_ref.get_object(), "/MediaBox"))
    rect = (round(llx + box.x), round(lly + box.y), round(llx + box.x + box.width), round(lly + box.y + box.height))
    if rect[2] > urx or rect[3] > ury:
        raise DocumentError(
            f"La firma no cabe en la página {page_ix + 1}, que mide {urx - llx:.0f} × {ury - lly:.0f} puntos"
        )
    return rect


def _inherited(page: generic.DictionaryObject, key: str):
    node = page
    while node is not None:
        if key in node:
            return node[key]
        parent = node.get("/Parent")
        node = parent.get_object() if parent is not None else None
    raise DocumentError(f"La página no declara {key}")


def _append_signature_sheet(
    writer, title: str, entries: list[tuple[int, str]]
) -> dict[int, tuple[int, tuple[int, int, int, int]]]:
    """Añade hojas A4 con un recuadro por firmante; devuelve página (base 0) y caja de cada posición."""
    fonts = generic.DictionaryObject(
        {
            "/F1": writer.add_object(_font("/Helvetica")),
            "/F2": writer.add_object(_font("/Helvetica-Bold")),
        }
    )
    boxes = {}
    for start in range(0, len(entries), pdfgen.SHEET_SLOTS):
        chunk = entries[start : start + pdfgen.SHEET_SLOTS]
        content, rects = pdfgen.signature_sheet(title, [label for _pos, label in chunk])
        page = generic.DictionaryObject(
            {
                "/Type": generic.NameObject("/Page"),
                "/MediaBox": generic.ArrayObject(generic.NumberObject(v) for v in pdfgen.A4),
                "/Contents": writer.add_object(generic.StreamObject(stream_data=content)),
                "/Resources": generic.DictionaryObject({"/Font": fonts}),
            }
        )
        writer.insert_page(page)
        page_ix = int(writer.root["/Pages"]["/Count"]) - 1
        for (position, _label), rect in zip(chunk, rects):
            boxes[position] = (page_ix, rect)
    return boxes


def _font(base: str) -> generic.DictionaryObject:
    return generic.DictionaryObject(
        {
            "/Type": generic.NameObject("/Font"),
            "/Subtype": generic.NameObject("/Type1"),
            "/BaseFont": generic.NameObject(base),
            "/Encoding": generic.NameObject("/WinAnsiEncoding"),
        }
    )


def verify_signed_revision(previous: bytes, signed: bytes, trust: Trust, settings: Settings) -> SignerEvidence:
    if len(signed) > settings.max_bytes:
        raise SignatureRejected("too_large", "El PDF firmado supera el tamaño máximo")
    if len(signed) <= len(previous) or not signed.startswith(previous):
        raise SignatureRejected(
            "not_incremental",
            "El PDF devuelto no conserva intacta la versión enviada a firmar",
        )
    try:
        previous_reader = PdfFileReader(io.BytesIO(previous), strict=False)
        reader = PdfFileReader(io.BytesIO(signed), strict=False)
        signatures = list(reader.embedded_signatures)
    except Exception as exc:
        raise SignatureRejected("unreadable", f"No se pudo leer el PDF firmado: {exc}") from exc

    if len(signatures) != len(previous_reader.embedded_signatures) + 1:
        raise SignatureRejected("signature_count", "La revisión debe añadir exactamente una firma")
    new = max(signatures, key=lambda s: s.signed_revision)
    if new.sig_object_type != "/Sig":
        raise SignatureRejected("not_signature", "La revisión añadida no es una firma")

    _review_changes(reader, previous_reader.xrefs.total_revisions - 1, new.field_name)

    context = signer_context(trust, settings)
    new_status = None
    for embedded in signatures:
        status = validate_pdf_signature(embedded, context)
        _require_valid(embedded.field_name, status)
        if embedded is new:
            new_status = status
    if str(new_status.coverage.name) != "ENTIRE_FILE":
        raise SignatureRejected("coverage", "La firma nueva no cubre el documento completo")

    evidence = _evidence(new.field_name, new_status)
    if LEVELS.index(evidence.level) < LEVELS.index(settings.min_level):
        raise SignatureRejected(
            "level",
            f"El certificado no alcanza el nivel mínimo exigido ({settings.min_level})",
        )
    if not evidence.nif:
        raise SignatureRejected("no_nif", "El certificado no contiene un NIF/NIE válido")
    return evidence


def _review_changes(reader: PdfFileReader, base_revision: int, field_name: str) -> None:
    try:
        result = DIFF_POLICY.review_file(reader, base_revision)
    except Exception as exc:
        raise SignatureRejected("modified", f"No se pudo analizar la revisión firmada: {exc}") from exc
    if isinstance(result, SuspiciousModification):
        raise SignatureRejected("modified", f"La revisión firmada modifica el documento: {result}")
    if result.modification_level > ModificationLevel.FORM_FILLING:
        raise SignatureRejected("modified", "La revisión firmada modifica el contenido del documento")
    unexpected = set(result.changed_form_fields) - {field_name}
    if unexpected:
        raise SignatureRejected("modified", f"La revisión rellena otros campos: {sorted(unexpected)}")


def _require_valid(field_name: str, status) -> None:
    if not status.intact or not status.valid:
        raise SignatureRejected("invalid", f"La firma {field_name} no es criptográficamente válida")
    if status.revoked:
        raise SignatureRejected("revoked", f"El certificado de {field_name} está revocado")
    if not status.trusted:
        detail = f" ({status.trust_problem_indic.name})" if status.trust_problem_indic else ""
        raise SignatureRejected(
            "untrusted",
            f"El certificado de {field_name} no encadena con DNIe/FNMT o no se pudo comprobar su revocación{detail}",
        )
    if status.docmdp_ok is False:
        raise SignatureRejected("docmdp", f"La firma {field_name} prohíbe los cambios posteriores")


def _evidence(field_name: str, status) -> SignerEvidence:
    cert: asn1_x509.Certificate = status.signing_cert
    subject = cert.subject.native
    issuer = cert.issuer.native
    key_usage = cert.key_usage_value.native if cert.key_usage_value else set()
    signing_time = status.signer_reported_dt
    evidence = SignerEvidence(
        nif=nif_utils.from_subject(subject),
        name=str(subject.get("common_name", "")),
        issuer=str(issuer.get("common_name") or issuer.get("organizational_unit_name") or ""),
        level=certificate_level(cert),
        non_repudiation="non_repudiation" in key_usage,
        signing_time=signing_time.isoformat() if signing_time else None,
        cert_sha256=hashlib.sha256(cert.dump()).hexdigest(),
        cert_serial=format(cert.serial_number, "x"),
        field_name=field_name,
    )
    if not evidence.non_repudiation:
        evidence.warnings.append("El certificado no declara el uso de no repudio")
    return evidence


def certificate_level(cert: asn1_x509.Certificate) -> str:
    """``qscd`` = cualificado en dispositivo seguro (chip DNIe); ``qc`` = cualificado
    (FNMT software); ``advanced`` = sin declaraciones QC."""
    parsed = x509.load_der_x509_certificate(cert.dump())
    try:
        raw = parsed.extensions.get_extension_for_oid(QC_STATEMENTS).value
    except x509.ExtensionNotFound:
        return "advanced"
    data = raw.value if isinstance(raw, x509.UnrecognizedExtension) else raw.public_bytes()
    try:
        statements = {item["statement_id"].dotted for item in _QcStatements.load(data)}
    except Exception:
        return "advanced"
    if QC_COMPLIANCE not in statements:
        return "advanced"
    return "qscd" if QC_SSCD in statements else "qc"


def finalize(
    pdf: bytes, trust: Trust, settings: Settings, timestamper: TimeStamper | None = None
) -> tuple[bytes, list[str]]:
    """Añade DSS (certificados, OCSP/CRL) y un sello de documento: PAdES-LTA.

    Un fallo de OCSP o de la TSA no invalida las firmas ya verificadas; se
    devuelve como aviso y el PDF queda en el nivel alcanzado.
    """
    warnings: list[str] = []
    data = pdf
    context = signer_context(trust, settings, revocation_mode="soft-fail")
    count = len(PdfFileReader(io.BytesIO(data), strict=False).embedded_signatures)
    for index in range(count):
        try:
            embedded = PdfFileReader(io.BytesIO(data), strict=False).embedded_signatures[index]
            out = io.BytesIO()
            add_validation_info(embedded, context, output=out)
            data = out.getvalue()
        except Exception as exc:
            warnings.append(f"No se pudo incorporar la información de validación (LTV): {exc}")
            break
    if timestamper is None and settings.tsa_url:
        timestamper = HTTPTimeStamper(settings.tsa_url, timeout=20)
    if timestamper is None:
        warnings.append("Sello de tiempo desactivado (DOCSIGN_TSA_URL vacío)")
        return data, warnings
    try:
        out = io.BytesIO()
        signers.PdfTimeStamper(timestamper).timestamp_pdf(
            IncrementalPdfFileWriter(io.BytesIO(data)),
            md_algorithm="sha256",
            validation_context=tsa_context(trust, settings),
            output=out,
        )
        data = out.getvalue()
    except Exception as exc:
        warnings.append(f"No se pudo añadir el sello de tiempo: {exc}")
    return data, warnings


def describe(pdf: bytes, trust: Trust, settings: Settings) -> dict[str, Any]:
    """Informe de todas las firmas y sellos de un PDF, sin exigir nada."""
    reader = PdfFileReader(io.BytesIO(pdf), strict=False)
    context = signer_context(trust, settings, revocation_mode="soft-fail")
    items = []
    for embedded in reader.embedded_signatures:
        item: dict[str, Any] = {"field": embedded.field_name, "revision": embedded.signed_revision}
        try:
            if embedded.sig_object_type == "/DocTimeStamp":
                status = validate_pdf_timestamp(embedded, validation_context=tsa_context(trust, settings))
                item.update(
                    type="timestamp",
                    intact=status.intact,
                    valid=status.valid,
                    trusted=status.trusted,
                    time=status.timestamp.isoformat(),
                )
            else:
                status = validate_pdf_signature(embedded, context)
                item.update(
                    type="signature",
                    intact=status.intact,
                    valid=status.valid,
                    trusted=status.trusted,
                    revoked=status.revoked,
                    coverage=status.coverage.name,
                    modification_level=status.modification_level.name
                    if status.modification_level is not None
                    else None,
                    signer=_evidence(embedded.field_name, status).public(),
                )
        except Exception as exc:
            item.update(type="error", error=str(exc))
        items.append(item)
    return {
        "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "sha256": hashlib.sha256(pdf).hexdigest(),
        "trust_roots": [cert.subject.native.get("common_name") or cert.subject.human_friendly for cert in trust.roots],
        "signatures": items,
        "all_valid": bool(items) and all(
            i.get("intact") and i.get("valid") and i.get("trusted") for i in items
        ),
    }
