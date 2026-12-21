# Runtime CADCraft 2D para Brain

FastAPI expone cuatro tools OpenAPI y un bridge para CADCraft Web. Cada llamada
crea un `TemporaryDirectory`, arranca `cadcraft-cli mcp --headless` con sus roots
de lectura/escritura confinados a ese directorio y cierra el proceso al terminar.
El servicio no guarda documentos: Brain conserva los DXF y PNG devueltos en
`artifact.content_base64`.

## Versión fijada

- CADCraft **0.22.1**.
- Commit `9cbdae5bf011f1a44c1e1008073a60cda0fd1880`.
- Licencia upstream MIT OR Apache-2.0.
- El Dockerfile compila `cadcraft-cli` en release y `apps/cadcraft-web` con Trunk
  (`wasm32-unknown-unknown`). La imagen final ejecuta como UID 10031.

## Build y ejecución

```bash
cd engineering-cadcraft/runtime
docker build -t registry.khlloreda.es/cadcraft:0.1.0 .
docker run --rm -p 8080:8080 \
  -e CADCRAFT_API_SECRET='solo-desarrollo-local' \
  registry.khlloreda.es/cadcraft:0.1.0
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:8080/openapi.json
```

No declares un volumen: el runtime es deliberadamente stateless. Los assets WASM
se sirven públicamente bajo `/app/` porque no contienen documentos; `/bridge` y
`/v1/drawings*` exigen JWT HS256 (`iss=brain`, `aud=brain.embed`). El token de
tools usa `surface=api` y `sub=email`; el bridge solo acepta `preview`/`editor`.

Variables opcionales:

| Variable | Defecto | Uso |
|---|---:|---|
| `CADCRAFT_CLI` | `/usr/local/bin/cadcraft-cli` | Binario MCP |
| `CADCRAFT_STATIC_DIR` | `/app/static` | Build CADCraft Web |
| `CADCRAFT_MCP_TIMEOUT_SECONDS` | `120` | Timeout por request MCP (1–600) |
| `CADCRAFT_MAX_MB` | `25` | Límite de documento/PNG; no puede superar 25 |
| `CADCRAFT_MAX_COMMANDS` | `100` | Límite por llamada; no puede superar 100 |
| `CADCRAFT_DEBUG` | `false` | Diagnóstico de proceso en logs, nunca necesario para tools |

## Contrato de mensajes del editor

`/bridge?token=…` embebe `/app/?host=parent` en el mismo origen. Deriva el origen
de Brain de `document.referrer` y lo usa en todos los `postMessage` hacia el GUI;
nunca utiliza el comodín de origen. Los bytes viajan como `ArrayBuffer` o
`Uint8Array` mediante structured clone, sin conversión a texto.

- Inner CADCraft: `cadcraft:ready`, `cadcraft:open`, `cadcraft:save`,
  `cadcraft:dirty`, `cadcraft:failed`.
- Outer Brain: canal `brain.cadcraft`, tipos `ready`, `open`, `save`, `dirty`,
  `failed`.

Solo se aceptan aperturas y guardados con nombre `.dxf` y hasta 25 MB.

## Tests sin Rust

```bash
cd engineering-cadcraft/runtime
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

Los tests sustituyen la fábrica MCP por un backend fake y cubren creación,
edición sobre el mismo `external_id`, copias, solo DXF, inspección, PNG,
autenticación/surfaces, OpenAPI, seguridad del bridge, límites, errores y cleanup.
No necesitan compilar ni ejecutar CADCraft.

## API resumida

- `POST /v1/drawings` → `create_drawing`.
- `POST /v1/drawings/edit` → `edit_drawing`.
- `POST /v1/drawings/inspect` → `inspect_drawing`.
- `POST /v1/drawings/render` → `render_drawing`.

Brain añade el prefijo de conexión y publica las tools como
`cadcraft_create_drawing`, `cadcraft_edit_drawing`,
`cadcraft_inspect_drawing` y `cadcraft_render_drawing`.
