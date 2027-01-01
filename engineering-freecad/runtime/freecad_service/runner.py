from __future__ import annotations

import asyncio
import json
import os
import pwd
import shutil
import signal
import stat
import sys
import tempfile
import uuid
from pathlib import Path
from typing import Any

# Variables que el worker hereda. El resto del entorno de la API (en especial
# FREECAD_API_SECRET) nunca llega al código del usuario.
WORKER_ENV_KEYS = ("PATH", "LANG", "LC_ALL")


class FreeCADRunError(Exception):
    def __init__(self, message: str, *, result: dict[str, Any] | None = None):
        super().__init__(message)
        self.result = result or {}


class FreeCADRunner:
    """Ejecuta una operación por proceso FreeCADCmd.

    Con ``FREECAD_WORKER_USERS`` (p. ej. ``cad1,cad2``) cada operación corre con
    uno de esos usuarios del sistema, uno por operación simultánea: el worker solo
    ve una copia del documento en su carpeta temporal, no puede leer ``/data`` ni
    escribir en ``/app``, y al terminar se matan todos sus procesos. Requiere que
    la API corra como root. Sin la variable, el worker corre con el usuario de la
    API y sin aislamiento (solo desarrollo y tests).
    """

    def __init__(self) -> None:
        self.command = os.environ.get("FREECAD_CMD", "/usr/bin/FreeCADCmd")
        self.worker = Path(__file__).resolve().parent.parent / "freecad_worker.py"
        self.default_timeout = int(os.environ.get("FREECAD_DEFAULT_TIMEOUT", "45"))
        self.max_timeout = int(os.environ.get("FREECAD_MAX_TIMEOUT", "120"))
        users = [u.strip() for u in os.environ.get("FREECAD_WORKER_USERS", "").split(",") if u.strip()]
        if users and os.geteuid() != 0:
            raise RuntimeError("FREECAD_WORKER_USERS requiere que la API corra como root")
        self.isolated = bool(users)
        self._accounts = [pwd.getpwnam(user) for user in users]
        slots = len(self._accounts) or int(os.environ.get("FREECAD_MAX_CONCURRENCY", "2"))
        self._slots: asyncio.Queue[int] | None = None
        self._slot_count = slots

    def _queue(self) -> asyncio.Queue[int]:
        if self._slots is None:
            self._slots = asyncio.Queue()
            for index in range(self._slot_count):
                self._slots.put_nowait(index)
        return self._slots

    async def run(
        self,
        payload: dict[str, Any],
        *,
        document: Path | None = None,
        save: bool = False,
        export_to: Path | None = None,
        timeout_seconds: int | None = None,
    ) -> dict[str, Any]:
        """Ejecuta ``payload`` en el worker.

        ``document`` se copia a la carpeta temporal (si existe) y, con ``save`` y
        éxito, el resultado vuelve a esa ruta. ``export_to`` recibe el fichero
        exportado. Un fallo o timeout no toca nada fuera de la carpeta temporal.
        """
        timeout = min(max(int(timeout_seconds or self.default_timeout), 1), self.max_timeout)
        slot = await self._queue().get()
        try:
            account = self._accounts[slot] if self.isolated else None
            with tempfile.TemporaryDirectory(prefix="brain-freecad-") as temporary:
                work = Path(temporary)
                request = dict(payload)
                if document is not None:
                    request["document_path"] = str(work / "document.FCStd")
                    if document.is_file():
                        shutil.copyfile(document, work / "document.FCStd")
                if export_to is not None:
                    request["output_path"] = str(work / "export" / export_to.name)
                (work / "request.json").write_text(json.dumps(request), encoding="utf-8")
                if account is not None:
                    for path in [work, *work.iterdir()]:
                        os.chown(path, account.pw_uid, account.pw_gid)

                result = await self._execute(work, account, timeout)
                if save and result.get("saved") and document is not None:
                    _take(work / "document.FCStd", document, work)
                if export_to is not None:
                    _take(work / "export" / export_to.name, export_to, work)
                return result
        finally:
            self._queue().put_nowait(slot)

    async def _execute(self, work: Path, account: pwd.struct_passwd | None, timeout: int) -> dict[str, Any]:
        environment = {key: os.environ[key] for key in WORKER_ENV_KEYS if key in os.environ}
        environment.update(
            HOME=str(work),
            TMPDIR=str(work),
            BRAIN_FREECAD_REQUEST=str(work / "request.json"),
            BRAIN_FREECAD_RESPONSE=str(work / "response.json"),
        )
        # La salida va a ficheros de la API, no a tuberías: un proceso que el
        # código del usuario deje vivo heredaría la tubería y bloquearía la espera.
        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            process = await asyncio.create_subprocess_exec(
                *_as_account(account),
                self.command,
                str(self.worker),
                stdin=asyncio.subprocess.DEVNULL,
                stdout=stdout,
                stderr=stderr,
                start_new_session=True,
                cwd=str(work),
                env=environment,
            )
            try:
                await asyncio.wait_for(process.wait(), timeout=timeout)
            except asyncio.TimeoutError as exc:
                raise FreeCADRunError(
                    f"FreeCAD superó el timeout de {timeout} s; el proceso fue terminado",
                    result={"error": "timeout", "timeout_seconds": timeout},
                ) from exc
            finally:
                _kill_group(process.pid)
                if account is not None:
                    await _kill_account(account)
                await process.wait()
            stdout_text = _tail(stdout)
            stderr_text = _tail(stderr)

        try:
            result = json.loads(_read_regular(work / "response.json", work))
        except (OSError, ValueError) as exc:
            raise FreeCADRunError(
                "FreeCAD terminó sin devolver resultado",
                result={
                    "returncode": process.returncode,
                    "stdout": stdout_text,
                    "stderr": stderr_text,
                },
            ) from exc
        if not isinstance(result, dict):
            raise FreeCADRunError("FreeCAD devolvió un resultado no válido")
        result["stdout"] = stdout_text
        result["stderr"] = stderr_text
        result["returncode"] = process.returncode
        return result


