"""
Sketion Export Intelligence Package (v11.0 GA)
Exportadores multiformato de alta fidelidad:
- SVG: Gráficos vectoriales web limpios con tipografía Inter y polilíneas Manhattan.
- Excalidraw: Archivo JSON colaborativo nativo.
- Miro: Estructura nativa Miro Board JSON v2 para tableros infinitos y widgets colaborativos.
- PNG / PDF: Exportación a través de renderizadores vectoriales estándar.
"""

from typing import Dict, Any, Union
import json
import os

from .svg_exporter import SVGExporter
from .miro_exporter import MiroExporter
from .pptx_exporter import PPTXExporter
from .multichannel_exporters import (
    MermaidExporter,
    PNGExporter,
    VectorPDFExporter,
    export_dual_theme,
)


def export_scene(scene_input: Union[Dict[str, Any], Any],
                 output_path: str,
                 format: str = "svg") -> str:
    """Exporta cualquier escena de Sketion al formato indicado (svg, excalidraw, miro, png, pdf, pptx, mermaid)."""
    fmt = format.lower().strip()

    # Extraer diccionario de escena
    if hasattr(scene_input, "to_dict"):
        scene_dict = scene_input.to_dict()
    elif isinstance(scene_input, dict):
        scene_dict = scene_input
    else:
        raise ValueError("scene_input debe ser una instancia de ExcalidrawScene o un dict.")

    os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)

    if fmt in ["svg", ".svg"]:
        return SVGExporter.export(scene_dict, output_path)
    elif fmt in ["miro", ".miro", "miro.json", ".miro.json"]:
        return MiroExporter.export(scene_dict, output_path)
    elif fmt in ["png", ".png"]:
        return PNGExporter.export(scene_dict, output_path)
    elif fmt in ["pdf", ".pdf"]:
        return VectorPDFExporter.export(scene_dict, output_path)
    elif fmt in ["pptx", ".pptx"]:
        return PPTXExporter.export(scene_dict, output_path)
    elif fmt in ["mermaid", ".mermaid", "mmd", ".mmd"]:
        return MermaidExporter.export(scene_dict, output_path)
    elif fmt in ["excalidraw", ".excalidraw", "json", ".json"]:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(scene_dict, f, indent=2, ensure_ascii=False)
        return output_path
    else:
        # Fallback a SVG por defecto
        return SVGExporter.export(scene_dict, output_path)


__all__ = [
    "export_scene",
    "SVGExporter",
    "MiroExporter",
    "PPTXExporter",
    "MermaidExporter",
    "VectorPDFExporter",
    "PNGExporter",
    "export_dual_theme",
]
