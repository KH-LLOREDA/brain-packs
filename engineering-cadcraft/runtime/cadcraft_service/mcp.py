from __future__ import annotations

import asyncio
import json
import logging
import os
from collections import deque
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator, Protocol

from .settings import get_settings

logger = logging.getLogger(__name__)

PROTOCOL_VERSION = "2025-06-18"
MAX_STDIO_LINE = 64 * 1024 * 1024


class MCPError(RuntimeError):
    """Error controlado del transporte o de una tool CADCraft."""


class MCPTimeoutError(MCPError):
    """CADCraft no respondió dentro del plazo configurado."""


class MCPBackend(Protocol):
    async def call(
        self, name: str, arguments: dict[str, Any]
    ) -> list[dict[str, Any]]: ...


class StdioMCPClient:
    """Cliente MCP stdio mínimo: JSON-RPC 2.0 delimitado por saltos de línea."""

    def __init__(self, root: Path):
        self.root = root
        self.process: asyncio.subprocess.Process | None = None
        self._lock = asyncio.Lock()
        self._next_id = 0
        self._closed = False
        self._stderr_lines: deque[str] = deque(maxlen=32)
        self._stderr_task: asyncio.Task[None] | None = None

    @classmethod
    @asynccontextmanager
    async def session(cls, root: Path) -> AsyncIterator["StdioMCPClient"]:
        client = cls(root)
        try:
            await client.start()
            yield client
        finally:
            await client.close()

    @property
    def closed(self) -> bool:
        return self._closed

    def stderr_tail(self) -> str:
        return "\n".join(self._stderr_lines)

    async def start(self) -> None:
        settings = get_settings()
        try:
            self.process = await asyncio.create_subprocess_exec(
                settings.cadcraft_bin,
                "mcp",
                "--headless",
                "--automation-read-root",
                str(self.root),
                "--automation-write-root",
                str(self.root),
                cwd=str(self.root),
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                limit=MAX_STDIO_LINE,
                env={**os.environ, "CADCRAFT_CONFIG_DIR": ""},
            )
        except (OSError, ValueError) as exc:
            raise MCPError(f"No se pudo iniciar CADCraft: {exc}") from exc
        self._stderr_task = asyncio.create_task(self._drain_stderr())
        await self._request(
            "initialize",
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "brain-cadcraft", "version": "0.1.0"},
            },
        )
        await self._notify("notifications/initialized", {})

    async def call(self, name: str, arguments: dict[str, Any]) -> list[dict[str, Any]]:
        result = await self._request(
            "tools/call", {"name": name, "arguments": arguments}
        )
        content = result.get("content")
        if not isinstance(content, list):
            raise MCPError(f"CADCraft devolvió una respuesta sin content para {name}")
        if result.get("isError") is True:
            message = " ".join(
                str(item.get("text") or "")
                for item in content
                if isinstance(item, dict)
            ).strip()
            raise MCPError(message or f"CADCraft rechazó la tool {name}")
        return [item for item in content if isinstance(item, dict)]

    async def _request(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        async with self._lock:
            try:
                return await asyncio.wait_for(
                    self._request_locked(method, params),
                    timeout=get_settings().timeout_seconds,
                )
            except TimeoutError as exc:
                raise MCPTimeoutError(
                    f"CADCraft agotó el tiempo de espera en {method}"
                ) from exc

    async def _request_locked(
        self, method: str, params: dict[str, Any]
    ) -> dict[str, Any]:
        process = self._running_process()
        self._next_id += 1
        request_id = self._next_id
        await self._write(
            {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params}
        )
        assert process.stdout is not None
        while True:
            line = await process.stdout.readline()
            if not line:
                raise MCPError(f"CADCraft cerró stdio durante {method}")
            try:
                message = json.loads(line)
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                raise MCPError("CADCraft devolvió una línea JSON-RPC inválida") from exc
            if not isinstance(message, dict) or message.get("id") != request_id:
                # Notificaciones del servidor no pertenecen a esta petición.
                if isinstance(message, dict) and "id" not in message:
                    continue
                raise MCPError("CADCraft devolvió un id JSON-RPC inesperado")
            if "error" in message:
                error = message["error"]
                detail = (
                    error.get("message", str(error))
                    if isinstance(error, dict)
                    else str(error)
                )
                raise MCPError(f"Error MCP en {method}: {detail}")
            result = message.get("result")
            if not isinstance(result, dict):
                raise MCPError(f"Respuesta MCP inválida en {method}")
            return result

    async def _notify(self, method: str, params: dict[str, Any]) -> None:
        async with self._lock:
            self._running_process()
            await self._write({"jsonrpc": "2.0", "method": method, "params": params})

    def _running_process(self) -> asyncio.subprocess.Process:
        if self._closed or self.process is None or self.process.returncode is not None:
            raise MCPError("La sesión MCP de CADCraft no está activa")
        return self.process

    async def _write(self, message: dict[str, Any]) -> None:
        process = self._running_process()
        assert process.stdin is not None
        payload = (
            json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode(
                "utf-8"
            )
            + b"\n"
        )
        try:
            process.stdin.write(payload)
            await process.stdin.drain()
        except (BrokenPipeError, ConnectionResetError) as exc:
            raise MCPError("No se pudo escribir en la sesión MCP de CADCraft") from exc

    async def _drain_stderr(self) -> None:
        process = self.process
        if process is None or process.stderr is None:
            return
        try:
            while line := await process.stderr.readline():
                self._stderr_lines.append(
                    line.decode("utf-8", errors="replace").rstrip()[:4000]
                )
        except (asyncio.CancelledError, ValueError):
            return

    async def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        process = self.process
        if process is not None:
            if process.stdin is not None:
                process.stdin.close()
            if process.returncode is None:
                try:
                    await asyncio.wait_for(process.wait(), timeout=2)
                except TimeoutError:
                    process.terminate()
                    try:
                        await asyncio.wait_for(process.wait(), timeout=2)
                    except TimeoutError:
                        process.kill()
                        await process.wait()
            if self.stderr_tail():
                logger.debug("CADCraft stderr: %s", self.stderr_tail())
        if self._stderr_task is not None:
            try:
                await asyncio.wait_for(self._stderr_task, timeout=1)
            except (TimeoutError, asyncio.CancelledError):
                self._stderr_task.cancel()
