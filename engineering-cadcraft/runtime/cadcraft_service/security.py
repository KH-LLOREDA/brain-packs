from __future__ import annotations

from typing import Any

import email_validator
import jwt
from email_validator import EmailNotValidError, validate_email
from fastapi import HTTPException, status

from .settings import get_settings

ISSUER = "brain"
AUDIENCE = "brain.embed"
ALGORITHM = "HS256"

email_validator.SPECIAL_USE_DOMAIN_NAMES = [
    domain for domain in email_validator.SPECIAL_USE_DOMAIN_NAMES if domain != "local"
]


def verify_token(token: str) -> dict[str, Any]:
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token Bearer obligatorio"
        )
    try:
        return jwt.decode(
            token,
            get_settings().api_secret,
            algorithms=[ALGORITHM],
            audience=AUDIENCE,
            issuer=ISSUER,
            options={"require": ["exp", "iss", "aud", "sub", "surface"]},
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=401, detail="Token inválido o caducado"
        ) from exc


def require_surface(claims: dict[str, Any], *surfaces: str) -> None:
    if claims.get("surface") not in surfaces:
        raise HTTPException(
            status_code=403, detail="Token no válido para esta superficie"
        )


def user_email(claims: dict[str, Any]) -> str:
    subject = str(claims.get("sub") or "").strip()
    try:
        parsed = validate_email(
            subject,
            check_deliverability=False,
            globally_deliverable=False,
        )
    except EmailNotValidError as exc:
        raise HTTPException(
            status_code=401, detail="sub debe ser el email del usuario"
        ) from exc
    return parsed.normalized.lower()
