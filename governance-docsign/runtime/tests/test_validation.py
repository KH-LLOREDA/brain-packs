from __future__ import annotations

import dataclasses
import io

import pytest
from conftest import ANA_NIF, BOB_NIF
from pki import autofirma_sign, dummy_timestamper, to_asn1
from pyhanko.pdf_utils import generic
from pyhanko.pdf_utils.reader import PdfFileReader

from docsign_service import nif, pdfgen
from docsign_service.validation import (
    HIDDEN,
    DocumentError,
    FieldBox,
    SheetSlot,
    SignatureRejected,
    certificate_level,
    describe,
    finalize,
    load_trust,
    prepare_document,
    verify_signed_revision,
)


def _document(signers: int = 2, slots=None) -> bytes:
    return prepare_document(
        pdfgen.text_pdf("Política de seguridad", ["Texto aprobado por dirección."]),
        [HIDDEN] * signers if slots is None else slots,
        "Política de seguridad",
    )


def _fields(pdf: bytes) -> dict[str, tuple[int, list[float]]]:
    """Campo de firma → (página base 0, /Rect)."""
    reader = PdfFileReader(io.BytesIO(pdf))
    pages = [ref.get_object() for ref in reader.root["/Pages"]["/Kids"]]
    found = {}
    for ref in reader.root["/AcroForm"]["/Fields"]:
        field = ref.get_object()
        page = field["/P"].get_object()
        found[str(field["/T"])] = (pages.index(page), [float(v) for v in field["/Rect"]])
    return found


def _tamper_content(writer) -> None:
    page = writer.root["/Pages"]["/Kids"][0].get_object()
    page["/Contents"] = writer.add_object(
        generic.StreamObject(stream_data=b"BT /F1 18 Tf 72 720 Td (Texto cambiado) Tj ET")
    )
    writer.update_container(page)


def _itext_marker(extra: dict | None = None):
    """Reescribe ``/Pages`` como AutoFirma (iText 2.1.7), con cambios adicionales opcionales."""

    def mutate(writer) -> None:
        pages = writer.root["/Pages"]
        pages["/ITXT"] = generic.TextStringObject("2.1.7")
        for key, value in (extra or {}).items():
            pages[generic.NameObject(key)] = value
        writer.update_container(pages)

    return mutate


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("12345678Z", "12345678Z"),
        ("IDCES-12345678Z", "12345678Z"),
        ("12345678-z", "12345678Z"),
        ("X1234567L", "X1234567L"),
        ("12345678A", None),
        ("X1234567A", None),
        ("", None),
    ],
)
def test_nif_normalize(raw, expected):
    assert nif.normalize(raw) == expected


def test_nif_from_common_name_when_serial_missing():
    assert nif.from_subject({"common_name": "GARCIA LOPEZ ANA - 12345678Z"}) == "12345678Z"


def test_certificate_level(test_pki):
    assert certificate_level(to_asn1(test_pki.ana.cert)) == "qscd"
    assert certificate_level(to_asn1(test_pki.bob.cert)) == "qc"
    assert certificate_level(to_asn1(test_pki.plain.cert)) == "advanced"


def test_prepare_adds_one_empty_field_per_signer_and_pdf_17():
    prepared = _document(3)
    reader = PdfFileReader(io.BytesIO(prepared))
    assert prepared.startswith(b"%PDF-1.7")
    names = [f.get_object()["/T"] for f in reader.root["/AcroForm"]["/Fields"]]
    assert names == ["docsign_1", "docsign_2", "docsign_3"]
    assert reader.root["/AcroForm"]["/SigFlags"] == 3


def test_prepare_rejects_already_signed_pdf(env, test_pki):
    signed = autofirma_sign(_document(1), test_pki.ana, [test_pki.ca], "docsign_1")
    with pytest.raises(DocumentError, match="ya contiene firmas"):
        prepare_document(signed, [HIDDEN])


def test_prepare_rejects_garbage():
    with pytest.raises(DocumentError):
        prepare_document(b"%PDF-1.7 no es un pdf", [HIDDEN])


