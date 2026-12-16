from __future__ import annotations

import hashlib
import secrets
from typing import Any

import jwt
from fastapi import HTTPException, status

from .settings import get_settings

ISSUER = "brain"
AUDIENCE = "brain.embed"
ALGORITHM = "HS256"


def verify_token(token: str) -> dict[str, Any]:
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token Bearer obligatorio")
    try:
        return jwt.decode(
            token,
            get_settings().api_secret,
            algorithms=[ALGORITHM],
            audience=AUDIENCE,
            issuer=ISSUER,
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token de firma inválido o caducado"
        ) from exc


def require_surface(claims: dict[str, Any], surface: str) -> None:
    """Brain firma con el mismo secreto el token de las tools (``api``) y el del
    visor (``preview``); el del visor viaja en URLs y no debe abrir la API."""
    if claims.get("surface") != surface:
        raise HTTPException(status_code=403, detail="Token no válido para esta ruta")


def user_email(claims: dict[str, Any]) -> str:
    subject = str(claims.get("sub") or "").strip().lower()
    if not subject:
        raise HTTPException(status_code=401, detail="El token no contiene sub")
    return subject


def new_link_token() -> tuple[str, str]:
    """Token de enlace de un solo destinatario: (valor para la URL, hash a guardar)."""
    token = secrets.token_urlsafe(32)
    return token, hash_token(token)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
