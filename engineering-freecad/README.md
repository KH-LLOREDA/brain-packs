# Engineering: FreeCAD

Pack de Brain para CAD paramétrico con la **API Python oficial de FreeCAD**. No
depende de un MCP comunitario, de coordenadas de ratón ni de una sesión gráfica.

## Qué instala

- Servicio OpenAPI `freecad`, con FreeCAD headless y almacenamiento persistente.
- Capability `freecad_engineering` y agente `freecad_cad_engineer`.
- Skills de modelado incremental, PartDesign/Sketcher y validación geométrica.
- Handler `freecad` para abrir y descargar FCStd/STEP/STL/3MF/OBJ como artefactos.

## Arquitectura

```text
Brain Engine → OpenAPI + JWT de usuario → FastAPI → FreeCADCmd (1 proceso/operación)
                                                 ├─ document.FCStd
                                                 └─ exports + visor de descarga
```

El instalador genera `FREECAD_API_SECRET`. Brain firma cada tool call con el
email del usuario (`auth_type: embed_user`); el servicio verifica issuer,
audience, caducidad y subject. Los documentos se guardan bajo un hash del
subject, por lo que otro usuario recibe 404 aunque conozca su identificador.

Cada operación abre el FCStd en un `FreeCADCmd` nuevo. Un bloqueo, `os._exit` o
crash no deja un thread de CAD colgado dentro de FastAPI. Hay un lock por
usuario/documento para evitar dos escrituras concurrentes, y el volumen
`pack-freecad-data` conserva documentos y exports entre actualizaciones.

### Aislamiento del código del usuario

`freecad_execute_python` ejecuta Python arbitrario contra la API real de
FreeCAD. Para que ese código no salte entre usuarios:

- La API corre como root y nunca ejecuta código del usuario. Cada operación
  corre con uno de los usuarios del sistema de `FREECAD_WORKER_USERS`
  (`cad1,cad2` por defecto; la imagen trae `cad1`…`cad4`), uno por operación
  simultánea, así que dos operaciones en paralelo tampoco se ven entre sí.
- El worker trabaja sobre una copia del FCStd en una carpeta temporal propia.
  `/data` es `0700` de root y `/app` no es escribible: no puede leer documentos
  de otros usuarios ni modificar el runtime.
- El worker solo hereda `PATH`, `LANG` y `LC_ALL`. `FREECAD_API_SECRET` no le
  llega, ni por entorno ni por `/proc`.
- Si la operación termina bien, la API copia el documento o el export a `/data`
  sin seguir enlaces simbólicos. Un fallo o timeout no toca el último guardado.
- Al terminar cada operación se matan todos los procesos de ese usuario, también
  los que hayan salido del grupo de procesos; `tini` recoge los huérfanos.
- Las rutas `/v1/*` solo aceptan el token de las tools (`surface: api`). El del
  visor (`surface: preview`), que viaja en URLs, solo abre el visor y la
  descarga de su artefacto.

Límite conocido: el worker conserva acceso de red. Asigna la capability solo a
roles autorizados y no publiques el puerto a Internet.

## Tools

| Tool | Función |
|---|---|
| `freecad_get_status` | Versión real y formatos soportados |
| `freecad_list_documents` | Documentos del usuario actual |
| `freecad_create_document` | Nuevo FCStd y su artefacto maestro |
| `freecad_inspect_document` | Objetos, estados, sólidos, volumen y bounding box |
| `freecad_execute_python` | Script con `doc`, `App`, `Part`, `Sketcher` y `result` |
| `freecad_recompute_document` | Recomputa, guarda y devuelve incidencias |
| `freecad_export_document` | STEP/STL/3MF/OBJ y artefacto descargable |

El FCStd es el modelo maestro. STEP conserva el sólido para interoperabilidad
CAD; STL/3MF/OBJ son mallas. Para render y animación se exporta a Blender sin
convertirlo en la fuente dimensional.

## Construir y publicar la imagen

Desde este directorio:

```bash
docker buildx build --platform linux/amd64 --provenance=false \
  -t registry.khlloreda.es/brain-freecad:0.1.1 --push runtime
```

`services/freecad.yaml` fija el tag `0.1.1`. Al actualizar código hay que subir
la versión de la imagen y del pack; no se usa `latest`.

## Probar localmente

```bash
docker run --rm -d --name brain-freecad-test \
  -p 3002:3002 \
  -e FREECAD_API_SECRET=local-test-secret \
  -v brain-freecad-test-data:/data \
  registry.khlloreda.es/brain-freecad:0.1.1

FREECAD_API_SECRET=local-test-secret \
FREECAD_BASE_URL=http://127.0.0.1:3002 \
python3 runtime/tests/smoke.py

docker rm -f brain-freecad-test
docker volume rm brain-freecad-test-data
```

La prueba de humo usa FreeCAD real y comprueba:

1. Creación de un sólido PartDesign de 80 × 40 × 10 mm.
2. Cambio paramétrico a 100 mm y volumen resultante de 40 000 mm³.
3. Inspección de validez, sólido y bounding box.
4. Exportación y descarga de STEP, STL, 3MF y OBJ, incluida la selección
   automática del cuerpo sin duplicar features ni ejes de origen.
5. Aislamiento entre usuarios, error estructurado y recuperación tras timeout.

Tests unitarios de la API y del runner (sin FreeCAD; Python ≥ 3.10):

```bash
python3 -m venv /tmp/freecad-pack-venv
/tmp/freecad-pack-venv/bin/pip install -r runtime/requirements-dev.txt
cd runtime
/tmp/freecad-pack-venv/bin/pytest -q tests
```

## Instalar en Brain

Desde el catálogo de packs (subdir `engineering-freecad`). Para iterar en local,
copia la carpeta a `packs-dev/` de un Brain con `PACKS_ALLOW_LOCAL_DIR=true` e
instálala con Configuración › Packs › Instalar carpeta
(`/packs-dev/engineering-freecad`). El instalador despliega la imagen, espera
`/health`, crea la conexión OpenAPI y registra tools, capability, skills, agente
y handler.

## Límites de la versión 0.1.1

- Runtime headless: no hay viewport, VNC ni planos TechDraw/PDF.
- No hay importación de FCStd desde un upload ni borrado desde tools.
- Los ensamblajes complejos deben exportar `object_names` explícitos; la
  selección automática prioriza cuerpos PartDesign visibles y formas sueltas.
- Un sólido válido no equivale a un diseño fabricable: tolerancias, espesores,
  interferencias y proceso de fabricación siguen requiriendo criterio CAD.
