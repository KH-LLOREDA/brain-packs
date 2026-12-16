from __future__ import annotations

import sys
import time
from dataclasses import dataclass
from pathlib import Path

import jwt
import pytest

RUNTIME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RUNTIME))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pki  # noqa: E402

SECRET = "test-secret-docsign"


@dataclass
class TestPKI:
    root: pki.Identity
    ca: pki.Identity
    tsa_root: pki.Identity
    tsa: pki.Identity
    ana: pki.Identity  # DNIe: cualificado en dispositivo seguro
    bob: pki.Identity  # FNMT software: cualificado
    eve: pki.Identity  # misma CA, otro NIF
    plain: pki.Identity  # sin QCStatements
    stranger: pki.Identity  # CA no confiada
    stranger_ca: pki.Identity


ANA_NIF = "12345678Z"
BOB_NIF = "X1234567L"
EVE_NIF = "87654321X"


@pytest.fixture(scope="session")
def test_pki() -> TestPKI:
    root = pki.root()
    ca = pki.intermediate(root)
    tsa_root = pki.root("TSA RAIZ PRUEBAS")
    other_root = pki.root("OTRA RAIZ")
    other_ca = pki.intermediate(other_root, "OTRA CA")
    return TestPKI(
        root=root,
        ca=ca,
        tsa_root=tsa_root,
        tsa=pki.tsa(tsa_root),
        ana=pki.signer(ca, ANA_NIF, "ANA GARCIA LOPEZ"),
        bob=pki.signer(ca, BOB_NIF, "BOB SMITH", sscd=False),
        eve=pki.signer(ca, EVE_NIF, "EVA MARTIN"),
        plain=pki.signer(ca, "11111111H", "SIN QC", qualified=False),
        stranger=pki.signer(other_ca, ANA_NIF, "ANA FALSA"),
        stranger_ca=other_ca,
    )


@pytest.fixture
def env(tmp_path, monkeypatch, test_pki):
    from docsign_service import settings

    monkeypatch.setenv("DOCSIGN_API_SECRET", SECRET)
    monkeypatch.setenv("DOCSIGN_NIF_PEPPER", "pepper-de-pruebas")
    monkeypatch.setenv("DOCSIGN_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("DOCSIGN_TRUST_DIR", str(pki.write_trust_dir(tmp_path / "trust", test_pki.root)))
    monkeypatch.setenv(
        "DOCSIGN_INTERMEDIATES_DIR", str(pki.write_trust_dir(tmp_path / "inter", test_pki.ca))
    )
    monkeypatch.setenv(
        "DOCSIGN_TSA_TRUST_DIR", str(pki.write_trust_dir(tmp_path / "tsa", test_pki.tsa_root))
    )
    monkeypatch.setenv("DOCSIGN_ALLOW_FETCHING", "false")
    monkeypatch.setenv("DOCSIGN_REVOCATION_MODE", "soft-fail")
    monkeypatch.setenv("DOCSIGN_TSA_URL", "")
    monkeypatch.setenv("DOCSIGN_PUBLIC_URL", "https://firma.example.test")
    settings.get_settings.cache_clear()
    yield settings.get_settings()
    settings.get_settings.cache_clear()


def token(email: str, surface: str = "api", **extra) -> str:
    now = int(time.time())
    claims = {"iss": "brain", "aud": "brain.embed", "sub": email, "surface": surface, "iat": now, "exp": now + 600}
    claims.update(extra)
    return jwt.encode(claims, SECRET, algorithm="HS256")


def auth(email: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token(email)}"}
