---
name: freecad_cad_workflow
description: >-
  Flujo verificable para crear y modificar CAD paramétrico con las tools
  freecad_*: documentos, recomputación, validación de sólidos y exports.
metadata:
  category: engineering
  agent: freecad_cad_engineer
  display-name: "FreeCAD: flujo CAD verificable"
---

# FreeCAD: flujo CAD verificable

## Contrato de las tools

Todas las operaciones de documento usan el `document_id` devuelto por
`freecad_create_document` o `freecad_list_documents`. El servicio abre el FCStd
en cada operación y lo ejecuta en un proceso headless nuevo; no dependas de
variables Python conservadas entre llamadas.

`freecad_execute_python` recibe:

- `code`: código Python de FreeCAD.
- `recompute`: recomputa al terminar (por defecto, `true`).
- `save`: guarda el documento al terminar (por defecto, `true`).
- `timeout_seconds`: hasta el máximo configurado en el servicio.

El entorno del script incluye `doc`, `App`, `Part` y `Sketcher`. Puedes importar
otros módulos de FreeCAD. Usa `result = {...}` para devolver medidas u otros
datos JSON. La salida estándar y el traceback acompañan al resultado.

## Diseño incremental

1. Crea cuerpo, croquis y primera feature.
2. Recomputa e inspecciona.
3. Añade el siguiente grupo de operaciones.
4. Vuelve a validar antes de exportar.

No ejecutes un script enorme sin puntos de control. Al modificar una pieza,
localiza objetos por `Name` con `doc.getObject("Name")`, no solo por `Label`.

## Validación mínima

`freecad_inspect_document` devuelve por objeto el estado y, cuando existe, la
información de `Shape`: nulidad, validez, número de sólidos, volumen, área y
bounding box. Comprueba como mínimo:

- Ningún objeto relevante está en estado `Invalid`, `Error` o `Touched` tras
  recomputar.
- La forma final no es nula y `Shape.isValid()` es verdadero.
- Una pieza maciza tiene al menos un sólido y volumen positivo.
- Las dimensiones del bounding box coinciden con las cotas previstas.
- Exportas la feature final visible o los objetos explícitamente elegidos, no
  croquis ni features intermedias ocultas.

Una exportación satisfactoria no prueba por sí sola que la geometría sea válida.

## Formatos

- `fcstd`: documento maestro editable; ya se publica al crear/guardar.
- `step`: interoperabilidad CAD y sólidos B-rep.
- `stl`: impresión 3D como malla, sin parametría.
- `3mf`: fabricación aditiva como malla.
- `obj`: intercambio visual/mallas; adecuado como entrada auxiliar para Blender.

Para un cambio visual posterior en Blender conserva FreeCAD como fuente de
verdad dimensional. Si cambia una cota, modifica FCStd y repite el export.

## Errores y recuperación

- Un 401/403 indica identidad o token del runtime, no un problema del croquis.
- Un 404 suele indicar `document_id` inexistente o perteneciente a otro usuario.
- Un 422 con traceback es un error del script o de exportación: corrige la causa.
- Un timeout mata el proceso. El último guardado satisfactorio permanece;
  inspecciona antes de reintentar para no duplicar features.
- Un fallo de recomputación no se arregla exportando de todos modos.
