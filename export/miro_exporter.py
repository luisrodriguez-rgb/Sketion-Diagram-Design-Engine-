"""
Sketion Export Intelligence — Miro Board Exporter (v11.0 GA)
Convierte una escena de Sketion / Excalidraw en un archivo Miro Board JSON estándar y estructurado
compatible con la API REST de Miro v2 y herramientas de importación masiva de tableros.
Soporta:
- Miro Frames (contenedores de diagramas y sub-escenarios)
- Miro Shapes & Cards (tarjetas de microservicios con códigos cromáticos oficiales)
- Miro Sticky Notes (etiquetas y notas adhesivas)
- Miro Text (títulos de sección y badges)
- Miro Connectors (flechas y rutas ortogonales con anclajes)
"""

from typing import Dict, Any, List, Optional
import json
import os
import math


class MiroExporter:
    """Exportador nativo de escenas Sketion a formato Miro Board JSON estructurado."""

    @classmethod
    def export(cls, scene_dict: Dict[str, Any], output_path: str) -> str:
        elements = scene_dict.get("elements", [])
        app_state = scene_dict.get("appState", {})
        files = scene_dict.get("files", {}) or {}

        miro_items: List[Dict[str, Any]] = []

        # 1. Mapeo de IDs locales a items Miro
        id_to_miro_id: Dict[str, str] = {}

        # 2. Procesar primero los Frames y contenedores de alcance
        for idx, el in enumerate(elements):
            el_type = el.get("type")
            el_id = el.get("id", f"item_{idx}")
            x = float(el.get("x", 0.0))
            y = float(el.get("y", 0.0))
            w = float(el.get("width", 0.0))
            h = float(el.get("height", 0.0))

            if el_type == "frame":
                miro_id = f"miro_frame_{el_id}"
                id_to_miro_id[el_id] = miro_id
                miro_items.append({
                    "id": miro_id,
                    "type": "frame",
                    "data": {
                        "title": el.get("name", "Sketion Frame"),
                        "format": "custom",
                        "type": "freeform"
                    },
                    "position": {
                        "x": x + (w * 0.5),
                        "y": y + (h * 0.5),
                        "origin": "center"
                    },
                    "geometry": {
                        "width": w,
                        "height": h
                    },
                    "style": {
                        "fillColor": "#ffffff"
                    }
                })

        # 3. Procesar Tarjetas, Formas y Textos
        for idx, el in enumerate(elements):
            el_type = el.get("type")
            el_id = el.get("id", f"item_{idx}")
            x = float(el.get("x", 0.0))
            y = float(el.get("y", 0.0))
            w = float(el.get("width", 0.0))
            h = float(el.get("height", 0.0))
            stroke = el.get("strokeColor", "#0F172A")
            bg = el.get("backgroundColor", "#ffffff")
            parent_frame = el.get("frameId")

            if el_type == "rectangle":
                custom_data = el.get("customData") or {}
                if "is_sticky" in custom_data:
                    is_sticky = bool(custom_data.get("is_sticky"))
                else:
                    # Sticky nativo amarillo de post-it cuando no es tarjeta editorial/marca con stroke custom
                    is_sticky = (
                        bg.upper() in ["#FFE95C", "#FEF08A", "#FEF9C3"]
                        and h > 40.0
                        and float(el.get("strokeWidth", 1.0)) <= 1.2
                    )
                miro_id = f"miro_shape_{el_id}"
                id_to_miro_id[el_id] = miro_id

                if is_sticky:
                    item_def = {
                        "id": miro_id,
                        "type": "sticky_note",
                        "data": {"shape": "square", "content": ""},
                        "position": {"x": x + (w * 0.5), "y": y + (h * 0.5), "origin": "center"},
                        "geometry": {"width": w},
                        "style": {"fillColor": "light_yellow"},
                    }
                else:
                    item_def = {
                        "id": miro_id,
                        "type": "shape",
                        "data": {
                            "shape": "round_rectangle" if el.get("roundness") else "rectangle",
                            "content": ""
                        },
                        "position": {
                            "x": x + (w * 0.5),
                            "y": y + (h * 0.5),
                            "origin": "center"
                        },
                        "geometry": {
                            "width": w,
                            "height": h
                        },
                        "style": {
                            "fillColor": bg if bg != "transparent" else "#ffffff",
                            "borderColor": stroke,
                            "borderWidth": float(el.get("strokeWidth", 1.0)),
                            "borderStyle": "dashed" if el.get("strokeStyle") == "dashed" else "solid"
                        }
                    }
                if parent_frame and parent_frame in id_to_miro_id:
                    item_def["parent"] = {"id": id_to_miro_id[parent_frame]}

                miro_items.append(item_def)

            elif el_type == "ellipse":
                miro_id = f"miro_shape_{el_id}"
                id_to_miro_id[el_id] = miro_id
                item_def = {
                    "id": miro_id,
                    "type": "shape",
                    "data": {
                        "shape": "circle",
                        "content": ""
                    },
                    "position": {
                        "x": x + (w * 0.5),
                        "y": y + (h * 0.5),
                        "origin": "center"
                    },
                    "geometry": {
                        "width": w,
                        "height": h
                    },
                    "style": {
                        "fillColor": bg if bg != "transparent" else "#ffffff",
                        "borderColor": stroke,
                        "borderWidth": float(el.get("strokeWidth", 1.0))
                    }
                }
                if parent_frame and parent_frame in id_to_miro_id:
                    item_def["parent"] = {"id": id_to_miro_id[parent_frame]}
                miro_items.append(item_def)

            elif el_type == "diamond":
                miro_id = f"miro_shape_{el_id}"
                id_to_miro_id[el_id] = miro_id
                item_def = {
                    "id": miro_id,
                    "type": "shape",
                    "data": {
                        "shape": "rhombus",
                        "content": ""
                    },
                    "position": {
                        "x": x + (w * 0.5),
                        "y": y + (h * 0.5),
                        "origin": "center"
                    },
                    "geometry": {
                        "width": w,
                        "height": h
                    },
                    "style": {
                        "fillColor": bg if bg != "transparent" else "#ffffff",
                        "borderColor": stroke,
                        "borderWidth": float(el.get("strokeWidth", 1.0))
                    }
                }
                if parent_frame and parent_frame in id_to_miro_id:
                    item_def["parent"] = {"id": id_to_miro_id[parent_frame]}
                miro_items.append(item_def)

            elif el_type == "image":
                file_id = el.get("fileId", "")
                file_entry = files.get(file_id) if isinstance(files, dict) else None
                miro_id = f"miro_image_{el_id}"
                id_to_miro_id[el_id] = miro_id
                item_def = {
                    "id": miro_id,
                    "type": "image",
                    "data": {
                        "fileId": file_id,
                        "mimeType": file_entry.get("mimeType", "image/svg+xml") if isinstance(file_entry, dict) else "image/svg+xml",
                        "url": file_entry.get("dataURL", "") if isinstance(file_entry, dict) else ""
                    },
                    "position": {
                        "x": x + (w * 0.5),
                        "y": y + (h * 0.5),
                        "origin": "center"
                    },
                    "geometry": {
                        "width": w,
                        "height": h
                    }
                }
                if parent_frame and parent_frame in id_to_miro_id:
                    item_def["parent"] = {"id": id_to_miro_id[parent_frame]}
                miro_items.append(item_def)

            elif el_type == "text":
                txt = el.get("text", "")
                cid = el.get("containerId")

                # Si está dentro de un contenedor, asociar contenido de texto al shape
                if cid and cid in id_to_miro_id:
                    for item in miro_items:
                        if item["id"] == id_to_miro_id[cid]:
                            curr_content = item["data"].get("content", "")
                            item["data"]["content"] = f"{curr_content}\n{txt}".strip() if curr_content else txt
                            break
                else:
                    miro_id = f"miro_text_{el_id}"
                    id_to_miro_id[el_id] = miro_id
                    item_def = {
                        "id": miro_id,
                        "type": "text",
                        "data": {
                            "content": f"<p>{txt}</p>"
                        },
                        "position": {
                            "x": x + (w * 0.5),
                            "y": y + (h * 0.5),
                            "origin": "center"
                        },
                        "geometry": {
                            "width": max(w, 80.0)
                        },
                        "style": {
                            "color": stroke,
                            "fontSize": str(int(el.get("fontSize", 14))),
                            "textAlign": el.get("textAlign", "left")
                        }
                    }
                    if parent_frame and parent_frame in id_to_miro_id:
                        item_def["parent"] = {"id": id_to_miro_id[parent_frame]}
                    miro_items.append(item_def)

        # 4. Procesar Conectores y Flechas
        for idx, el in enumerate(elements):
            if el.get("type") == "arrow":
                el_id = el.get("id", f"arrow_{idx}")
                miro_id = f"miro_connector_{el_id}"
                stroke = el.get("strokeColor", "#64748B")
                points = el.get("points", [[0, 0], [100, 0]])
                start_x = float(el.get("x", 0.0)) + points[0][0]
                start_y = float(el.get("y", 0.0)) + points[0][1]
                end_x = float(el.get("x", 0.0)) + points[-1][0]
                end_y = float(el.get("y", 0.0)) + points[-1][1]

                sb = el.get("startBinding")
                eb = el.get("endBinding")

                start_item = {"id": id_to_miro_id[sb["elementId"]]} if (isinstance(sb, dict) and sb.get("elementId") in id_to_miro_id) else None
                end_item = {"id": id_to_miro_id[eb["elementId"]]} if (isinstance(eb, dict) and eb.get("elementId") in id_to_miro_id) else None

                conn = {
                    "id": miro_id,
                    "type": "connector",
                    "startItem": start_item,
                    "endItem": end_item,
                    "shape": "elbowed" if len(points) > 2 else "straight",
                    "style": {
                        "strokeColor": stroke,
                        "strokeWidth": float(el.get("strokeWidth", 1.5)),
                        "strokeStyle": "dashed" if el.get("strokeStyle") == "dashed" else "normal",
                        "endStrokeCap": "stealth"
                    }
                }
                if not start_item:
                    conn["startPosition"] = {"x": start_x, "y": start_y}
                if not end_item:
                    conn["endPosition"] = {"x": end_x, "y": end_y}

                miro_items.append(conn)

        # 5. Estructurar documento completo Miro Board JSON
        miro_board = {
            "version": "v2.0",
            "generator": "Sketion 11.0 GA (Miro Intelligence Exporter)",
            "board": {
                "name": scene_dict.get("title", "Sketion Architecture Diagram"),
                "description": "Exported natively from Sketion Diagram Design Engine",
                "viewMode": "infinite_canvas",
                "backgroundColor": app_state.get("viewBackgroundColor", "#F8FAFC")
            },
            "total_widgets_count": len(miro_items),
            "data": {
                "items": miro_items
            }
        }

        os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(miro_board, f, indent=2, ensure_ascii=False)

        return output_path
