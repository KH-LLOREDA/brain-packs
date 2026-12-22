from __future__ import annotations

BRIDGE_HTML = r"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CADCraft 2D</title>
  <style>
    html, body { width: 100%; height: 100%; margin: 0; background: #17191d; color: #eee;
      font-family: system-ui, sans-serif; overflow: hidden; }
    iframe { display: block; width: 100%; height: 100%; border: 0; }
    #status { position: fixed; left: 1rem; bottom: 1rem; max-width: 40rem; padding: .65rem .9rem;
      background: #292d35; border-radius: .35rem; z-index: 2; }
    #status:empty { display: none; }
  </style>
</head>
<body>
  <div id="status" role="status">Iniciando CADCraft…</div>
  <iframe id="cadcraft" src="/app/?host=parent" title="Editor CADCraft 2D"
    allow="fullscreen; clipboard-read; clipboard-write" allowfullscreen
    sandbox="allow-scripts allow-same-origin allow-downloads allow-popups"></iframe>
  <script>
  (() => {
    "use strict";
    const CHANNEL = "brain.cadcraft";
    const MAX_BYTES = 25 * 1024 * 1024;
    const frame = document.getElementById("cadcraft");
    const status = document.getElementById("status");
    let pendingOpen = null;
    let innerReady = false;
    const startupTimer = window.setTimeout(() => {
      fail("CADCraft no pudo iniciarse. Este editor necesita un navegador con WebGPU o WebGL2 y aceleración gráfica habilitada.");
    }, 30000);

    function referrerOrigin() {
      if (!document.referrer) return null;
      try {
        const referrer = new URL(document.referrer);
        if (referrer.protocol !== "https:" && referrer.protocol !== "http:") return null;
        return referrer.origin;
      } catch (_) {
        return null;
      }
    }

    const brainOrigin = referrerOrigin();
    if (!brainOrigin || window.parent === window) {
      status.textContent = "Este editor debe abrirse desde Brain con un origen HTTP(S) explícito.";
      return;
    }

    function fail(error) {
      window.clearTimeout(startupTimer);
      status.textContent = error;
      postToBrain({ type: "failed", error });
    }

    function postToBrain(message) {
      window.parent.postMessage({ channel: CHANNEL, ...message }, brainOrigin);
    }

    function isDxf(name) {
      return typeof name === "string" && name.length <= 255 && name.toLowerCase().endsWith(".dxf");
    }

    function validBytes(bytes) {
      return (bytes instanceof ArrayBuffer || ArrayBuffer.isView(bytes)) && bytes.byteLength <= MAX_BYTES;
    }

    function sendOpen(message) {
      if (!isDxf(message.name) || !validBytes(message.bytes)) {
        postToBrain({ type: "failed", error: "Solo se puede abrir un DXF de hasta 25 MB." });
        return;
      }
      if (!innerReady) {
        pendingOpen = { name: message.name, bytes: message.bytes };
        return;
      }
      frame.contentWindow.postMessage(
        { type: "cadcraft:open", name: message.name, bytes: message.bytes },
        window.location.origin
      );
    }

    window.addEventListener("message", (event) => {
      const data = event.data;
      if (!data || typeof data !== "object") return;

      if (event.source === frame.contentWindow) {
        if (event.origin !== window.location.origin) return;
        if (data.type === "cadcraft:ready") {
          window.clearTimeout(startupTimer);
          innerReady = true;
          status.textContent = "";
          postToBrain({ type: "ready", version: data.version, appVersion: data.appVersion });
          if (pendingOpen) {
            const opening = pendingOpen;
            pendingOpen = null;
            sendOpen(opening);
          }
        } else if (data.type === "cadcraft:save") {
          if (!isDxf(data.name) || !validBytes(data.bytes)) {
            postToBrain({ type: "failed", error: "CADCraft intentó guardar un formato distinto de DXF." });
            return;
          }
          postToBrain({ type: "save", name: data.name, saveAs: Boolean(data.saveAs), bytes: data.bytes });
        } else if (data.type === "cadcraft:dirty") {
          postToBrain({ type: "dirty", dirty: Boolean(data.dirty) });
        } else if (data.type === "cadcraft:failed") {
          const error = typeof data.error === "string" ? data.error.slice(0, 2000) : "CADCraft no pudo abrir el DXF.";
          postToBrain({ type: "failed", error });
        }
        return;
      }

      if (event.source === window.parent && event.origin === brainOrigin &&
          data.channel === CHANNEL && data.type === "open") {
        sendOpen(data);
      }
    });

    frame.addEventListener("error", () => {
      fail("No se pudo cargar CADCraft Web.");
    });
  })();
  </script>
</body>
</html>
"""