def _tail(handle: Any, limit: int = 16000) -> str:
    handle.seek(0, os.SEEK_END)
    handle.seek(max(handle.tell() - limit, 0))
    return handle.read().decode("utf-8", errors="replace")


def _as_account(account: pwd.struct_passwd | None) -> list[str]:
    # setpriv en lugar de user=/group= de subprocess: uvloop (uvicorn) no los admite.
    if account is None:
        return []
    return [
        "setpriv",
        f"--reuid={account.pw_uid}",
        f"--regid={account.pw_gid}",
        "--clear-groups",
        "--",
    ]


def _kill_group(pid: int) -> None:
    try:
        os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        # El grupo ya terminó: no queda nada que matar.
        pass


async def _kill_account(account: pwd.struct_passwd) -> None:
    """Mata todo proceso del usuario del worker, incluidos los que salieron del grupo.

    ``kill(-1)`` desde ese mismo usuario alcanza a todos sus procesos (y a sí mismo).
    """
    process = await asyncio.create_subprocess_exec(
        *_as_account(account),
        sys.executable,
        "-c",
        "import os, signal; os.kill(-1, signal.SIGKILL)",
        env={},
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.DEVNULL,
    )
    await process.wait()


def _read_regular(path: Path, root: Path) -> bytes:
    """Lee un fichero regular de la carpeta del worker sin seguir enlaces."""
    if Path(os.path.realpath(path.parent)) != Path(os.path.realpath(root)) / path.parent.relative_to(root):
        raise OSError(f"Ruta fuera de la carpeta de trabajo: {path}")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise OSError(f"No es un fichero regular: {path.name}")
        with os.fdopen(descriptor, "rb", closefd=False) as handle:
            return handle.read()
    finally:
        os.close(descriptor)


def _take(source: Path, target: Path, root: Path) -> None:
    """Copia de forma atómica un fichero producido por el worker a ``/data``."""
    try:
        content = _read_regular(source, root)
    except OSError as exc:
        raise FreeCADRunError(f"FreeCAD no generó un fichero válido: {source.name}") from exc
    if not content:
        raise FreeCADRunError(f"FreeCAD generó un fichero vacío: {source.name}")
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(f".{target.name}.{uuid.uuid4().hex}.tmp")
    temporary.write_bytes(content)
    temporary.replace(target)
