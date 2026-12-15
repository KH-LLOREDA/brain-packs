---
name: docsign_workflow
description: >-
  Cómo llevar un circuito de firma electrónica con DNIe/FNMT y AutoFirma con
  las tools docsign_*: vinculación del certificado, solicitudes, enlaces de
  firma, seguimiento, verificación y qué validez legal tiene cada firma.
metadata:
  category: governance
  display-name: "Firma electrónica: circuito DNIe/FNMT"
---

# Firma electrónica con DNIe / FNMT

## Cómo funciona

1. Brain fija la versión exacta del documento (PDF; los Word/Excel/PowerPoint se convierten a PDF).
2. Cada firmante abre su enlace en el navegador y pulsa **Firmar con AutoFirma**. AutoFirma firma en su equipo con el DNIe o el certificado FNMT; el PIN nunca sale de su equipo.
3. Brain valida cada firma antes de aceptarla: firma PAdES íntegra, certificado del DNIe o de la FNMT no revocado, NIF del certificado igual al vinculado al firmante, y que la revisión firmada no cambia el contenido.
4. Con la última firma, Brain añade información de validación y sello de tiempo (PAdES-LTA) y el artefacto muestra el PDF firmado y el informe.

## Tools

- `docsign_get_my_signature_profile`: si el usuario actual tiene el certificado vinculado (muestra solo las 4 últimas posiciones del NIF).
- `docsign_start_enrollment`: enlace para vincular el certificado. Necesario una vez por usuario de Brain antes de firmar.
- `docsign_create_signature_request(title, document, signers, ordered, message, placement)`:
  - `document`: ruta del workspace (`docs/PSI.docx`) o id de artefacto (`artifact:<id>`); Brain envía el fichero.
  - `signers`: lista ordenada de `{email, role}`; `role` es `sign` (firma) o `approve` (aprobación, también con certificado).
  - Para un firmante sin usuario en Brain (externo), añade `nif`; para usuarios de Brain, no lo pidas: se usa su vinculación.
  - Cada firma deja un sello visible (nombre, fecha y hora, emisor). `placement` decide dónde:
    - `signer` (por defecto): cada firmante marca la zona en la vista previa de AutoFirma al firmar.
    - `signature_page`: Brain añade al final una **hoja de firmas** con un recuadro por firmante. Úsalo si el usuario quiere un resultado uniforme o no quiere que los firmantes elijan.
    - Posición exacta para un firmante: `box: {page, x, y, width, height}` en puntos PDF desde la esquina inferior izquierda (A4 = 595 × 842; `page` vacío = última). Úsalo solo si el usuario indica dónde (p. ej. «abajo a la derecha de la última página» → `{x: 360, y: 60}`).
  - Devuelve `signing_links` (un `sign_url` por firmante) y crea el artefacto de seguimiento.
- `docsign_get_my_pending_signatures`: lo que el usuario puede firmar ahora, con enlace nuevo.
- `docsign_create_signing_links(request_id, position?)`: enlaces nuevos para reenviar (solo quien inició).
- `docsign_list_signature_requests(status?)` y `docsign_get_signature_request(request_id)`: seguimiento.
- `docsign_cancel_signature_request(request_id)`: cancela (solo quien inició).
- `docsign_verify_pdf_signatures(document)`: informe de las firmas y sellos de cualquier PDF.

## Reglas

- Si el documento está en la Biblioteca de Brain (o debe quedar allí firmado), usa `library_request_signature(document_id, signers)` en vez de `docsign_create_signature_request`: el PDF firmado vuelve solo a la Biblioteca como versión vigente y los firmantes lo ven en Actividad.
- Da los enlaces como enlaces markdown clicables y di que se abren en una pestaña nueva del navegador con AutoFirma instalado. El visor del artefacto no puede abrir AutoFirma.
- Cada `sign_url` es personal: entrégalo solo a su firmante (por ejemplo, con las tools de correo si el usuario lo pide). Caduca en 7 días; si caduca, genera otro.
- Si `warnings` dice que un firmante aún no ha vinculado su certificado, avísale de que debe pedir a Brain «vincula mi DNIe» antes de firmar, o recrea la solicitud con su `nif` si es externo.
- Con `ordered=true` solo firma quien tiene el turno; los demás verán «aún no es tu turno».
- Si una firma se rechaza, explica el motivo devuelto (NIF que no corresponde, certificado no DNIe/FNMT, revocado, documento modificado) sin pedir datos sensibles. Nunca pidas el PIN ni el certificado.
- No muestres NIF completos: las tools solo devuelven las últimas posiciones.

## Validez

- DNIe (chip): firma **cualificada** (nivel `qscd`), equivalente a la manuscrita según eIDAS.
- Certificado FNMT de persona física en software: firma **avanzada con certificado cualificado** (nivel `qc`), con plena validez probatoria en España.
- El sello de tiempo de DigiCert fija la fecha; si la TSA falla, el circuito termina igual y el aviso queda en `warnings`.
- Las firmas son verificables en VALIDE (valide.redsara.es), Adobe Reader o AutoFirma.

## Requisitos del firmante

- AutoFirma instalado (firmaelectronica.gob.es), versión 1.8 o superior. Con `placement=signer`, AutoFirma muestra la vista previa para marcar la zona; la firma visible es obligatoria.
- DNIe en un lector, o certificado FNMT instalado en el sistema o el navegador.
- Navegador de escritorio. En móvil no está soportado.
