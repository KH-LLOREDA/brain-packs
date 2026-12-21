from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path

import jwt
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
TEST_ROOT = Path(tempfile.mkdtemp(prefix="freecad-api-test-"))
os.environ["FREECAD_DATA_DIR"] = str(TEST_ROOT)
os.environ["FREECAD_API_SECRET"] = "test-secret"

from freecad_service import api, storage  # noqa: E402

SECRET = "test-secret"


class FakeRunner:
    command = "/fake/FreeCADCmd"
    isolated = False

    async def run(self, payload, *, document=None, save=False, export_to=None, timeout_seconds=None):
        command = payload["command"]
        if command == "status":
            return {"success": True, "freecad_version": ["1", "0", "0"], "headless": True}
        if command == "create":
            document.parent.mkdir(parents=True, exist_ok=True)
            document.write_bytes(b"FCStd")
            return {"success": True, "saved": True, "document": {"label": payload["label"], "objects": []}}
        if command == "execute" and "raise_error" in payload["code"]:
            return {"success": False, "error": "Fallo de prueba", "traceback": "traceback"}
        if command == "export":
            output = export_to
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(b"STEP-DATA" if payload["format"] == "step" else b"MESH-DATA")
            return {
                "success": True,
                "document": {"objects": []},
                "export": {
                    "objects": payload["object_names"],
                    "file_size_bytes": output.stat().st_size,
                    "sha256": "abc123",
                },
            }
        return {
            "success": True,
            "result": {"ok": True},
            "document": {"label": "Pieza", "objects": [], "issues": []},
        }


api.runner = FakeRunner()
client = TestClient(api.app)


def token(subject="user@example.com", artifact_id="tool", surface="api"):
    now = int(time.time())
    return jwt.encode(
        {
            "iss": "brain",
            "aud": "brain.embed",
            "sub": subject,
            "iat": now,
            "exp": now + 3600,
            "handler": "freecad",
            "artifact_id": artifact_id,
            "external_id": artifact_id,
            "surface": surface,
        },
        SECRET,
        algorithm="HS256",
    )


def auth(subject="user@example.com"):
    return {"Authorization": f"Bearer {token(subject)}"}


def create_document():
    response = client.post("/v1/documents", json={"label": "Bloque"}, headers=auth())
    assert response.status_code == 200, response.text
    return response.json()


def test_health_is_public_and_api_requires_auth():
    assert client.get("/health").status_code == 200
    assert client.head("/health").status_code == 200
    assert client.get("/v1/status").status_code == 401
    response = client.get("/v1/status", headers=auth())
    assert response.status_code == 200
    assert response.json()["headless"] is True


def test_document_lifecycle_artifacts_and_user_isolation():
    created = create_document()
    document_id = created["document_id"]
    source = created["artifact"]
    assert source["handler"] == "freecad"
    assert storage.document_source("user@example.com", document_id).is_file()

    assert client.get("/v1/documents", headers=auth()).json()["count"] == 1
    assert client.get("/v1/documents", headers=auth("other@example.com")).json()["count"] == 0
    assert client.get(f"/v1/documents/{document_id}", headers=auth("other@example.com")).status_code == 404

    executed = client.post(
        f"/v1/documents/{document_id}/execute",
        json={"code": "result = {'ok': True}"},
        headers=auth(),
    )
    assert executed.status_code == 200
    assert executed.json()["artifact"]["external_id"] == source["external_id"]

    exported = client.post(
        f"/v1/documents/{document_id}/export",
        json={"format": "step", "object_names": ["Body"], "filename": "bloque"},
        headers=auth(),
    )
    assert exported.status_code == 200, exported.text
    artifact_id = exported.json()["artifact"]["external_id"]
    embed_token = token(artifact_id=artifact_id, surface="preview")
    viewer = client.get(f"/viewer/{artifact_id}?token={embed_token}")
    assert viewer.status_code == 200
    assert "Descargar archivo" in viewer.text
    download = client.get(f"/artifacts/{artifact_id}/download?token={embed_token}")
    assert download.status_code == 200
    assert download.content == b"STEP-DATA"

    other_token = token(subject="other@example.com", artifact_id=artifact_id, surface="preview")
    assert client.get(f"/viewer/{artifact_id}?token={other_token}").status_code == 404
    wrong_artifact = token(artifact_id="0" * 32, surface="preview")
    assert client.get(f"/viewer/{artifact_id}?token={wrong_artifact}").status_code == 403


def test_viewer_token_cannot_call_the_api_and_tool_token_cannot_open_viewer():
    document_id = create_document()["document_id"]
    preview = {"Authorization": f"Bearer {token(artifact_id=document_id, surface='preview')}"}
    assert client.get("/v1/documents", headers=preview).status_code == 403
    response = client.post(
        f"/v1/documents/{document_id}/execute",
        json={"code": "result = {}"},
        headers=preview,
    )
    assert response.status_code == 403

    exported = client.post(
        f"/v1/documents/{document_id}/export",
        json={"format": "stl", "object_names": ["Body"]},
        headers=auth(),
    ).json()
    artifact_id = exported["artifact"]["external_id"]
    api_token = token(artifact_id=artifact_id, surface="api")
    assert client.get(f"/artifacts/{artifact_id}/download?token={api_token}").status_code == 403


def test_worker_errors_are_structured_and_do_not_publish_success():
    document_id = create_document()["document_id"]
    response = client.post(
        f"/v1/documents/{document_id}/execute",
        json={"code": "raise_error"},
        headers=auth(),
    )
    assert response.status_code == 422
    assert response.json()["detail"]["error"] == "Fallo de prueba"


def test_openapi_exposes_exactly_the_capability_operations():
    spec = client.get("/openapi.json").json()
    operation_ids = {
        operation["operationId"]
        for path in spec["paths"].values()
        for operation in path.values()
        if isinstance(operation, dict) and "operationId" in operation
    }
    assert operation_ids == {
        "get_status",
        "list_documents",
        "create_document",
        "inspect_document",
        "execute_python",
        "recompute_document",
        "export_document",
    }
