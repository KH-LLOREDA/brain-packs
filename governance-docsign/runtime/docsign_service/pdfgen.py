"""PDF de texto mínimo (Helvetica, WinAnsi): documento de vinculación y hoja de firmas."""

from __future__ import annotations

import textwrap

A4 = (0, 0, 595, 842)
SHEET_COLUMNS, SHEET_ROWS = 2, 6
SHEET_SLOTS = SHEET_COLUMNS * SHEET_ROWS
_BOX_W, _BOX_H, _GAP, _PITCH, _LEFT, _TOP = 230, 80, 23, 110, 56, 728


def _escape(line: str) -> bytes:
    raw = line.encode("cp1252", errors="replace")
    return raw.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")


def signature_sheet(title: str, labels: list[str]) -> tuple[bytes, list[tuple[int, int, int, int]]]:
    """Contenido de una hoja A4 de firmas (fuentes ``/F1`` y ``/F2``) y la caja de cada recuadro.

    Admite hasta ``SHEET_SLOTS`` etiquetas; cada caja queda dentro de su marco dibujado.
    """
    ops = [
        b"BT /F2 16 Tf 56 780 Td (Hoja de firmas) Tj ET",
        b"BT /F1 10 Tf 56 760 Td (" + _escape(textwrap.shorten(title, 95, placeholder="...")) + b") Tj ET",
    ]
    boxes = []
    for index, label in enumerate(labels[:SHEET_SLOTS]):
        row, column = divmod(index, SHEET_COLUMNS)
        x = _LEFT + column * (_BOX_W + _GAP)
        top = _TOP - row * _PITCH
        bottom = top - 18 - _BOX_H
        ops.append(
            b"BT /F1 9 Tf %d %d Td (" % (x, top - 10) + _escape(textwrap.shorten(label, 48, placeholder="...")) + b") Tj ET"
        )
        ops.append(b"q 0.6 G 0.5 w %d %d %d %d re S Q" % (x, bottom, _BOX_W, _BOX_H))
        boxes.append((x + 3, bottom + 3, x + _BOX_W - 3, bottom + _BOX_H - 3))
    return b"\n".join(ops), boxes


def text_pdf(title: str, paragraphs: list[str]) -> bytes:
    """PDF 1.7 de una página A4 con un título y párrafos ajustados a 90 columnas."""
    ops = [b"BT /F2 16 Tf 56 780 Td (" + _escape(title) + b") Tj ET"]
    y = 744
    for paragraph in paragraphs:
        for line in textwrap.wrap(paragraph, 90) or [""]:
            ops.append(b"BT /F1 10 Tf 56 %d Td (" % y + _escape(line) + b") Tj ET")
            y -= 14
        y -= 8
    stream = b"\n".join(ops)
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
    ]
    out = bytearray(b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    for offset in offsets:
        out += b"%010d 00000 n \n" % offset
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    return bytes(out)
