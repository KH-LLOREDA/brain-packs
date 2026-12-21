from __future__ import annotations

from pathlib import Path

import yaml

PACK = Path(__file__).resolve().parents[2]


def load(relative: str):
    return yaml.safe_load((PACK / relative).read_text())


def test_pack_service_handler_and_capability_contract():
    pack = load("pack.yaml")
    assert pack["id"] == "engineering-cadcraft"
    assert pack["version"] == "0.1.0"
    assert pack["requires_brain"] == ">=3.3.9"

    service = load("services/cadcraft.yaml")
    assert service["image"] == "registry.khlloreda.es/cadcraft:0.1.0"
    assert service["ports"] == [8080]
    assert service["generate_secrets"] == ["CADCRAFT_API_SECRET"]
    assert "volumes" not in service
    connection = service["provides"]["connection"]
    assert connection["slug"] == "cadcraft"
    assert connection["spec_path"] == "/openapi.json"
    assert connection["auth_type"] == "embed_user"
    assert connection["auth_token_env"] == "CADCRAFT_API_SECRET"
    assert connection["timeout"] == 180

    handler = load("handlers/cadcraft.yaml")
    assert handler["service"] == "cadcraft"
    assert "metadata" not in handler["match"]
    assert "image/vnd.dxf" in handler["match"]["mime"]
    assert "image/dxf" in handler["match"]["mime"]
    assert handler["surfaces"]["preview"]["embed"] == "{service_url}/bridge"
    assert handler["surfaces"]["editor"]["embed"] == "{service_url}/bridge"
    assert handler["auth"] == "embed_token"
    assert handler["capabilities"] == ["cadcraft_2d"]

    capability = load("capabilities/cadcraft.yaml")[0]
    assert capability["category"] == "engineering"
    assert capability["tools"] == [
        "cadcraft_create_drawing",
        "cadcraft_edit_drawing",
        "cadcraft_inspect_drawing",
        "cadcraft_render_drawing",
    ]
    assert (PACK / "skills" / "cadcraft_dxf_workflow" / "SKILL.md").is_file()


def test_dockerfile_pins_real_cli_and_web_build_and_non_root_runtime():
    dockerfile = (PACK / "runtime" / "Dockerfile").read_text()
    assert "9cbdae5bf011f1a44c1e1008073a60cda0fd1880" in dockerfile
    assert "cargo build --release --locked -p cadcraft-cli" in dockerfile
    assert "trunk build --release" in dockerfile
    assert "USER cadcraft" in dockerfile
    assert "HEALTHCHECK" in dockerfile
    assert "COPY --from=cadcraft-build /src/dist/web /app/static" in dockerfile


def test_repository_catalog_mentions_pack():
    readme = (PACK.parent / "README.md").read_text()
    assert "`engineering-cadcraft`" in readme
    assert "`cadcraft_2d`" in readme
