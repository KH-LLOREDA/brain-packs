from __future__ import annotations

from conftest import token


def test_bridge_requires_preview_or_editor_surface(client):
    assert client.get("/bridge").status_code == 422
    assert client.get("/bridge", params={"token": "bad"}).status_code == 401
    api_token = token(surface="api")
    assert client.get("/bridge", params={"token": api_token}).status_code == 403


def test_bridge_uses_explicit_origins_channel_and_structured_bytes(client):
    for surface in ("preview", "editor"):
        response = client.get("/bridge", params={"token": token(surface=surface)})
        assert response.status_code == 200
        html = response.text
        assert response.headers["cache-control"] == "no-store"
        assert 'src="/app/?host=parent"' in html
        assert '"brain.cadcraft"' in html
        assert "document.referrer" in html
        assert "referrer.origin" in html
        assert "event.origin === brainOrigin" in html
        assert "window.location.origin" in html
        assert "cadcraft:ready" in html
        assert "cadcraft:open" in html
        assert "cadcraft:save" in html
        assert "cadcraft:dirty" in html
        assert "cadcraft:failed" in html
        assert '"*"' not in html
        assert "base64" not in html
        assert "bytes: data.bytes" in html
        assert "bytes: message.bytes" in html


def test_bridge_never_reflects_token_into_html(client):
    value = token(surface="preview")
    response = client.get("/bridge", params={"token": value})
    assert response.status_code == 200
    assert value not in response.text
