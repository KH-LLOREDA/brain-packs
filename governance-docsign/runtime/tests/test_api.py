from __future__ import annotations

import base64
import io
import json
from pathlib import Path

import jwt
import pytest
from conftest import ANA_NIF, BOB_NIF, SECRET, auth, token
from fastapi.testclient import TestClient
from pki import autofirma_sign, dummy_timestamper
from pyhanko.pdf_utils.reader import PdfFileReader

from docsign_service import api, callbacks, pdfgen

ANA = "ana@khlloreda.com"
BOB = "bob@externo.es"
OWNER = "jordi@khlloreda.com"


@pytest.fixture
def client(env, test_pki, monkeypatch):
    monkeypatch.setattr(api, "TIMESTAMPER", dummy_timestamper(test_pki.tsa))
    with TestClient(api.app) as c:
        yield c


@pytest.fixture
def delivered(monkeypatch):
    sent: list[dict] = []
    monkeypatch.setattr(callbacks, "SPAWN", lambda fn: fn())
    monkeypatch.setattr(callbacks, "RETRY_DELAYS", (0,))
    monkeypatch.setattr(
        callbacks,
        "_post",
        lambda url, body: sent.append(
            {"url": url, **jwt.decode(json.loads(body)["token"], SECRET, algorithms=["HS256"], audience="brain.callback")}
        ),
    )
    return sent


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


def _path(url: str) -> str:
    return url.removeprefix("https://firma.example.test")


def _sign_link(client, url: str, identity, chain, field: str):
    path = _path(url)
    pdf = client.get(f"{path}/document.pdf").content
    signed = autofirma_sign(pdf, identity, chain, field)
    return client.post(f"{path}/submit", json={"signed_pdf_base64": _b64(signed)})


def _enroll(client, test_pki, email: str, identity) -> dict:
    started = client.post("/v1/enrollments", headers=auth(email)).json()
    assert started["enroll_url"].startswith("https://firma.example.test/enroll/")
    page = client.get(_path(started["enroll_url"]))
    assert page.status_code == 200 and "AutoScript" in page.text
    result = _sign_link(client, started["enroll_url"], identity, [test_pki.ca], "docsign_1")
    assert result.status_code == 200, result.text
    return {"url": started["enroll_url"], **result.json()}


def _create(client, signers, ordered=True, title="Política de seguridad v1", **extra) -> dict:
    response = _post_request(client, signers, ordered, title, **extra)
    assert response.status_code == 200, response.text
    return response.json()


def _post_request(client, signers, ordered=True, title="Política de seguridad v1", **extra):
    document = pdfgen.text_pdf(title, ["Aprobada por la dirección."])
    return client.post(
        "/v1/requests",
        headers=auth(OWNER),
        json={
            "title": title,
            "document": {"filename": "politica.pdf", "mime_type": "application/pdf", "content_base64": _b64(document)},
            "signers": signers,
            "ordered": ordered,
            **extra,
        },
    )


def test_openapi_marks_document_as_brain_file(client):
    spec = client.get("/openapi.json").json()
    assert spec["components"]["schemas"]["BrainFile"]["x-brain-file"] is True
    body = spec["paths"]["/v1/requests"]["post"]["requestBody"]["content"]["application/json"]["schema"]
    create = spec["components"]["schemas"][body["$ref"].rsplit("/", 1)[1]]
    assert create["properties"]["document"]["$ref"].endswith("/BrainFile")
    operations = {op["operationId"] for path in spec["paths"].values() for op in path.values()}
    assert {
        "get_my_signature_profile",
        "start_enrollment",
        "create_signature_request",
        "list_signature_requests",
        "get_signature_request",
        "get_my_pending_signatures",
        "create_signing_links",
        "cancel_signature_request",
        "verify_pdf_signatures",
    } <= operations


def test_api_requires_api_surface(client):
    assert client.get("/v1/profile").status_code == 401
    preview = {"Authorization": f"Bearer {token(ANA, surface='preview')}"}
    assert client.get("/v1/profile", headers=preview).status_code == 403


def test_enrollment_binds_nif_hash_once(client, test_pki):
    assert client.get("/v1/profile", headers=auth(ANA)).json()["enrolled"] is False
    enrolled = _enroll(client, test_pki, ANA, test_pki.ana)
    assert enrolled["nif_hint"] == "****678Z" and enrolled["level"] == "qscd"
    profile = client.get("/v1/profile", headers=auth(ANA)).json()
    assert profile["enrolled"] and profile["nif_hint"] == "****678Z" and profile["level"] == "qscd"
    assert "12345678Z" not in json.dumps(profile)
    spent = client.get(_path(enrolled["url"]))
    assert spent.status_code == 410 and "ya vinculaste" in spent.text


