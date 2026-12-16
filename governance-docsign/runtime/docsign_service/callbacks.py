"""Aviso a quien creó una solicitud cuando termina.

Si la solicitud tiene ``callback_url``, tras cada firma y al pasar a
``completed``, ``rejected`` o ``cancelled`` el servicio hace ``POST`` a esa URL
con ``{"token": <JWT>}``,
firmado con ``DOCSIGN_API_SECRET`` (HS256, ``aud=brain.callback``) y con
``handler``, ``external_id`` y ``status``. El aviso no lleva el resultado: el
receptor lo lee por la API. Se reintenta con espera creciente en un hilo aparte;
si se agotan los intentos, el receptor debe consultar la API por su cuenta.
"""

from __future__ import annotations

import json
import logging
import threading
import time
import urllib.request
from collections.abc import Callable
from typing import Any

import jwt

from .security import ALGORITHM
from .settings import get_settings

logger = logging.getLogger(__name__)

AUDIENCE = "brain.callback"
HANDLER = "docsign"
RETRY_DELAYS = (0, 5, 30, 120, 600)
TIMEOUT_S = 10
# Los tests lo sustituyen para entregar en el mismo hilo.
SPAWN: Callable[[Callable[[], None]], None] = lambda fn: threading.Thread(target=fn, daemon=True).start()


def notify(request: dict[str, Any]) -> None:
    url = request.get("callback_url")
    if not url:
        return
    now = int(time.time())
    token = jwt.encode(
        {
            "iss": HANDLER,
            "aud": AUDIENCE,
            "iat": now,
            "exp": now + sum(RETRY_DELAYS) + 3600,
            "handler": HANDLER,
            "surface": "callback",
            "external_id": request["id"],
            "status": request["status"],
        },
        get_settings().api_secret,
        algorithm=ALGORITHM,
    )
    SPAWN(lambda: _deliver(url, json.dumps({"token": token}).encode(), request["id"]))


def _deliver(url: str, body: bytes, request_id: str) -> None:
    for attempt, delay in enumerate(RETRY_DELAYS, start=1):
        time.sleep(delay)
        try:
            _post(url, body)
            return
        except Exception as exc:  # noqa: BLE001 - cualquier fallo de red o HTTP se reintenta
            logger.warning("aviso de %s fallido (intento %s): %s", request_id, attempt, exc)
    logger.error("aviso de %s abandonado tras %s intentos", request_id, len(RETRY_DELAYS))


def _post(url: str, body: bytes) -> None:
    req = urllib.request.Request(url, data=body, method="POST", headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT_S) as response:  # noqa: S310 - URL validada al crear
        response.read()
