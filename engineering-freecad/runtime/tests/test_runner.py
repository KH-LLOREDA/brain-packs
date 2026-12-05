from __future__ import annotations

import asyncio
import os
import sys
import textwrap
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from freecad_service.runner import FreeCADRunError, FreeCADRunner  # noqa: E402

# Sustituye a FreeCADCmd: ejecuta la acción que pide el código del request sobre
# la carpeta de trabajo, como haría el código de un usuario.
FAKE_FREECAD = textwrap.dedent(
    """\
    #!{python}
    import json, os, pathlib, sys
    request = json.loads(pathlib.Path(os.environ["BRAIN_FREECAD_REQUEST"]).read_text())
    work = pathlib.Path(os.environ["BRAIN_FREECAD_REQUEST"]).parent
    action = request.get("code", "")
    document = pathlib.Path(request.get("document_path", work / "none"))
    result = {{"success": True, "saved": True, "secret_visible": "FREECAD_API_SECRET" in os.environ,
              "home": os.environ.get("HOME"), "seen": document.read_bytes().decode() if document.is_file() else None}}
    if action == "save":
        document.write_bytes(b"nuevo")
    elif action == "fail":
        document.write_bytes(b"roto")
        result = {{"success": False, "error": "fallo"}}
    elif action == "symlink":
        document.unlink()
        document.symlink_to(sys.argv[1])
    elif action == "orphan":
        import subprocess
        subprocess.Popen(["sleep", "30"], start_new_session=True)
    elif action == "export":
        output = pathlib.Path(request["output_path"])
        output.parent.mkdir()
        output.write_bytes(b"STEP")
    elif action == "export_dir_symlink":
        output = pathlib.Path(request["output_path"])
        target = pathlib.Path(sys.argv[1]).parent
        output.parent.symlink_to(target, target_is_directory=True)
    pathlib.Path(os.environ["BRAIN_FREECAD_RESPONSE"]).write_text(json.dumps(result))
    """
)


@pytest.fixture()
def runner(tmp_path, monkeypatch):
    fake = tmp_path / "FreeCADCmd"
    fake.write_text(FAKE_FREECAD.format(python=sys.executable))
    fake.chmod(0o755)
    secret_file = tmp_path / "secreto.txt"
    secret_file.write_text("de otro usuario")
    monkeypatch.setenv("FREECAD_CMD", str(fake))
    monkeypatch.setenv("FREECAD_API_SECRET", "no-debe-llegar")
    monkeypatch.delenv("FREECAD_WORKER_USERS", raising=False)
    instance = FreeCADRunner()
    # El "worker" es la ruta del fichero ajeno que el código intentará filtrar.
    instance.worker = secret_file
    return instance


def run(coroutine):
    return asyncio.run(coroutine)


def test_worker_gets_a_copy_and_no_secret(runner, tmp_path):
    document = tmp_path / "data" / "document.FCStd"
    document.parent.mkdir()
    document.write_bytes(b"original")
    result = run(runner.run({"command": "execute", "code": "save"}, document=document, save=True))
    assert result["secret_visible"] is False
    assert result["seen"] == "original"
    assert result["home"] != str(Path.home())
    assert document.read_bytes() == b"nuevo"


def test_without_save_or_on_failure_the_document_is_untouched(runner, tmp_path):
    document = tmp_path / "document.FCStd"
    document.write_bytes(b"original")
    run(runner.run({"command": "execute", "code": "save"}, document=document, save=False))
    assert document.read_bytes() == b"original"
    result = run(runner.run({"command": "execute", "code": "fail"}, document=document, save=True))
    assert result["success"] is False
    assert document.read_bytes() == b"original"


def test_symlinked_document_is_not_copied_back(runner, tmp_path):
    document = tmp_path / "document.FCStd"
    document.write_bytes(b"original")
    with pytest.raises(FreeCADRunError):
        run(runner.run({"command": "execute", "code": "symlink"}, document=document, save=True))
    assert document.read_bytes() == b"original"


def test_export_is_moved_to_its_target(runner, tmp_path):
    document = tmp_path / "document.FCStd"
    document.write_bytes(b"original")
    target = tmp_path / "exports" / "abc" / "pieza.step"
    run(runner.run({"command": "export", "code": "export"}, document=document, export_to=target))
    assert target.read_bytes() == b"STEP"


def test_export_through_a_symlinked_directory_is_rejected(runner, tmp_path):
    document = tmp_path / "document.FCStd"
    document.write_bytes(b"original")
    target = tmp_path / "exports" / "abc" / "secreto.txt"
    with pytest.raises(FreeCADRunError):
        run(runner.run({"command": "export", "code": "export_dir_symlink"}, document=document, export_to=target))
    assert not target.exists()


def test_an_orphaned_child_does_not_block_the_operation(runner, tmp_path):
    import time

    started = time.monotonic()
    result = run(runner.run({"command": "execute", "code": "orphan"}, timeout_seconds=10))
    assert result["success"] is True
    assert time.monotonic() - started < 5


def test_worker_users_require_root(monkeypatch):
    if os.geteuid() == 0:
        pytest.skip("como root la configuración es válida")
    monkeypatch.setenv("FREECAD_WORKER_USERS", "cad1")
    with pytest.raises(RuntimeError, match="root"):
        FreeCADRunner()


def test_response_must_be_an_object(runner, tmp_path):
    fake = Path(os.environ["FREECAD_CMD"])
    fake.write_text(
        f"#!{sys.executable}\nimport os, pathlib\n"
        "pathlib.Path(os.environ['BRAIN_FREECAD_RESPONSE']).write_text('[1]')\n"
    )
    with pytest.raises(FreeCADRunError):
        run(runner.run({"command": "status"}))