def test_enrollment_rejects_untrusted_certificate(client, test_pki):
    started = client.post("/v1/enrollments", headers=auth(ANA)).json()
    result = _sign_link(client, started["enroll_url"], test_pki.stranger, [test_pki.stranger_ca], "docsign_1")
    assert result.status_code == 422
    assert client.get("/v1/profile", headers=auth(ANA)).json()["enrolled"] is False


def test_full_ordered_circuit(client, test_pki):
    _enroll(client, test_pki, ANA, test_pki.ana)
    created = _create(client, [{"email": ANA}, {"email": BOB, "role": "approve", "nif": BOB_NIF}])
    request_id = created["request"]["id"]
    assert created["artifact"]["handler"] == "docsign" and created["artifact"]["external_id"] == request_id
    assert created["request"]["warnings"] == []
    ana_link, bob_link = (link["sign_url"] for link in created["signing_links"])

    # Sin posición fija, AutoFirma pide al firmante la zona; solo admite certificados DNIe/FNMT.
    page = client.get(_path(ana_link)).text
    assert 'data-position="2"' in page and 'class="state pending"' in page
    assert "visibleSignature=want" in page and "signatureField" not in page
    assert "DIRECCION GENERAL DE LA POLICIA" in page and "$$GIVENNAME$$" in page
    assert "Aún no es tu turno" in client.get(_path(bob_link)).text
    early = _sign_link(client, bob_link, test_pki.bob, [test_pki.ca], "docsign_2")
    assert early.status_code == 409

    first = _sign_link(client, ana_link, test_pki.ana, [test_pki.ca], "docsign_1")
    assert first.status_code == 200 and first.json()["status"] == "pending"
    assert [x["status"] for x in first.json()["signers"]] == ["signed", "pending"]
    spent = client.get(_path(ana_link))
    assert spent.status_code == 410 and "ya firmaste" in spent.text

    impostor = _sign_link(client, bob_link, test_pki.eve, [test_pki.ca], "docsign_2")
    assert impostor.status_code == 422 and "no corresponde" in impostor.json()["detail"]

    last = _sign_link(client, bob_link, test_pki.bob, [test_pki.ca], "docsign_2")
    assert last.status_code == 200, last.text
    assert last.json()["status"] == "completed"
    assert [x["label"] for x in last.json()["signers"]] == ["Firmado", "Firmado"]

    summary = client.get(f"/v1/requests/{request_id}", headers=auth(OWNER)).json()
    assert summary["status"] == "completed" and summary["revision"] == 2
    assert [s["signer"]["level"] for s in summary["signers"]] == ["qscd", "qc"]

    preview = token(OWNER, surface="preview", external_id=request_id)
    viewer = client.get(f"/viewer/{request_id}", params={"token": preview})
    assert viewer.status_code == 200 and "PDF firmado" in viewer.text
    final = client.get(f"/requests/{request_id}/download", params={"token": preview, "version": "final"})
    assert final.status_code == 200
    kinds = [s.sig_object_type for s in PdfFileReader(io.BytesIO(final.content)).embedded_signatures]
    assert kinds == ["/Sig", "/Sig", "/DocTimeStamp"]
    brain = token(OWNER, surface="download", external_id=request_id)
    default = client.get(f"/requests/{request_id}/download", params={"token": brain})
    assert default.status_code == 200 and default.content == final.content
    assert f"/requests/{request_id}/pages/1.png" in viewer.text
    page = client.get(f"/requests/{request_id}/pages/1.png", params={"token": preview})
    assert page.status_code == 200 and page.content.startswith(b"\x89PNG")
    assert client.get(f"/requests/{request_id}/pages/99.png", params={"token": preview}).status_code == 404
    assert client.get(f"/viewer/{request_id}", params={"token": brain}).status_code == 403
    report = client.get(f"/requests/{request_id}/report", params={"token": preview}).json()
    assert report["all_valid"] is True


def test_unenrolled_signer_gets_warning_and_cannot_sign(client, test_pki):
    created = _create(client, [{"email": ANA}])
    assert "aún no ha vinculado su DNIe" in created["request"]["warnings"][0]
    link = created["signing_links"][0]["sign_url"]
    assert "no está vinculado" in client.get(_path(link)).text
    assert _sign_link(client, link, test_pki.ana, [test_pki.ca], "docsign_1").status_code == 409


