"""PKI de prueba que imita la del DNIe: raíz, CA intermedia y certificado de firma.

El certificado de firma lleva el NIF en ``serialNumber`` (``IDCES-…``) y, si se
pide, las QCStatements de certificado cualificado en dispositivo seguro (QcSSCD),
como el chip del DNIe. Solo para tests.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
from dataclasses import dataclass
from pathlib import Path

from asn1crypto import x509 as asn1_x509
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
from pyhanko.keys import load_private_key_from_pemder_data
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.sign import fields, signers, timestamps
from pyhanko_certvalidator.registry import SimpleCertificateStore

QC_STATEMENTS_OID = x509.ObjectIdentifier("1.3.6.1.5.5.7.1.3")
# SEQUENCE { SEQUENCE { QcCompliance } [, SEQUENCE { QcSSCD }] } en DER.
_QC_COMPLIANCE = bytes.fromhex("3008060604008e460101")
_QC_SSCD = bytes.fromhex("3008060604008e460104")


def _qc_statements(sscd: bool) -> bytes:
    body = _QC_COMPLIANCE + (_QC_SSCD if sscd else b"")
    return bytes([0x30, len(body)]) + body


def _key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def _name(cn: str, **extra: str) -> x509.Name:
    attrs = [x509.NameAttribute(NameOID.COUNTRY_NAME, "ES"), x509.NameAttribute(NameOID.COMMON_NAME, cn)]
    if "serial" in extra:
        attrs.append(x509.NameAttribute(NameOID.SERIAL_NUMBER, extra["serial"]))
    return x509.Name(attrs)


@dataclass
class Identity:
    key: rsa.RSAPrivateKey
    cert: x509.Certificate

    def key_pem(self) -> bytes:
        return self.key.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
        )

    def cert_pem(self) -> bytes:
        return self.cert.public_bytes(serialization.Encoding.PEM)


def _issue(subject: x509.Name, key, issuer: Identity | None, *, ca: bool, extensions=()) -> Identity:
    now = dt.datetime.now(dt.timezone.utc)
    builder = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer.cert.subject if issuer else subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - dt.timedelta(days=1))
        .not_valid_after(now + dt.timedelta(days=365))
        .add_extension(x509.BasicConstraints(ca=ca, path_length=None), critical=True)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
    )
    if issuer:
        builder = builder.add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer.key.public_key()), critical=False
        )
    if ca:
        builder = builder.add_extension(
            x509.KeyUsage(False, False, False, False, False, True, True, False, False), critical=True
        )
    for ext, critical in extensions:
        builder = builder.add_extension(ext, critical=critical)
    cert = builder.sign((issuer.key if issuer else key), hashes.SHA256())
    return Identity(key, cert)


def root(cn: str = "AC RAIZ PRUEBAS") -> Identity:
    return _issue(_name(cn), _key(), None, ca=True)


def intermediate(parent: Identity, cn: str = "AC PRUEBAS 001") -> Identity:
    return _issue(_name(cn), _key(), parent, ca=True)


def signer(parent: Identity, nif: str | None, name: str, *, qualified: bool = True, sscd: bool = True,
           non_repudiation: bool = True) -> Identity:
    exts = [(x509.KeyUsage(True, non_repudiation, False, False, False, False, False, False, False), True)]
    if qualified:
        exts.append((x509.UnrecognizedExtension(QC_STATEMENTS_OID, _qc_statements(sscd)), False))
    subject = _name(f"{name} (FIRMA)", serial=f"IDCES-{nif}") if nif else _name(f"{name} (FIRMA)")
    return _issue(subject, _key(), parent, ca=False, extensions=exts)


def write_trust_dir(directory: Path, *identities: Identity) -> Path:
    """PEM + ``fingerprints.txt`` con el formato que exige el servicio."""
    directory.mkdir(parents=True, exist_ok=True)
    pins = []
    for index, identity in enumerate(identities):
        (directory / f"cert{index}.pem").write_bytes(identity.cert_pem())
        der = identity.cert.public_bytes(serialization.Encoding.DER)
        pins.append(f"{hashlib.sha256(der).hexdigest()}  cert{index}.pem")
    (directory / "fingerprints.txt").write_text("\n".join(pins) + "\n")
    return directory


def tsa(parent: Identity) -> Identity:
    return _issue(
        _name("TSA PRUEBAS"),
        _key(),
        parent,
        ca=False,
        extensions=[(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.TIME_STAMPING]), True)],
    )


def autofirma_sign(
    pdf: bytes, identity: Identity, chain: list[Identity], field: str, mutate=None, box=None
) -> bytes:
    """Firma PAdES incremental como haría AutoFirma; ``mutate`` altera el PDF en la
    misma revisión para simular un firmante malicioso. ``box`` crea un campo visible
    nuevo en la primera página, como cuando el firmante marca la zona en AutoFirma."""
    signer = signers.SimpleSigner(
        signing_cert=to_asn1(identity.cert),
        signing_key=load_private_key_from_pemder_data(identity.key_pem(), passphrase=None),
        cert_registry=SimpleCertificateStore.from_certs([to_asn1(c.cert) for c in chain]),
    )
    writer = IncrementalPdfFileWriter(io.BytesIO(pdf))
    if mutate:
        mutate(writer)
    meta = signers.PdfSignatureMetadata(field_name=field, subfilter=fields.SigSeedSubFilter.PADES)
    spec = fields.SigFieldSpec(sig_field_name=field, box=box) if box else None
    return signers.sign_pdf(writer, meta, signer=signer, new_field_spec=spec).getvalue()


def to_asn1(cert: x509.Certificate) -> asn1_x509.Certificate:
    return asn1_x509.Certificate.load(cert.public_bytes(serialization.Encoding.DER))


def dummy_timestamper(identity: Identity) -> timestamps.DummyTimeStamper:
    return timestamps.DummyTimeStamper(
        tsa_cert=to_asn1(identity.cert),
        tsa_key=load_private_key_from_pemder_data(identity.key_pem(), passphrase=None),
    )
