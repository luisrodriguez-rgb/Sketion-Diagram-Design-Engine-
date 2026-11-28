"""
Test Suite: Sketion 11.0 GA — Advanced Improvements Verification
Valida:
1. Topological Sort automático con Cycle Breaking en LayoutSolver.
2. Auditoría matemática de Contraste WCAG 2.1 y Luminancia Relativa en VisualConsistencyEngine.
3. Ruteo Manhattan Diagonal 8-direccional optimizado en ManhattanRouter.
4. Exportador nativo a Miro Board JSON v2.0 en MiroExporter.
"""

import os
import sys
import json
import unittest

workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if workspace_dir not in sys.path:
    sys.path.insert(0, workspace_dir)

import sketion
from layout.layout_solver import LayoutSolver, LayoutAlgorithm
from layout.manhattan_router import ManhattanRouter, NodeBoundary, PortPosition
from design.consistency import calculate_relative_luminance, calculate_contrast_ratio, VisualConsistencyEngine
from export.miro_exporter import MiroExporter
from render.excalidraw_builder import ExcalidrawScene


class TestAdvancedImprovements(unittest.TestCase):

    def test_1_topological_layering_with_cycle_breaking(self):
        """Verifica que LayoutSolver ordene las capas topológicamente y rompa ciclos sin lanzar excepciones."""
        solver = LayoutSolver(algorithm=LayoutAlgorithm.HIERARCHICAL, direction="LR")

        # Declarar nodos con layer_index=0 por defecto
        solver.add_node("svc_a", "API Gateway")
        solver.add_node("svc_b", "Auth Service")
        solver.add_node("svc_c", "Core Ledger")
        solver.add_node("svc_d", "Analytics Worker")

        # Añadir conexiones con un ciclo (A -> B -> C -> A) y una rama lineal (C -> D)
        solver.connect("svc_a", "svc_b")
        solver.connect("svc_b", "svc_c")
        solver.connect("svc_c", "svc_a")  # Ciclo / Back-edge
        solver.connect("svc_c", "svc_d")

        # Resolver layout
        solver.solve()

        # Las capas deben haber sido asignadas automáticamente
        self.assertGreaterEqual(solver.nodes["svc_b"].layer_index, solver.nodes["svc_a"].layer_index)
        self.assertGreaterEqual(solver.nodes["svc_c"].layer_index, solver.nodes["svc_b"].layer_index)
        self.assertGreaterEqual(solver.nodes["svc_d"].layer_index, solver.nodes["svc_c"].layer_index)

        # Las posiciones en X deben ser estrictamente crecientes para LR
        self.assertLess(solver.nodes["svc_a"].x, solver.nodes["svc_b"].x)
        self.assertLess(solver.nodes["svc_b"].x, solver.nodes["svc_c"].x)
        self.assertLess(solver.nodes["svc_c"].x, solver.nodes["svc_d"].x)

    def test_2_wcag_contrast_math(self):
        """Verifica el cálculo matemático de luminancia relativa y ratio de contraste WCAG 2.1."""
        # 1. Blanco sobre Negro -> Ratio ~21:1
        ratio_max = calculate_contrast_ratio("#FFFFFF", "#000000")
        self.assertAlmostEqual(ratio_max, 21.0, delta=0.5)

        # 2. Texto oscuro #0F172A sobre fondo #FFFFFF -> Ratio > 15:1 (Cumple WCAG AAA)
        ratio_dark_on_white = calculate_contrast_ratio("#0F172A", "#FFFFFF")
        self.assertGreater(ratio_dark_on_white, 15.0)

        # 3. Blanco sobre Azul Blueprint #0B2545 -> Ratio > 10:1 (Cumple WCAG AAA)
        ratio_blueprint = calculate_contrast_ratio("#FFFFFF", "#0B2545")
        self.assertGreater(ratio_blueprint, 10.0)

        # 4. Auditoría en escena completa
        scene = ExcalidrawScene()
        scene.add_quad_card(100, 100, 240, 110, "PostgreSQL Primary", sublabel="ACID Cluster", badge="STORAGE")
        rep = VisualConsistencyEngine.evaluate_scene(scene.to_dict())
        self.assertGreaterEqual(rep.contrast_consistency, 95.0)
        self.assertTrue(rep.passed)

    def test_3_manhattan_diagonal_routing(self):
        """Verifica que ManhattanRouter evalúe puertos diagonales y conecte con costo óptimo."""
        router = ManhattanRouter()
        
        # Dos nodos en diagonal marcada (dx = 300, dy = 200)
        src = NodeBoundary(x=100, y=100, w=200, h=100, node_id="src")
        tgt = NodeBoundary(x=400, y=300, w=200, h=100, node_id="tgt")

        path = router.route(src, tgt)

        # Debe generar una ruta ortogonal válida de 2 o 3 segmentos sin errores
        self.assertGreaterEqual(len(path.points), 2)
        self.assertIn(path.start_port, [PortPosition.EAST, PortPosition.SOUTH])
        self.assertIn(path.end_port, [PortPosition.WEST, PortPosition.NORTH])
        self.assertFalse(path.has_conflict)

    def test_4_miro_board_export(self):
        """Verifica la exportación nativa a Miro Board JSON v2.0."""
        scene = ExcalidrawScene()
        fid = scene.add_frame("Core Architecture Frame", 50, 50, 800, 500)
        scene.add_quad_card(100, 150, 220, 100, "API Gateway", sublabel="FastAPI Ingress", frame_id=fid)
        scene.add_quad_card(450, 150, 220, 100, "Ledger Engine", sublabel="Rust Core", frame_id=fid)
        scene.add_arrow(320, 200, 450, 200, stroke="#2563EB", frame_id=fid)

        output_miro = os.path.join(workspace_dir, "tests", "fixtures", "test_board.miro.json")
        os.makedirs(os.path.dirname(output_miro), exist_ok=True)

        res_path = MiroExporter.export(scene.to_dict(), output_miro)
        self.assertTrue(os.path.exists(res_path))

        with open(res_path, "r", encoding="utf-8") as f:
            board_data = json.load(f)

        self.assertEqual(board_data.get("version"), "v2.0")
        self.assertEqual(board_data.get("generator"), "Sketion 11.0 GA (Miro Intelligence Exporter)")
        items = board_data.get("data", {}).get("items", [])
        self.assertGreaterEqual(len(items), 3)

        # Verificar presencia de widgets Miro
        types = [item["type"] for item in items]
        self.assertIn("frame", types)
        self.assertIn("shape", types)
        self.assertIn("connector", types)


if __name__ == "__main__":
    unittest.main()