def test_pending_list_and_fresh_links(client, test_pki):
    _enroll(client, test_pki, ANA, test_pki.ana)
    created = _create(client, [{"email": ANA}], title="Acta")
    pending = client.get("/v1/pending", headers=auth(ANA)).json()["pending"]
    assert [p["request_id"] for p in pending] == [created["request"]["id"]]
    assert _sign_link(client, pending[0]["sign_url"], test_pki.ana, [test_pki.ca], "docsign_1").status_code == 200
    assert client.get("/v1/pending", headers=auth(ANA)).json()["pending"] == []


def test_visibility_and_owner_only_actions(client, test_pki):
    created = _create(client, [{"email": ANA}])
    request_id = created["request"]["id"]
    assert client.get(f"/v1/requests/{request_id}", headers=auth("otro@khlloreda.com")).status_code == 404
    assert client.get(f"/v1/requests/{request_id}", headers=auth(ANA)).status_code == 200
    assert client.post(f"/v1/requests/{request_id}/cancel", headers=auth(ANA)).status_code == 403
    assert client.post(f"/v1/requests/{request_id}/links", headers=auth(ANA), json={}).status_code == 403
    links = client.post(f"/v1/requests/{request_id}/links", headers=auth(OWNER), json={}).json()
    assert len(links["signing_links"]) == 1
    other = token("otro@khlloreda.com", surface="preview", external_id=request_id)
    assert client.get(f"/viewer/{request_id}", params={"token": other}).status_code == 404
    wrong = token(OWNER, surface="preview", external_id="sr_0000000000000000")
    assert client.get(f"/viewer/{request_id}", params={"token": wrong}).status_code == 403
    cancelled = client.post(f"/v1/requests/{request_id}/cancel", headers=auth(OWNER)).json()
    assert cancelled["status"] == "cancelled"
    assert client.get(_path(created["signing_links"][0]["sign_url"])).status_code == 410


def test_reject_stops_circuit(client, test_pki):
    created = _create(client, [{"email": ANA, "nif": "12345678Z"}, {"email": BOB, "nif": BOB_NIF}])
    link = created["signing_links"][0]["sign_url"]
    response = client.post(f"{_path(link)}/reject", json={"reason": "Falta el anexo"})
    assert response.status_code == 200
    assert [x["status"] for x in response.json()["signers"]] == ["rejected", "pending"]
    summary = client.get(f"/v1/requests/{created['request']['id']}", headers=auth(OWNER)).json()
    assert summary["status"] == "rejected" and summary["signers"][0]["reason"] == "Falta el anexo"


def test_create_validates_input(client):
    pdf = _b64(pdfgen.text_pdf("x", ["y"]))
    base = {"title": "T", "document": {"filename": "a.pdf", "content_base64": pdf}}
    dup = client.post("/v1/requests", headers=auth(OWNER), json={**base, "signers": [{"email": ANA}, {"email": ANA}]})
    assert dup.status_code == 422
    bad_nif = client.post("/v1/requests", headers=auth(OWNER), json={**base, "signers": [{"email": ANA, "nif": "123"}]})
    assert bad_nif.status_code == 422
    exe = {"filename": "a.exe", "content_base64": _b64(b"MZ\x90\x00")}
    unsupported = client.post(
        "/v1/requests", headers=auth(OWNER), json={**base, "document": exe, "signers": [{"email": ANA}]}
    )
    assert unsupported.status_code == 422 and "Formato no admitido" in unsupported.json()["detail"]
    bad_email = client.post("/v1/requests", headers=auth(OWNER), json={**base, "signers": [{"email": "ana@"}]})
    assert bad_email.status_code == 422
    bad_callback = client.post(
        "/v1/requests",
        headers=auth(OWNER),
        json={**base, "signers": [{"email": ANA}], "callback_url": "file:///etc/passwd"},
    )
    assert bad_callback.status_code == 422


CALLBACK = "http://brain-api:8000/api/v1/library/signature-callback"


def test_callback_after_each_signature_and_on_completion(client, test_pki, delivered):
    _enroll(client, test_pki, ANA, test_pki.ana)
    created = _create(client, [{"email": ANA}, {"email": BOB, "nif": BOB_NIF}], callback_url=CALLBACK)
    request_id = created["request"]["id"]
    ana_link, bob_link = (link["sign_url"] for link in created["signing_links"])
    assert _sign_link(client, ana_link, test_pki.ana, [test_pki.ca], "docsign_1").status_code == 200
    assert _sign_link(client, bob_link, test_pki.bob, [test_pki.ca], "docsign_2").status_code == 200
    assert [(d["url"], d["external_id"], d["status"], d["handler"], d["surface"]) for d in delivered] == [
        (CALLBACK, request_id, "pending", "docsign", "callback"),
        (CALLBACK, request_id, "completed", "docsign", "callback"),
    ]


