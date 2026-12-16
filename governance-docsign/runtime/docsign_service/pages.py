"""Páginas HTML: firma y vinculación con AutoFirma, y visor del artefacto."""

from __future__ import annotations

import html
import json
from typing import Any

STYLE = """
:root{color-scheme:light dark;--bg:#f5f7f9;--card:#fff;--ink:#17202a;--muted:#5d6b78;--line:#d9e0e6;
--accent:#1f6f54;--accent-ink:#fff;--bad:#a8322d;--ok:#1f6f54;--warn:#8a6100}
@media (prefers-color-scheme:dark){:root{--bg:#101418;--card:#182028;--ink:#e9eef2;--muted:#9fb0bd;
--line:#2a3640;--accent:#75d0a7;--accent-ink:#102018;--bad:#ff8a80;--ok:#75d0a7;--warn:#f2c46d}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
main{max-width:1100px;margin:0 auto;padding:24px}header h1{margin:0 0 4px;font-size:22px;overflow-wrap:anywhere}
.muted{color:var(--muted)}.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;margin:16px 0}
.grid{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:16px}@media (max-width:860px){.grid{grid-template-columns:1fr}}
iframe.doc{width:100%;height:78vh;border:1px solid var(--line);border-radius:10px;background:#fff}
img.page{display:block;width:100%;margin:0 0 16px;border:1px solid var(--line);border-radius:10px;background:#fff}
button,.btn{display:inline-block;border:0;border-radius:8px;padding:12px 18px;font:600 15px system-ui;cursor:pointer;
background:var(--accent);color:var(--accent-ink);text-decoration:none}button.secondary{background:transparent;color:var(--bad);
border:1px solid var(--line)}button:disabled{opacity:.55;cursor:wait}
table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top}
.badge{display:inline-block;border-radius:999px;padding:2px 10px;font-size:12px;font-weight:700;border:1px solid var(--line)}
.signed,.completed{color:var(--ok)}.rejected,.cancelled{color:var(--bad)}.pending{color:var(--warn)}
#status{min-height:24px;margin-top:12px}#status.error{color:var(--bad)}#status.ok{color:var(--ok)}
textarea{width:100%;min-height:70px;border:1px solid var(--line);border-radius:8px;background:transparent;color:var(--ink);padding:8px}
code{overflow-wrap:anywhere}ol{padding-left:20px}
"""

STATUS_LABEL = {
    "pending": "Pendiente",
    "signed": "Firmado",
    "rejected": "Rechazado",
    "completed": "Completada",
    "cancelled": "Cancelada",
}
LEVEL_LABEL = {
    "qscd": "Cualificada (dispositivo seguro, DNIe)",
    "qc": "Avanzada con certificado cualificado",
    "advanced": "Avanzada",
}

SIGN_SCRIPT = """
const CFG = JSON.parse(document.getElementById('cfg').textContent);
const statusEl = document.getElementById('status');
const signBtn = document.getElementById('sign');
let afirmaLoaded = false;
function show(text, kind) { statusEl.textContent = text; statusEl.className = kind || ''; }
function paint(signers) {
  for (const s of signers || []) {
    const cell = document.querySelector(`tr[data-position="${s.position}"] .state`);
    if (cell) { cell.textContent = s.label; cell.className = 'state ' + s.status; }
  }
}
function toBase64(buffer) {
  const bytes = new Uint8Array(buffer); let binary = '';
  for (let i = 0; i < bytes.length; i += 0x8000) binary += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return btoa(binary);
}
async function post(url, body) {
  const res = await fetch(url, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
  let data = {}; try { data = await res.json(); } catch (e) { data = {detail: res.statusText}; }
  if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail));
  return data;
}
async function startSign() {
  signBtn.disabled = true;
  show('Preparando el documento…');
  try {
    const res = await fetch(CFG.documentUrl, {cache: 'no-store'});
    if (!res.ok) throw new Error('No se pudo descargar el documento');
    const data = toBase64(await res.arrayBuffer());
    if (!afirmaLoaded) { AutoScript.cargarAppAfirma(); afirmaLoaded = true; }
    show(CFG.choosePlacement
      ? 'Abriendo AutoFirma. Marca en la vista previa dónde quieres tu firma; después elige tu certificado e introduce el PIN.'
      : 'Abriendo AutoFirma. Elige tu certificado e introduce el PIN si te lo pide.');
    AutoScript.sign(data, 'SHA256withRSA', 'PAdES', CFG.params, async (signedB64) => {
      show('Verificando la firma…');
      try {
        const result = await post(CFG.submitUrl, {signed_pdf_base64: signedB64});
        document.getElementById('actions').hidden = true;
        show(result.message, 'ok');
        paint(result.signers);
      } catch (e) { show('Firma rechazada: ' + e.message, 'error'); signBtn.disabled = false; }
    }, (type, message) => {
      show('AutoFirma no completó la firma: ' + (message || type), 'error');
      signBtn.disabled = false;
    });
  } catch (e) { show(e.message, 'error'); signBtn.disabled = false; }
}
signBtn.addEventListener('click', startSign);
const rejectBtn = document.getElementById('reject');
if (rejectBtn) rejectBtn.addEventListener('click', async () => {
  const reason = document.getElementById('reason').value.trim();
  if (!reason) { show('Indica el motivo del rechazo', 'error'); return; }
  rejectBtn.disabled = true;
  try { const r = await post(CFG.rejectUrl, {reason}); document.getElementById('actions').hidden = true; show(r.message, 'ok'); paint(r.signers); }
  catch (e) { show(e.message, 'error'); rejectBtn.disabled = false; }
});
"""


