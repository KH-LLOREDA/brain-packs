from __future__ import annotations

import base64
import json
import os
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path

import jwt
import pytest
from fastapi.testclient import TestClient

RUNTIME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RUNTIME))
os.environ["CADCRAFT_API_SECRET"] = "cadcraft-unit-test-secret"
os.environ["CADCRAFT_STATIC_DIR"] = str(RUNTIME / "static-for-tests-not-mounted")

from cadcraft_service import api, settings  # noqa: E402
from cadcraft_service.mcp import MCPError  # noqa: E402

SECRET = os.environ["CADCRAFT_API_SECRET"]
EMAIL = "cad@example.com"
DXF_BYTES = b"0\nSECTION\n2\nENTITIES\n0\nENDSEC\n0\nEOF\n"
PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def token(email: str = EMAIL, surface: str = "api", **extra) -> str:
    now = int(time.time())
    claims = {
        "iss": "brain",
        "aud": "brain.embed",
        "sub": email,
        "surface": surface,
        "iat": now,
        "exp": now + 600,
    }
    claims.update(extra)
    return jwt.encode(claims, SECRET, algorithm="HS256")


def auth(email: str = EMAIL) -> dict[str, str]:
    return {"Authorization": f"Bearer {token(email)}"}


def b64(data: bytes = DXF_BYTES) -> str:
    return base64.b64encode(data).decode("ascii")


def brain_file(name: str = "part.dxf", data: bytes = DXF_BYTES, **extra) -> dict:
    return {
        "filename": name,
        "mime_type": "image/dxf",
        "content_base64": b64(data),
        **extra,
    }


def text_block(value) -> list[dict[str, str]]:
    return [{"type": "text", "text": json.dumps(value)}]


class Harness:
    def __init__(self):
        self.sessions: list[FakeMCP] = []
        self.fail_tool: str | None = None
        self.omit_save = False


class FakeMCP:
    def __init__(self, root: Path, harness: Harness):
        self.root = root
        self.harness = harness
        self.calls: list[tuple[str, dict]] = []
        self.closed = False
        self.source_data = DXF_BYTES

    async def call(self, name: str, arguments: dict):
        self.calls.append((name, arguments))
        if self.harness.fail_tool == name:
            raise MCPError(f"fallo fake en {self.root / 'source.dxf'}")
        if name == "new_drawing":
            return text_block({"metric": arguments["metric"]})
        if name == "open":
            self.source_data = Path(arguments["path"]).read_bytes()
            return text_block({"opened": True})
        if name == "execute":
            return text_block({"executed": arguments["command"]})
        if name == "inspect_drawing":
            return text_block(
                {
                    "entityCount": 2,
                    "counts": {"Line": 2},
                    "arguments": arguments,
                    "path": str(self.root / "source.dxf"),
                }
            )
        if name == "save":
            if not self.harness.omit_save:
                Path(arguments["path"]).write_bytes(
                    self.source_data + b"%FAKE-CADCraft-SAVE%\n"
                )
            return text_block({"saved": True})
        if name == "render":
            return [{"type": "image", "mimeType": "image/png", "data": b64(PNG_BYTES)}]
        raise AssertionError(f"Tool inesperada: {name}")

    async def close(self):
        self.closed = True


@pytest.fixture
def harness():
    return Harness()


@pytest.fixture
def client(harness):
    @asynccontextmanager
    async def factory(root: Path):
        backend = FakeMCP(root, harness)
        harness.sessions.append(backend)
        try:
            yield backend
        finally:
            await backend.close()

    previous = api.app.state.mcp_session_factory
    api.app.state.mcp_session_factory = factory
    settings.get_settings.cache_clear()
    with TestClient(api.app) as test_client:
        yield test_client
    api.app.state.mcp_session_factory = previous
    settings.get_settings.cache_clear()


def assert_cleaned_up(harness: Harness):
    assert harness.sessions
    for session in harness.sessions:
        assert session.closed
        assert not session.root.exists()