def test_callback_on_reject_and_cancel(client, delivered):
    rejected = _create(client, [{"email": ANA, "nif": ANA_NIF}], callback_url=CALLBACK)
    client.post(f"{_path(rejected['signing_links'][0]['sign_url'])}/reject", json={"reason": "No"})
    cancelled = _create(client, [{"email": ANA, "nif": ANA_NIF}], callback_url=CALLBACK)
    client.post(f"/v1/requests/{cancelled['request']['id']}/cancel", headers=auth(OWNER))
    silent = _create(client, [{"email": ANA, "nif": ANA_NIF}])
    client.post(f"/v1/requests/{silent['request']['id']}/cancel", headers=auth(OWNER))
    assert [(d["external_id"], d["status"]) for d in delivered] == [
        (rejected["request"]["id"], "rejected"),
        (cancelled["request"]["id"], "cancelled"),
    ]


def test_callback_retries_until_delivered(env, monkeypatch):
    attempts: list[str] = []

    def flaky(url, body):
        attempts.append(url)
        if len(attempts) < 3:
            raise OSError("connection refused")

    monkeypatch.setattr(callbacks, "SPAWN", lambda fn: fn())
    monkeypatch.setattr(callbacks, "RETRY_DELAYS", (0, 0, 0, 0))
    monkeypatch.setattr(callbacks, "_post", flaky)
    callbacks.notify({"id": "sr_0123456789abcdef", "status": "completed", "callback_url": CALLBACK})
    assert attempts == [CALLBACK] * 3


def test_signature_page_and_fixed_box_use_prepared_fields(client, test_pki):
    created = _create(
        client,
        [{"email": ANA, "nif": ANA_NIF}, {"email": BOB, "nif": BOB_NIF, "box": {"page": 1, "x": 360, "y": 60}}],
        ordered=False,
        placement="signature_page",
    )
    ana_link, bob_link = (link["sign_url"] for link in created["signing_links"])
    assert "signatureField=docsign_1" in client.get(_path(ana_link)).text
    assert "signatureField=docsign_2" in client.get(_path(bob_link)).text
    assert _sign_link(client, ana_link, test_pki.ana, [test_pki.ca], "docsign_1").status_code == 200
    assert _sign_link(client, bob_link, test_pki.bob, [test_pki.ca], "docsign_2").status_code == 200

    request_id = created["request"]["id"]
    preview = token(OWNER, surface="preview", external_id=request_id)
    page_1 = {v: client.get(f"/requests/{request_id}/pages/1.png", params={"token": preview, "version": v})
              for v in ("original", "final")}
    assert page_1["final"].status_code == 200
    assert page_1["final"].content != page_1["original"].content


def test_box_outside_page_is_rejected(client):
    response = _post_request(client, [{"email": ANA, "nif": ANA_NIF, "box": {"x": 500, "y": 60, "width": 200}}])
    assert response.status_code == 422 and "no cabe" in response.json()["detail"]
    response = _post_request(client, [{"email": ANA, "nif": ANA_NIF, "box": {"page": 3, "x": 60, "y": 60}}])
    assert response.status_code == 422 and "no existe" in response.json()["detail"]


def test_internal_domain_signer_is_accepted(client):
    created = _create(client, [{"email": "Test@Brain.Local", "nif": "12345678Z"}])
    assert created["request"]["signers"][0]["email"] == "test@brain.local"


@pytest.mark.skipif(not Path("/usr/bin/soffice").exists(), reason="LibreOffice solo está en la imagen")
def test_office_document_is_converted_before_locking(client):
    response = client.post(
        "/v1/requests",
        headers=auth(OWNER),
        json={
            "title": "Acta",
            "document": {"filename": "acta.txt", "content_base64": _b64("Acta de la reunión del comité".encode())},
            "signers": [{"email": ANA, "nif": "12345678Z"}],
        },
    )
    assert response.status_code == 200, response.text
    assert response.json()["request"]["filename"] == "acta.pdf"


def test_verify_tool_reports_signatures(client, test_pki):
    signed = autofirma_sign(
        api.prepare_document(pdfgen.text_pdf("x", ["y"]), [api.HIDDEN]), test_pki.ana, [test_pki.ca], "docsign_1"
    )
    report = client.post(
        "/v1/verify",
        headers=auth(ANA),
        json={"document": {"filename": "firmado.pdf", "content_base64": _b64(signed)}},
    ).json()
    assert report["all_valid"] is True
    assert report["signatures"][0]["signer"]["level"] == "qscd"
