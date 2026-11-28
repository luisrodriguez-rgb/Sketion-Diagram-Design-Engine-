"""
Ejemplo 1: Carga, Inspección y Extracción de Librerías Excalidraw (.excalidrawlib)
Muestra cómo Sketion lee librerías nativas y extrae sus componentes con metadatos.
"""

import os
import sys

workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, workspace_dir)

from sketion import ExcalidrawLibraryManager

def main():
    lib_path = os.path.join(workspace_dir, "docs", "sketion_canonical_components.excalidrawlib")
    print(f"📖 Cargando librería oficial desde: {lib_path}\n")

    # 1. Cargar la librería
    items = ExcalidrawLibraryManager.load_library(lib_path)

    print(f"✅ Se cargaron {len(items)} componentes semánticos de la librería:\n")
    print(f"{'ID':<28} | {'NOMBRE DEL COMPONENTE':<35} | {'FORMA SEMÁNTICA':<20} | {'ELEMENTOS'}")
    print("-" * 105)

    for item in items:
        shape = item.metadata.get("shape", "CUSTOM")
        domain = ", ".join(item.metadata.get("domain", []))
        print(f"{item.id:<28} | {item.name:<35} | {shape:<20} | {len(item.elements)} vector(es)")

    print("\n💡 Estos componentes están listos para ser consumidos por el Composition Engine de Sketion.")

if __name__ == "__main__":
    main()
