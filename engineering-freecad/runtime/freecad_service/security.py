from __future__ import annotations

import os
from typing import Any

import jwt
from fastapi import HTTPException, status

ISSUER = "brain"
AUDIENCE = "brain.embed"
ALGORITHM = "HS256"


def _secret() -> str:
    secret = os.environ.get("FREECAD_API_SECRET", "").strip()
    if not secret:
        raise RuntimeError("FREECAD_API_SECRET no configurado")
    return secret


def verify_token(token: str) -> dict[str, Any]:
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token Bearer obligatorio",
        )
    try:
        return jwt.decode(
            token,
            _secret(),
            algorithms=[ALGORITHM],
            audience=AUDIENCE,
            issuer=ISSUER,
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token FreeCAD inválido o caducado",
        ) from exc


def require_surface(claims: dict[str, Any], surface: str) -> None:
    """Brain firma con el mismo secreto el token de las tools (``api``) y el del
    visor (``preview``); el del visor viaja en URLs y no debe abrir la API."""
    if claims.get("surface") != surface:
        raise HTTPException(status_code=403, detail="Token no válido para esta ruta")


def user_id(claims: dict[str, Any]) -> str:
    subject = str(claims.get("sub") or "").strip().lower()
    if not subject:
        raise HTTPException(status_code=401, detail="El token no contiene sub")
    return subject
