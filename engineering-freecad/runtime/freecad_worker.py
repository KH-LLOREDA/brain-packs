"""Worker ejecutado por FreeCADCmd, una vez por operación.

Recibe las rutas de request/response en variables de entorno para que FreeCAD no
intente importar los JSON como documentos. La respuesta siempre se escribe en
JSON; la API mata el proceso completo si supera el timeout.
"""

from __future__ import annotations

import hashlib
import json
import os
import traceback
from pathlib import Path
from typing import Any

import FreeCAD as App
import Import
import Mesh
import Part
import Sketcher  # noqa: F401 — disponible para los scripts del usuario


def json_value(value: Any, depth: int = 0) -> Any:
    if depth > 5:
        return str(value)
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, dict):
        return {str(key): json_value(item, depth + 1) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [json_value(item, depth + 1) for item in value]
    if hasattr(value, "x") and hasattr(value, "y") and hasattr(value, "z"):
        return {"x": float(value.x), "y": float(value.y), "z": float(value.z)}
    return str(value)


def shape_summary(shape: Any) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "is_null": bool(shape.isNull()),
        "is_valid": bool(shape.isValid()),
        "shape_type": str(shape.ShapeType),
        "solid_count": len(shape.Solids),
        "volume_mm3": float(shape.Volume),
        "area_mm2": float(shape.Area),
    }
    if not shape.isNull():
        box = shape.BoundBox
        summary["bounding_box_mm"] = {
            "x_length": float(box.XLength),
            "y_length": float(box.YLength),
            "z_length": float(box.ZLength),
            "x_min": float(box.XMin),
            "y_min": float(box.YMin),
            "z_min": float(box.ZMin),
            "x_max": float(box.XMax),
            "y_max": float(box.YMax),
            "z_max": float(box.ZMax),
        }
    return summary


def object_summary(obj: Any) -> dict[str, Any]:
    item: dict[str, Any] = {
        "name": obj.Name,
        "label": obj.Label,
        "type_id": obj.TypeId,
        "state": list(obj.State),
        "visibility": bool(getattr(obj, "Visibility", False)),
    }
    if hasattr(obj, "Shape") and not obj.TypeId.startswith("App::"):
        try:
            item["shape"] = shape_summary(obj.Shape)
        except Exception as exc:  # una forma rota debe quedar visible, no abortar la inspección
            item["shape_error"] = str(exc)
    return item


def document_summary(doc: Any) -> dict[str, Any]:
    objects = [object_summary(obj) for obj in doc.Objects]
    issues = []
    for obj in objects:
        state = {str(value).lower() for value in obj["state"]}
        if state.intersection({"invalid", "error", "touched"}):
            issues.append({"name": obj["name"], "state": obj["state"]})
        shape = obj.get("shape") or {}
        if shape and not shape.get("is_null") and not shape.get("is_valid"):
            issues.append({"name": obj["name"], "shape_error": "Shape no válida"})
    return {
        "name": doc.Name,
        "label": doc.Label,
        "file_name": doc.FileName,
        "object_count": len(objects),
        "objects": objects,
        "issues": issues,
    }


def open_document(request: dict[str, Any]) -> Any:
    source = Path(request["document_path"])
    if not source.is_file():
        raise FileNotFoundError(f"No existe el documento: {source}")
    return App.openDocument(str(source))