def signer_states(request: dict[str, Any]) -> list[dict[str, Any]]:
    """Estado de cada firmante para repintar la tabla de la página de firma sin recargarla."""
    return [
        {"position": s["position"], "status": s["status"], "label": STATUS_LABEL.get(s["status"], s["status"])}
        for s in request["signers"]
    ]


def _e(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _page(title: str, body: str, script: str = "", head: str = "") -> str:
    return (
        '<!doctype html><html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{_e(title)}</title><style>{STYLE}</style>{head}</head>"
        f"<body><main>{body}</main>{script}</body></html>"
    )


def _cfg(data: dict[str, Any]) -> str:
    raw = json.dumps(data).replace("</", "<\\/")
    return f'<script id="cfg" type="application/json">{raw}</script>'


def message(title: str, text: str) -> str:
    return _page(title, f'<div class="card"><h1>{_e(title)}</h1><p>{_e(text)}</p></div>')


def _signing_card(cfg: dict[str, Any], can_reject: bool, extra: str = "") -> str:
    reject = (
        '<details style="margin-top:14px"><summary>Rechazar</summary>'
        '<p class="muted">El rechazo detiene el circuito y se notifica a quien lo inició.</p>'
        '<textarea id="reason" maxlength="1000" placeholder="Motivo"></textarea>'
        '<p><button id="reject" class="secondary" type="button">Rechazar documento</button></p></details>'
        if can_reject
        else ""
    )
    return (
        f'<div class="card">{extra}<div id="actions">'
        '<button id="sign" type="button">Firmar con AutoFirma</button>'
        f"{reject}</div><div id=\"status\" role=\"status\"></div></div>"
        '<div class="card muted"><b>Requisitos</b><ol>'
        "<li>AutoFirma instalado (firmaelectronica.gob.es).</li>"
        "<li>DNIe en el lector o certificado FNMT instalado en el equipo.</li>"
        "<li>Abre esta página en tu navegador habitual, no dentro de otra aplicación.</li></ol>"
        "<p>La firma se hace en tu equipo; el PIN no sale de él. Brain solo recibe el PDF firmado"
        " y comprueba que el contenido es exactamente el que se te mostró.</p></div>"
        f"{_cfg(cfg)}"
    )


def sign_page(request: dict[str, Any], signer: dict[str, Any], cfg: dict[str, Any], notice: str = "") -> str:
    role = "Aprobación" if signer["role"] == "approve" else "Firma"
    rows = "".join(
        f"<tr data-position=\"{s['position']}\"><td>{s['position']}</td><td>{_e(s['email'])}</td>"
        f"<td class=\"state {s['status']}\">{STATUS_LABEL.get(s['status'], s['status'])}</td></tr>"
        for s in request["signers"]
    )
    msg = f'<p>{_e(request["message"])}</p>' if request.get("message") else ""
    extra = f'<p class="muted">{_e(notice)}</p>' if notice else ""
    body = (
        f'<header><h1>{_e(request["title"])}</h1><p class="muted">{role} solicitada por '
        f'{_e(request["owner"])} · {_e(request["filename"])}</p></header>'
        f'<div class="grid"><iframe class="doc" src="{_e(cfg["documentUrl"])}" title="Documento"></iframe>'
        f"<div>{_signing_card(cfg, True, msg + extra)}"
        f'<div class="card"><b>Firmantes</b><table>{rows}</table></div></div></div>'
    )
    return _page(request["title"], body, _scripts())


def enroll_page(email: str, cfg: dict[str, Any]) -> str:
    body = (
        f"<header><h1>Vincular tu certificado</h1><p class=\"muted\">{_e(email)}</p></header>"
        '<div class="grid"><iframe class="doc" src="' + _e(cfg["documentUrl"]) + '" title="Documento"></iframe>'
        "<div>"
        + _signing_card(
            cfg,
            False,
            "<p>Firma este documento con tu DNIe o certificado FNMT. Brain guardará solo una huella"
            " de tu NIF para comprobar en adelante que eres tú quien firma.</p>",
        )
        + "</div></div>"
    )
    return _page("Vincular certificado", body, _scripts())


def _scripts() -> str:
    return f'<script src="/static/autoscript.js"></script><script>{SIGN_SCRIPT}</script>'


def viewer_page(request: dict[str, Any], token: str, page_count: int) -> str:
    rid = request["id"]
    rows = []
    for s in request["signers"]:
        ev = s.get("evidence") or {}
        detail = ""
        if s["status"] == "signed":
            detail = (
                f"{_e(ev.get('name'))} · NIF {_e(ev.get('nif_hint'))}<br>"
                f"<span class=\"muted\">{_e(LEVEL_LABEL.get(ev.get('level'), ev.get('level')))} · "
                f"{_e(ev.get('issuer'))} · {_e(s.get('signed_at'))}</span>"
            )
        elif s["status"] == "rejected":
            detail = f"Motivo: {_e(s.get('reason'))}"
        role = "Aprueba" if s["role"] == "approve" else "Firma"
        rows.append(
            f"<tr><td>{s['position']}</td><td>{_e(s['email'])}<br><span class=\"muted\">{role}</span></td>"
            f"<td><span class=\"badge {s['status']}\">{STATUS_LABEL.get(s['status'], s['status'])}</span></td>"
            f"<td>{detail}</td></tr>"
        )
    q = f"token={_e(token)}"
    downloads = [f'<a class="btn" href="/requests/{rid}/download?version=current&{q}">PDF actual</a>']
    if request["status"] == "completed":
        downloads = [
            f'<a class="btn" href="/requests/{rid}/download?version=final&{q}">PDF firmado</a>',
            f'<a href="/requests/{rid}/report?{q}">Informe de validación</a>',
        ]
    warnings = "".join(f"<li>{_e(w)}</li>" for w in request.get("warnings") or [])
    warn_block = f'<div class="card"><b>Avisos</b><ul>{warnings}</ul></div>' if warnings else ""
    ask = (
        '<button type="button" class="secondary" style="color:inherit" onclick="parent.postMessage('
        "{channel:'brain.presenton',type:'ask',text:"
        + _e(json.dumps(f"Dame mi enlace de firma para la solicitud {rid}"))
        + '},\'*\')">Pedir mi enlace de firma a Brain</button>'
        if request["status"] == "pending"
        else ""
    )
    body = (
        f'<header><h1>{_e(request["title"])}</h1><p class="muted">{_e(request["filename"])} · '
        f'iniciada por {_e(request["owner"])} · <span class="badge {request["status"]}">'
        f'{STATUS_LABEL.get(request["status"], request["status"])}</span></p></header>'
        f'<div class="card"><table><tr><th>#</th><th>Firmante</th><th>Estado</th><th>Detalle</th></tr>'
        f'{"".join(rows)}</table></div>{warn_block}'
        f'<div class="card">{" ".join(downloads)} {ask}<p class="muted">Orden '
        f'{"secuencial" if request["ordered"] else "libre"} · revisión {request["revision"]} · '
        f"<code>{rid}</code></p></div>"
        + "".join(
            f'<img class="page" loading="lazy" src="/requests/{rid}/pages/{n}.png?{q}" '
            f'alt="Página {n} de {page_count}">'
            for n in range(1, page_count + 1)
        )
    )
    return _page(request["title"], body)
