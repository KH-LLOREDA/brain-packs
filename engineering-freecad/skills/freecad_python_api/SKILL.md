---
name: freecad_python_api
description: >-
  Patrones prácticos de la API Python de FreeCAD para PartDesign, Sketcher,
  cambios paramétricos y validación. Cargar al programar freecad_execute_python.
metadata:
  category: engineering
  agent: freecad_cad_engineer
  display-name: "FreeCAD: patrones de la API Python"
---

# FreeCAD: patrones de la API Python

## Caja paramétrica de PartDesign

Adecuada para comprobar el runtime o crear un bloque simple editable:

```python
body = doc.addObject("PartDesign::Body", "Body")
box = doc.addObject("PartDesign::AdditiveBox", "Box")
body.addObject(box)
box.Length = 80.0
box.Width = 40.0
box.Height = 10.0
doc.recompute()
result = {
    "body": body.Name,
    "feature": box.Name,
    "valid": box.Shape.isValid(),
    "volume_mm3": box.Shape.Volume,
}
```

Después se puede cambiar `box.Length = 100.0` sobre el mismo documento y
recomputar. No crees otro `Box` si la intención es cambiar una cota.

## Croquis rectangular con restricciones

Los índices de geometría y restricciones dependen del orden de creación. Crea el
croquis completo en un bloque y devuelve los índices relevantes en `result`.

```python
body = doc.getObject("Body") or doc.addObject("PartDesign::Body", "Body")
sketch = doc.getObject("Sketch_Base")
if sketch is None:
    sketch = body.newObject("Sketcher::SketchObject", "Sketch_Base")
    sketch.Support = (doc.getObject("XY_Plane"), [""])
    sketch.MapMode = "FlatFace"

    points = [(-40, -20), (40, -20), (40, 20), (-40, 20)]
    for i in range(4):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % 4]
        sketch.addGeometry(Part.LineSegment(App.Vector(x1, y1, 0), App.Vector(x2, y2, 0)), False)
    for i in range(4):
        sketch.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % 4, 1))
    sketch.addConstraint(Sketcher.Constraint("Horizontal", 0))
    sketch.addConstraint(Sketcher.Constraint("Horizontal", 2))
    sketch.addConstraint(Sketcher.Constraint("Vertical", 1))
    sketch.addConstraint(Sketcher.Constraint("Vertical", 3))

pad = doc.getObject("Pad_Base")
if pad is None:
    pad = body.newObject("PartDesign::Pad", "Pad_Base")
    pad.Profile = sketch
pad.Length = 10.0
doc.recompute()
result = {"sketch": sketch.Name, "pad": pad.Name, "state": pad.State}
```

El rectángulo anterior aún necesita restricciones dimensionales/de posición para
quedar totalmente restringido. No declares «fully constrained» sin comprobar
`FullyConstrained` en versiones que lo expongan o el grado de libertad del
croquis. Para producción, añade restricciones `DistanceX`/`DistanceY` con nombre
y cambia esas restricciones mediante `setDatum` o sus índices guardados.

## Operaciones Part B-rep

```python
caja = doc.getObject("Caja")
if caja is None:
    caja = doc.addObject("Part::Box", "Caja")
caja.Length = 60
caja.Width = 30
caja.Height = 12

taladro = doc.getObject("Taladro")
if taladro is None:
    taladro = doc.addObject("Part::Cylinder", "Taladro")
    taladro.Radius = 5
    taladro.Height = 12
    taladro.Placement.Base = App.Vector(30, 15, 0)

corte = doc.getObject("Pieza")
if corte is None:
    corte = doc.addObject("Part::Cut", "Pieza")
corte.Base = caja
corte.Tool = taladro
doc.recompute()
result = {"valid": corte.Shape.isValid(), "volume_mm3": corte.Shape.Volume}
```

## Reglas de robustez

- Usa `doc.getObject` y creación condicional para que reintentar un bloque no
  duplique objetos.
- No uses índices de lista de `doc.Objects` como identidad persistente.
- Las unidades de longitud habituales son mm; asigna números o cantidades
  compatibles, no cadenas ambiguas.
- `Shape.isValid()` no sustituye las comprobaciones de diseño: revisa también
  `isNull()`, `Solids`, `Volume` y `BoundBox`.
- Las propiedades y tipos pueden variar entre versiones de FreeCAD. Consulta
  `freecad_get_status` y, ante duda, inspecciona `obj.PropertiesList` y
  `obj.TypeId` en un bloque pequeño.
- Evita referencias a caras/edges por índice cuando una referencia por croquis o
  datum sea suficiente: los cambios paramétricos pueden renumerar la topología.
