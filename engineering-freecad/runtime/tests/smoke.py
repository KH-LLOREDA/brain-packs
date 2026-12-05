"""Prueba E2E contra un runtime FreeCAD real. Solo usa la stdlib.

FREECAD_BASE_URL=http://127.0.0.1:3002 FREECAD_API_SECRET=... python tests/smoke.py
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import math
import os
import time
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = os.environ.get("FREECAD_BASE_URL", "http://127.0.0.1:3002").rstrip("/")
SECRET = os.environ["FREECAD_API_SECRET"].encode("utf-8")


def b64url(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def token(subject="cad-smoke@example.com", artifact_id="tool"):
    now = int(time.time())
    header = b64url(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    payload = b64url(
        json.dumps(
            {
                "iss": "brain",
                "aud": "brain.embed",
                "sub": subject,
                "iat": now,
                "exp": now + 3600,
                "handler": "freecad",
                "artifact_id": artifact_id,
                "external_id": artifact_id,
                "surface": "api" if artifact_id == "tool" else "preview",
            },
            separators=(",", ":"),
        ).encode()
    )
    signature = b64url(hmac.new(SECRET, f"{header}.{payload}".encode(), hashlib.sha256).digest())
    return f"{header}.{payload}.{signature}"


def request(method, path, body=None, subject="cad-smoke@example.com", expected=200):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        BASE_URL + path,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token(subject)}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=150) as response:
            status = response.status
            payload = json.loads(response.read())
    except urllib.error.HTTPError as exc:
        status = exc.code
        payload = json.loads(exc.read())
    assert status == expected, (method, path, status, payload)
    return payload


def main():
    health = json.loads(urllib.request.urlopen(BASE_URL + "/health", timeout=10).read())
    assert health["status"] == "ok" and health["freecad_command_available"]
    status = request("GET", "/v1/status")
    print("FreeCAD:", ".".join(status["freecad_version"][:3]))

    created = request("POST", "/v1/documents", {"label": "Bloque paramétrico Smoke"})
    document_id = created["document_id"]
    assert created["artifact"]["handler"] == "freecad"

    code = """
body = doc.getObject('Body') or doc.addObject('PartDesign::Body', 'Body')
box = doc.getObject('Box')
if box is None:
    box = doc.addObject('PartDesign::AdditiveBox', 'Box')
    body.addObject(box)
box.Length = 80.0
box.Width = 40.0
box.Height = 10.0
doc.recompute()
result = {'valid': box.Shape.isValid(), 'volume_mm3': box.Shape.Volume}
"""
    modeled = request("POST", f"/v1/documents/{document_id}/execute", {"code": code})
    assert modeled["result"]["valid"] is True
    assert math.isclose(modeled["result"]["volume_mm3"], 32000.0, abs_tol=1e-6)

    inspected = request("GET", f"/v1/documents/{document_id}")
    objects = {item["name"]: item for item in inspected["document"]["objects"]}
    assert objects["Box"]["shape"]["solid_count"] == 1
    assert objects["Box"]["shape"]["bounding_box_mm"]["x_length"] == 80.0

    changed = request(
        "POST",
        f"/v1/documents/{document_id}/execute",
        {
            "code": "box = doc.getObject('Box'); box.Length = 100.0; doc.recompute(); result = {'volume_mm3': box.Shape.Volume}"
        },
    )
    assert math.isclose(changed["result"]["volume_mm3"], 40000.0, abs_tol=1e-6)
    inspected = request("GET", f"/v1/documents/{document_id}")
    objects = {item["name"]: item for item in inspected["document"]["objects"]}
    box = objects["Box"]["shape"]
    assert box["is_valid"] and math.isclose(box["volume_mm3"], 40000.0, abs_tol=1e-6)
    assert box["bounding_box_mm"]["x_length"] == 100.0

    artifacts = {}
    for export_format in ("step", "stl", "3mf", "obj"):
        export_request: dict[str, object] = {
            "format": export_format,
            "filename": "bloque-parametrico",
        }
        # OBJ ejercita la selección automática: debe elegir el Body sin
        # duplicar Box ni incluir los ejes infinitos del origen.
        expected_objects = ["Body"]
        if export_format != "obj":
            export_request["object_names"] = ["Box"]
            expected_objects = ["Box"]
        exported = request(
            "POST",
            f"/v1/documents/{document_id}/export",
            export_request,
        )
        assert exported["export"]["file_size_bytes"] > 100
        assert exported["export"]["objects"] == expected_objects
        artifacts[export_format] = exported["artifact"]

    for export_format, artifact in artifacts.items():
        download_token = token(artifact_id=artifact["external_id"])
        url = f"{BASE_URL}/artifacts/{artifact['external_id']}/download?{urllib.parse.urlencode({'token': download_token})}"
        with urllib.request.urlopen(url, timeout=20) as response:
            content = response.read()
        assert len(content) > 100
        print(f"Export {export_format.upper()}: {len(content)} bytes")

    assert request("GET", f"/v1/documents/{document_id}", subject="other@example.com", expected=404)
    request("POST", f"/v1/documents/{document_id}/execute", {"code": "raise ValueError('smoke')"}, expected=422)
    request(
        "POST",
        f"/v1/documents/{document_id}/execute",
        {"code": "import time; time.sleep(10)", "timeout_seconds": 1},
        expected=422,
    )

    # El timeout no destruye el último guardado correcto.
    final = request("GET", f"/v1/documents/{document_id}")
    objects = {item["name"]: item for item in final["document"]["objects"]}
    assert math.isclose(objects["Box"]["shape"]["volume_mm3"], 40000.0, abs_tol=1e-6)
    print(
        json.dumps(
            {
                "status": "ok",
                "document_id": document_id,
                "volume_mm3": 40000.0,
                "dimensions_mm": [100, 40, 10],
                "exports": sorted(artifacts),
                "user_isolation": True,
                "timeout_recovery": True,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
