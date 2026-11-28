"""
Genera las 3 librerías oficiales `.excalidrawlib` v2 de Sketion en `assets/libraries/`:
  - sketion_cloud_ai.excalidrawlib
  - sketion_fintech_latam.excalidrawlib
  - sketion_product_ops.excalidrawlib
"""

import os
import sys

workspace_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if workspace_dir not in sys.path:
    sys.path.insert(0, workspace_dir)

from render.excalidraw_library import ExcalidrawLibraryManager


def main() -> None:
    out_dir = os.path.join(workspace_dir, "assets", "libraries")
    generated = ExcalidrawLibraryManager.build_domain_libraries(out_dir)
    for key, path in generated.items():
        print(f"[OK] {key} -> {path}")


if __name__ == "__main__":
    main()