def test_signers_choosing_placement_get_a_form_without_fields(env, test_pki):
    trust = load_trust(env)
    v0 = _document(slots=[None, None])
    form = PdfFileReader(io.BytesIO(v0)).root["/AcroForm"]
    assert list(form["/Fields"]) == [] and form["/SigFlags"] == 3
    v1 = autofirma_sign(v0, test_pki.ana, [test_pki.ca], "Signature1", box=(60, 60, 290, 140))
    assert verify_signed_revision(v0, v1, trust, env).field_name == "Signature1"
    v2 = autofirma_sign(v1, test_pki.bob, [test_pki.ca], "Signature2", box=(310, 60, 540, 140))
    assert verify_signed_revision(v1, v2, trust, env).nif == BOB_NIF


def test_signature_sheet_is_appended_with_one_box_per_signer(env, test_pki):
    trust = load_trust(env)
    v0 = _document(slots=[SheetSlot("1. Firma: ana@x"), SheetSlot("2. Aprueba: bob@x")])
    assert int(PdfFileReader(io.BytesIO(v0)).root["/Pages"]["/Count"]) == 2
    fields = _fields(v0)
    assert fields["docsign_1"][0] == fields["docsign_2"][0] == 1
    assert fields["docsign_1"][1][0] < fields["docsign_2"][1][0]
    v1 = autofirma_sign(v0, test_pki.ana, [test_pki.ca], "docsign_1")
    v2 = autofirma_sign(v1, test_pki.bob, [test_pki.ca], "docsign_2")
    assert verify_signed_revision(v1, v2, trust, env).field_name == "docsign_2"


def test_signature_sheet_grows_beyond_one_page():
    v0 = _document(slots=[SheetSlot(f"{n}. Firma") for n in range(1, pdfgen.SHEET_SLOTS + 2)])
    assert int(PdfFileReader(io.BytesIO(v0)).root["/Pages"]["/Count"]) == 3
    assert _fields(v0)[f"docsign_{pdfgen.SHEET_SLOTS + 1}"][0] == 2


def test_fixed_box_defaults_to_last_page_and_must_fit():
    fields = _fields(_document(slots=[FieldBox(None, 360, 60, 180, 60), HIDDEN]))
    assert fields["docsign_1"] == (0, [360.0, 60.0, 540.0, 120.0])
    with pytest.raises(DocumentError, match="no cabe"):
        _document(slots=[FieldBox(1, 500, 60, 180, 60)])
    with pytest.raises(DocumentError, match="no existe"):
        _document(slots=[FieldBox(2, 60, 60, 180, 60)])


def test_honest_signatures_in_sequence(env, test_pki):
    trust = load_trust(env)
    v0 = _document()
    v1 = autofirma_sign(v0, test_pki.ana, [test_pki.ca], "docsign_1")
    first = verify_signed_revision(v0, v1, trust, env)
    assert (first.nif, first.level, first.non_repudiation) == (ANA_NIF, "qscd", True)
    assert first.public()["nif_hint"] == "****678Z" and "nif" not in first.public()

    v2 = autofirma_sign(v1, test_pki.bob, [test_pki.ca], "docsign_2")
    second = verify_signed_revision(v1, v2, trust, env)
    assert (second.nif, second.level) == (BOB_NIF, "qc")


def test_signer_may_create_its_own_field(env, test_pki):
    v0 = _document()
    v1 = autofirma_sign(v0, test_pki.ana, [test_pki.ca], "Firma AutoFirma")
    assert verify_signed_revision(v0, v1, load_trust(env), env).field_name == "Firma AutoFirma"


@pytest.mark.parametrize("position", [1, 2])
def test_content_change_in_signing_revision_is_rejected(env, test_pki, position):
    trust = load_trust(env)
    previous = _document()
    if position == 2:
        previous = autofirma_sign(previous, test_pki.ana, [test_pki.ca], "docsign_1")
    evil = autofirma_sign(previous, test_pki.bob, [test_pki.ca], f"docsign_{position}", mutate=_tamper_content)
    with pytest.raises(SignatureRejected) as exc:
        verify_signed_revision(previous, evil, trust, env)
    assert exc.value.code == "modified"


def test_autofirma_pages_marker_is_accepted(env, test_pki):
    v0 = _document()
    v1 = autofirma_sign(v0, test_pki.ana, [test_pki.ca], "docsign_1", mutate=_itext_marker())
    assert verify_signed_revision(v0, v1, load_trust(env), env).nif == ANA_NIF