def selected_objects(doc: Any, names: list[str]) -> list[Any]:
    if names:
        selected = []
        for name in names:
            obj = doc.getObject(name)
            if obj is None:
                raise ValueError(f"El objeto '{name}' no existe")
            if not hasattr(obj, "Shape") or obj.Shape.isNull():
                raise ValueError(f"El objeto '{name}' no tiene una Shape exportable")
            selected.append(obj)
        return selected

    bodies = [
        obj
        for obj in doc.Objects
        if obj.TypeId == "PartDesign::Body"
        and getattr(obj, "Visibility", False)
        and hasattr(obj, "Shape")
        and not obj.Shape.isNull()
    ]
    body_members = {member.Name for body in bodies for member in getattr(body, "Group", [])}
    selected = list(bodies)
    for obj in doc.Objects:
        if obj.Name in body_members or obj in selected:
            continue
        if obj.TypeId.startswith("PartDesign::") or obj.TypeId.startswith("Sketcher::"):
            continue
        if obj.TypeId.startswith("App::"):
            continue
        if not getattr(obj, "Visibility", False):
            continue
        if hasattr(obj, "Shape") and not obj.Shape.isNull():
            selected.append(obj)
    if not selected:
        raise ValueError("No hay objetos visibles con Shape; indica object_names explícitamente")
    return selected


def export_document(doc: Any, request: dict[str, Any]) -> dict[str, Any]:
    doc.recompute()
    output = Path(request["output_path"])
    output.parent.mkdir(parents=True, exist_ok=True)
    export_format = request["format"]
    objects = selected_objects(doc, list(request.get("object_names") or []))

    if export_format == "step":
        Import.export(objects, str(output))
    elif export_format in {"stl", "3mf", "obj"}:
        Mesh.export(objects, str(output))
    else:
        raise ValueError(f"Formato no soportado: {export_format}")
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("FreeCAD no generó un archivo de exportación válido")

    return {
        "objects": [obj.Name for obj in objects],
        "file_size_bytes": output.stat().st_size,
        "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
    }


def execute(request: dict[str, Any]) -> dict[str, Any]:
    command = request["command"]
    if command == "status":
        return {
            "freecad_version": list(App.Version()),
            "headless": True,
            "supported_exports": ["fcstd", "step", "stl", "3mf", "obj"],
        }

    if command == "create":
        doc = App.newDocument(f"Doc_{request['document_id']}")
        source = Path(request["document_path"])
        source.parent.mkdir(parents=True, exist_ok=True)
        doc.saveAs(str(source))
        # saveAs adopta el basename como Label; restauramos el nombre funcional.
        doc.Label = request["label"]
        doc.save()
        summary = document_summary(doc)
        App.closeDocument(doc.Name)
        return {"document": summary, "saved": True}

    doc = open_document(request)
    try:
        extra: dict[str, Any] = {}
        if command == "execute":
            namespace: dict[str, Any] = {
                "App": App,
                "FreeCAD": App,
                "Part": Part,
                "Sketcher": Sketcher,
                "doc": doc,
                "result": {},
            }
            exec(request["code"], namespace, namespace)
            extra["result"] = json_value(namespace.get("result") or {})
            if request.get("recompute", True):
                doc.recompute()
            if request.get("save", True):
                doc.save()
            extra["saved"] = bool(request.get("save", True))
        elif command == "inspect":
            pass
        elif command == "recompute":
            doc.recompute()
            doc.save()
            extra["saved"] = True
        elif command == "export":
            extra["export"] = export_document(doc, request)
        else:
            raise ValueError(f"Comando desconocido: {command}")
        extra["document"] = document_summary(doc)
        return extra
    finally:
        App.closeDocument(doc.Name)


def main() -> None:
    request_value = os.environ.get("BRAIN_FREECAD_REQUEST")
    response_value = os.environ.get("BRAIN_FREECAD_RESPONSE")
    if not request_value or not response_value:
        raise SystemExit("Faltan BRAIN_FREECAD_REQUEST y BRAIN_FREECAD_RESPONSE")
    request_path = Path(request_value)
    response_path = Path(response_value)
    request = json.loads(request_path.read_text(encoding="utf-8"))
    try:
        result = execute(request)
        result["success"] = True
    except Exception as exc:
        result = {
            "success": False,
            "error": str(exc),
            "error_type": type(exc).__name__,
            "traceback": traceback.format_exc(),
        }
    response_path.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")


main()
