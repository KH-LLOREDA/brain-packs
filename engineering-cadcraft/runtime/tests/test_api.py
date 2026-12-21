from __future__ import annotations

import base64
import json
import uuid

import jwt

from cadcraft_service import settings
from conftest import (
    DXF_BYTES,
    EMAIL,
    PNG_BYTES,
    SECRET,
    assert_cleaned_up,
    auth,
    b64,
    brain_file,
    token,
)


COMMANDS = [{"command": "circle", "params": {"center": [5, 5], "radius": 2}}]


def create_payload(**extra):
    return {"name": "plate.dxf", "commands": COMMANDS, "metric": True, **extra}


def test_openapi_marks_brain_files_and_operation_ids(client):
    spec = client.get("/openapi.json").json()
    assert spec["components"]["schemas"]["BrainFile"]["x-brain-file"] is True
    operations = {
        operation["operationId"]
        for path in spec["paths"].values()
        for operation in path.values()
        if isinstance(operation, dict) and "operationId" in operation
    }
    assert {
        "create_drawing",
        "edit_drawing",
        "inspect_drawing",
        "render_drawing",
    } <= operations
    for path in ("/v1/drawings/edit", "/v1/drawings/inspect", "/v1/drawings/render"):
        body = spec["paths"][path]["post"]["requestBody"]["content"][
            "application/json"
        ]["schema"]
        model_name = body["$ref"].rsplit("/", 1)[1]
        document = spec["components"]["schemas"][model_name]["properties"]["document"]
        assert document["$ref"].endswith("/BrainFile")