@pytest.mark.parametrize(
    "extra",
    [{"/Rotate": generic.NumberObject(90)}, {"/Count": generic.NumberObject(2)}],
)
def test_pages_change_beyond_itext_marker_is_rejected(env, test_pki, extra):
    v0 = _document()
    evil = autofirma_sign(v0, test_pki.ana, [test_pki.ca], "docsign_1", mutate=_itext_marker(extra))
    with pytest.raises(SignatureRejected) as exc:
        verify_signed_revision(v0, evil, load_trust(env), env)
    assert exc.value.code == "modified"


def test_rewritten_document_is_rejected(env, test_pki):
    v0 = _document()
    other = prepare_document(pdfgen.text_pdf("Otro documento", ["Distinto"]), [HIDDEN, HIDDEN])
    signed = autofirma_sign(other, test_pki.ana, [test_pki.ca], "docsign_1")
    with pytest.raises(SignatureRejected) as exc:
        verify_signed_revision(v0, signed, load_trust(env), env)
    assert exc.value.code == "not_incremental"


def test_byte_tampering_after_signing_is_rejected(env, test_pki):
    v0 = _document()
    signed = bytearray(autofirma_sign(v0, test_pki.ana, [test_pki.ca], "docsign_1"))
    # Último byte de /Contents de la firma: rompe la firma sin tocar el prefijo.
    index = signed.rindex(b"/Contents <") + 20
    signed[index] = ord("0") if signed[index] != ord("0") else ord("1")
    with pytest.raises(SignatureRejected) as exc:
        verify_signed_revision(v0, bytes(signed), load_trust(env), env)
    assert exc.value.code in {"invalid", "unreadable"}


def test_untrusted_chain_is_rejected(env, test_pki):
    v0 = _document()
    signed = autofirma_sign(v0, test_pki.stranger, [test_pki.stranger_ca], "docsign_1")
    with pytest.raises(SignatureRejected) as exc:
        verify_signed_revision(v0, signed, load_trust(env), env)
    assert exc.value.code == "untrusted"


def test_minimum_level(env, test_pki):
    v0 = _document()
    signed = autofirma_sign(v0, test_pki.plain, [test_pki.ca], "docsign_1")
    with pytest.raises(SignatureRejected) as exc:
        verify_signed_revision(v0, signed, load_trust(env), env)
    assert exc.value.code == "level"
    relaxed = dataclasses.replace(env, min_level="advanced")
    assert verify_signed_revision(v0, signed, load_trust(env), relaxed).level == "advanced"


def test_two_signatures_at_once_are_rejected(env, test_pki):
    v0 = _document()
    v1 = autofirma_sign(v0, test_pki.ana, [test_pki.ca], "docsign_1")
    v2 = autofirma_sign(v1, test_pki.bob, [test_pki.ca], "docsign_2")
    with pytest.raises(SignatureRejected) as exc:
        verify_signed_revision(v0, v2, load_trust(env), env)
    assert exc.value.code == "signature_count"


def test_trust_dir_requires_pins(env, tmp_path):
    (env.trust_dir / "fingerprints.txt").write_text("00" * 32 + "  cert0.pem\n")
    with pytest.raises(RuntimeError, match="no coincide"):
        load_trust(env)


def test_nif_pepper_persists_in_data_dir(env, monkeypatch):
    from docsign_service import settings

    monkeypatch.delenv("DOCSIGN_NIF_PEPPER")
    settings.get_settings.cache_clear()
    first = settings.get_settings().nif_pepper
    settings.get_settings.cache_clear()
    assert settings.get_settings().nif_pepper == first and len(first) == 64
    assert (env.data_dir / ".nif_pepper").stat().st_mode & 0o777 == 0o600


def test_finalize_adds_document_timestamp(env, test_pki):
    trust = load_trust(env)
    v0 = _document(1)
    v1 = autofirma_sign(v0, test_pki.ana, [test_pki.ca], "docsign_1")
    final, warnings = finalize(v1, trust, env, dummy_timestamper(test_pki.tsa))
    assert final.startswith(v1)
    assert not [w for w in warnings if "sello" in w]
    report = describe(final, trust, env)
    assert [s["type"] for s in report["signatures"]] == ["signature", "timestamp"]
    assert report["all_valid"] is True
    assert report["signatures"][0]["signer"]["nif_hint"] == "****678Z"


def test_finalize_without_tsa_warns(env, test_pki):
    v1 = autofirma_sign(_document(1), test_pki.ana, [test_pki.ca], "docsign_1")
    final, warnings = finalize(v1, load_trust(env), env)
    assert any("desactivado" in w for w in warnings)
    assert final.startswith(v1)
