from __future__ import annotations

import json
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MAX_COMMANDS = 100
MAX_COMMAND_PARAMS_BYTES = 64 * 1024

# El API ya controla el ciclo del documento. Estos comandos podrían eludir el
# formato DXF, la confinación del flujo o ejecutar código fuera del MVP.
BLOCKED_COMMANDS = {
    "appload",
    "arx",
    "command_line",
    "export",
    "lisp",
    "new",
    "open",
    "plot",
    "publish",
    "qsave",
    "recover",
    "render",
    "save",
    "saveas",
    "script",
    "sh",
    "shell",
    "vlisp",
    "wblock",
}


class BrainFile(BaseModel):
    """Fichero materializado por Brain desde un artifact_id o ruta del workspace."""

    model_config = ConfigDict(json_schema_extra={"x-brain-file": True})

    filename: str = Field(min_length=1, max_length=255)
    mime_type: str = Field(default="application/octet-stream", max_length=200)
    content_base64: str = Field(min_length=1)
    # Los rellena Brain al materializar un artifact_id; no los escribe el LLM.
    artifact_id: str | None = None
    external_id: str | None = None
    handler: str | None = None


class DrawingCommand(BaseModel):
    command: str = Field(min_length=1, max_length=100)
    params: dict[str, Any] = Field(default_factory=dict)

    @field_validator("command")
    @classmethod
    def safe_command(cls, value: str) -> str:
        command = value.strip()
        if not command or any(char in command for char in "\x00\r\n"):
            raise ValueError("command debe ser un identificador de una sola línea")
        if command.startswith("(") or command.lower() in BLOCKED_COMMANDS:
            raise ValueError(f"Comando no permitido por el runtime DXF: {command}")
        return command

    @model_validator(mode="after")
    def bounded_params(self):
        encoded = json.dumps(
            self.params, ensure_ascii=False, separators=(",", ":")
        ).encode("utf-8")
        if len(encoded) > MAX_COMMAND_PARAMS_BYTES:
            raise ValueError("params de un comando supera 64 KiB")
        return self


class CreateDrawingRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    commands: list[DrawingCommand] = Field(
        default_factory=list, max_length=MAX_COMMANDS
    )
    metric: bool = True


class EditDrawingRequest(BaseModel):
    document: BrainFile
    commands: list[DrawingCommand] = Field(
        default_factory=list, max_length=MAX_COMMANDS
    )
    save_as: str | None = Field(default=None, max_length=255)

    @field_validator("save_as")
    @classmethod
    def empty_as_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class InspectDrawingRequest(BaseModel):
    document: BrainFile
    entities: bool = False
    limit: int = Field(default=100, ge=0, le=1000)


class RenderDrawingRequest(BaseModel):
    document: BrainFile
    width: int = Field(default=1600, ge=16, le=4096)
    height: int | None = Field(default=None, ge=16, le=4096)
    background: Literal["white", "dark", "paper"] | str = "white"

    @field_validator("background")
    @classmethod
    def valid_background(cls, value: str) -> str:
        value = value.strip()
        if value in {"white", "dark", "paper"}:
            return value
        if len(value) == 7 and value.startswith("#"):
            try:
                int(value[1:], 16)
            except ValueError:
                pass
            else:
                return value.lower()
        raise ValueError("background debe ser white, dark, paper o #rrggbb")
