---
name: cadcraft_dxf_workflow
description: >-
  Flujo para crear y modificar dibujos DXF con CADCraft: comandos JSON,
  conservación del artefacto al editar, inspección geométrica y render PNG.
metadata:
  category: engineering
  display-name: "CADCraft 2D: flujo DXF editable"
---

# CADCraft 2D: DXF editable

## Alcance

- El documento de trabajo es siempre **DXF**. No prometas DWG, conversiones a
  otros formatos, AutoLISP, scripts de shell ni edición paramétrica 3D.
- `document` es una ruta del workspace o un `artifact_id`; Brain materializa el
  fichero. No pegues base64 en la conversación.
- CADA operación abre una sesión CADCraft MCP temporal y confinada. No existe
  una sesión de comandos persistente entre llamadas.

## Flujo obligatorio

1. **Crear o editar**
   - Nuevo: `cadcraft_create_drawing(name, commands, metric=true)`.
   - Existente: `cadcraft_edit_drawing(document, commands, artifact_id?)`.
     Pasa `artifact_id` cuando edites un artefacto para actualizar el mismo;
     usa `save_as="nuevo_nombre.dxf"` solo cuando el usuario pida una copia.
   - Cada comando es `{command: "id", params: {...}}`. Usa comandos JSON de
     CADCraft (`line`, `circle`, `rectang`, `layer.new`, `move`, `properties.set`,
     etc.), no sintaxis LISP ni comandos de shell.
2. **Inspeccionar**. Revisa `inspection` en la respuesta. Si necesitas otra
   lectura, llama a `cadcraft_inspect_drawing(document, entities=false,
   limit=100)`. Comprueba `entityCount`, `counts`, capas y extents antes de
   afirmar que el dibujo es correcto.
3. **Renderizar cuando aporte verificación visual**.
   `cadcraft_render_drawing(document, width=1600, background="white")` genera
   un PNG separado (`handler=image`). El PNG es una vista, no sustituye al DXF.
4. Entrega el `artifact` DXF para que el usuario lo abra en CADCraft. El editor
   permite continuar manualmente y guardar bytes DXF en Brain.

## Ejemplos de comandos

```json
[
  {"command": "layer.new", "params": {"name": "Ejes", "color": "red", "current": true}},
  {"command": "line", "params": {"points": [[0, 0], [100, 0]]}},
  {"command": "circle", "params": {"center": [50, 30], "radius": 5}},
  {"command": "move", "params": {"handles": ["2F"], "delta": [5, 0]}}
]
```

Los handles proceden de una inspección real del dibujo; no los inventes. Para
modificar propiedades, inspecciona primero las entidades y, cuando sea
necesario, usa `properties.describe` antes de `properties.set`.

## Reglas y errores

- Nombres con extensión `.dxf` (si creas y omites la extensión, el runtime la
  añade). Un `.dwg` se rechaza deliberadamente.
- Máximo 25 MB por documento y 100 comandos por llamada. Divide trabajos
  grandes en pasos que puedan inspeccionarse.
- Las operaciones de fichero ya las gestiona el API. No uses comandos `open`,
  `new`, `save`, `saveas`, `export`, `render`, `script` ni `appload` dentro de
  `commands`.
- Si CADCraft rechaza parámetros, corrige el comando usando el error devuelto;
  no reintentos idénticos. Después vuelve a inspeccionar.
- No expongas rutas temporales del runtime ni secretos en la respuesta.