def test_health_is_public_and_reports_pinned_runtime(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["cadcraft_version"] == "0.22.1"
    assert (
        response.json()["cadcraft_commit"] == "9cbdae5bf011f1a44c1e1008073a60cda0fd1880"
    )
    assert response.json()["formats"] == ["dxf"]


def test_api_requires_api_surface_and_email_subject(client):
    assert client.post("/v1/drawings", json=create_payload()).status_code == 401
    preview = {"Authorization": f"Bearer {token(surface='preview')}"}
    assert (
        client.post("/v1/drawings", headers=preview, json=create_payload()).status_code
        == 403
    )
    bad_subject = {"Authorization": f"Bearer {token(email='not-an-email')}"}
    assert (
        client.post(
            "/v1/drawings", headers=bad_subject, json=create_payload()
        ).status_code
        == 401
    )
    wrong_issuer = jwt.encode(
        {
            "iss": "other",
            "aud": "brain.embed",
            "sub": EMAIL,
            "surface": "api",
            "exp": 4102444800,
        },
        SECRET,
        algorithm="HS256",
    )
    assert (
        client.post(
            "/v1/drawings",
            headers={"Authorization": f"Bearer {wrong_issuer}"},
            json=create_payload(),
        ).status_code
        == 401
    )


def test_create_drawing_returns_editable_dxf_and_inspection(client, harness):
    response = client.post(
        "/v1/drawings", headers=auth(), json=create_payload(name="plate")
    )
    assert response.status_code == 200, response.text
    result = response.json()
    artifact = result["artifact"]
    assert artifact["handler"] == "cadcraft"
    assert artifact["name"] == "plate.dxf"
    assert artifact["mime"] == "image/dxf"
    assert str(uuid.UUID(artifact["external_id"])) == artifact["external_id"]
    assert artifact["artifact_id"] == artifact["external_id"]
    assert base64.b64decode(artifact["content_base64"]).startswith(DXF_BYTES)
    assert result["inspection"]["entityCount"] == 2
    assert "ruta interna" in result["inspection"]["path"]
    session = harness.sessions[0]
    assert [name for name, _args in session.calls] == [
        "new_drawing",
        "execute",
        "inspect_drawing",
        "save",
    ]
    assert session.calls[0][1] == {"metric": True}
    assert session.calls[1][1] == {"command": "circle", "params": COMMANDS[0]["params"]}
    assert_cleaned_up(harness)


def test_edit_drawing_preserves_external_id(client, harness):
    artifact_id = str(uuid.uuid4())
    external_id = str(uuid.uuid4())
    response = client.post(
        "/v1/drawings/edit",
        headers=auth(),
        json={
            "document": brain_file(
                artifact_id=artifact_id, external_id=external_id, handler="cadcraft"
            ),
            "commands": COMMANDS,
        },
    )
    assert response.status_code == 200, response.text
    artifact = response.json()["artifact"]
    assert artifact["artifact_id"] == artifact_id
    assert artifact["external_id"] == external_id
    assert artifact["name"] == "part.dxf"
    assert [name for name, _args in harness.sessions[0].calls] == [
        "open",
        "execute",
        "inspect_drawing",
        "save",
    ]
    assert_cleaned_up(harness)


def test_edit_save_as_creates_copy_with_new_external_id(client, harness):
    artifact_id = str(uuid.uuid4())
    response = client.post(
        "/v1/drawings/edit",
        headers=auth(),
        json={
            "document": brain_file(artifact_id=artifact_id, handler="cadcraft"),
            "commands": [],
            "save_as": "copy",
        },
    )
    assert response.status_code == 200
    artifact = response.json()["artifact"]
    assert artifact["external_id"] != artifact_id
    assert str(uuid.UUID(artifact["external_id"])) == artifact["external_id"]
    assert artifact["name"] == "copy.dxf"
    assert_cleaned_up(harness)


def test_edit_rejects_dwg_before_starting_mcp(client, harness):
    response = client.post(
        "/v1/drawings/edit",
        headers=auth(),
        json={"document": brain_file(name="part.dwg"), "commands": []},
    )
    assert response.status_code == 422
    assert "solo acepta" in response.json()["detail"]
    assert harness.sessions == []


def test_inspect_drawing_does_not_save_or_create_artifact(client, harness):
    response = client.post(
        "/v1/drawings/inspect",
        headers=auth(),
        json={"document": brain_file(), "entities": True, "limit": 25},
    )
    assert response.status_code == 200
    result = response.json()
    assert "artifact" not in result
    assert result["inspection"]["arguments"] == {"entities": True, "limit": 25}
    assert [name for name, _args in harness.sessions[0].calls] == [
        "open",
        "inspect_drawing",
    ]
    assert_cleaned_up(harness)


def test_render_drawing_returns_png_artifact_and_inspection(client, harness):
    response = client.post(
        "/v1/drawings/render",
        headers=auth(),
        json={
            "document": brain_file(),
            "width": 800,
            "height": 600,
            "background": "#ffffff",
        },
    )
    assert response.status_code == 200, response.text
    result = response.json()
    artifact = result["artifact"]
    assert artifact["handler"] == "image"
    assert artifact["name"] == "part.png"
    assert artifact["mime"] == "image/png"
    assert base64.b64decode(artifact["content_base64"]) == PNG_BYTES
    assert result["inspection"]["entityCount"] == 2
    assert harness.sessions[0].calls[-1] == (
        "render",
        {"width": 800, "height": 600, "background": "#ffffff"},
    )
    assert_cleaned_up(harness)


def test_mcp_errors_are_clear_redacted_and_cleaned_up(client, harness):
    harness.fail_tool = "execute"
    response = client.post("/v1/drawings", headers=auth(), json=create_payload())
    assert response.status_code == 502
    assert "CADCraft no pudo completar" in response.json()["detail"]
    assert "ruta interna" in response.json()["detail"]
    assert "/tmp/" not in response.text
    assert_cleaned_up(harness)


def test_missing_saved_file_is_a_controlled_error(client, harness):
    harness.omit_save = True
    response = client.post("/v1/drawings", headers=auth(), json=create_payload())
    assert response.status_code == 502
    assert response.json()["detail"] == "CADCraft no generó el DXF de salida"
    assert_cleaned_up(harness)


def test_invalid_base64_is_rejected(client, harness):
    document = {**brain_file(), "content_base64": "not base64!"}
    response = client.post(
        "/v1/drawings/inspect",
        headers=auth(),
        json={"document": document},
    )
    assert response.status_code == 400
    assert harness.sessions == []


def test_document_limit_is_25_mb_and_configurable_only_downwards(
    client, harness, monkeypatch
):
    assert settings.get_settings().max_bytes == 25 * 1024 * 1024
    monkeypatch.setenv("CADCRAFT_MAX_MB", "0.00001")
    settings.get_settings.cache_clear()
    response = client.post(
        "/v1/drawings/inspect",
        headers=auth(),
        json={"document": brain_file(data=b"12345678901")},
    )
    assert response.status_code == 413
    assert harness.sessions == []
    monkeypatch.delenv("CADCRAFT_MAX_MB")
    settings.get_settings.cache_clear()


def test_command_list_and_dangerous_commands_are_bounded(client, harness):
    too_many = client.post(
        "/v1/drawings",
        headers=auth(),
        json=create_payload(commands=[{"command": "undo", "params": {}}] * 101),
    )
    assert too_many.status_code == 422
    lisp = client.post(
        "/v1/drawings",
        headers=auth(),
        json=create_payload(
            commands=[{"command": "appload", "params": {"path": "x.lsp"}}]
        ),
    )
    assert lisp.status_code == 422
    assert harness.sessions == []


def test_validation_errors_do_not_echo_file_base64(client):
    response = client.post(
        "/v1/drawings/inspect",
        headers=auth(),
        json={"document": {"filename": "bad.dwg", "content_base64": b64()}},
    )
    assert response.status_code == 422
    assert b64() not in response.text
    assert "input" not in json.dumps(response.json())
