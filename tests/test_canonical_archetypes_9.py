"""
Suite de Pruebas y Certificación de los 9 Arquetipos Canónicos de Sketion 11.0 GA:
1. MATRIZ (SWOT, Lean Canvas, RICE, Eisenhower)
2. BOARD (Kanban, Scrum, Pipeline de Ventas)
3. FLUJO (User Journey, SOP, Procesos paso a paso)
4. TIMELINE (Roadmaps, Cronogramas, Gantt)
5. RED (Arquitecturas Cloud, Microservicios, Sistemas RAG)
6. DASHBOARD (KPIs, Métricas Financieras, Operaciones)
7. CEREBRO (Mind Maps radiales, Mapas de Empatía)
8. ARBOL (Organigramas, Jerarquías descendentes)
9. STORYBOARD (Marcos de presentación tipo Slides)
"""

import os
import sys
import unittest
import shutil

workspace_dir = "/Users/leonfeliperodriguez/Desktop/Trabajos/Sketion SKILL"
sys.path.insert(0, workspace_dir)

import sketion
from sketion import SpatialArchetype, VisualMatrixEngine, ExcalidrawScene, LayoutSolver, LayoutAlgorithm

OUTPUT_DIR = os.path.join(workspace_dir, "PRUEBAS_9_ARCHETYPES")


class TestCanonicalArchetypes9(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if os.path.exists(OUTPUT_DIR):
            shutil.rmtree(OUTPUT_DIR)
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    def test_01_archetype_matriz_swot_and_canvas(self):
        """1. MATRIZ: Cuadrantes 2x2 (SWOT) y Lean Canvas."""
        # 1A. Matriz 2x2 SWOT
        res_swot = sketion.render(
            diagram_title="Matriz Estratégica SWOT / FODA Q1 2026",
            archetype="matriz",
            payload={
                "quadrants": [
                    {"title": "1. FORTALEZAS CORE", "badge": "FORTALEZAS", "items": ["Motor de Composición Autónomo", "Zero-Collision Manhattan Routing", "0 Emojis & Tipografía Inter"], "bg": "#F0FDF4", "stroke": "#16A34A"},
                    {"title": "2. OPORTUNIDADES MERCADO", "badge": "OPORTUNIDADES", "items": ["Expansión a Herramientas Miro y Excalidraw", "Integración con Agentes LLM (Gemini, Claude)", "Adopción Enterprise Cloud Architecture"], "bg": "#EFF6FF", "stroke": "#2563EB"},
                    {"title": "3. DEBILIDADES INTERNAS", "badge": "DEBILIDADES", "items": ["Curva de aprendizaje de DSL inicial", "Dependencia de validadores matemáticos estrictos"], "bg": "#FFFBEB", "stroke": "#D97706"},
                    {"title": "4. AMENAZAS COMPETENCIA", "badge": "AMENAZAS", "items": ["Generadores genéricos basados solo en Markdown", "APIs propietarias sin exportación vectorial limpia"], "bg": "#FEF2F2", "stroke": "#DC2626"}
                ]
            },
            output=os.path.join(OUTPUT_DIR, "01_matriz_swot.svg")
        )
        self.assertGreaterEqual(res_swot.vcs_score, 90.0)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, "01_matriz_swot.svg")))

        # 1B. Lean Canvas
        res_canvas = sketion.render(
            diagram_title="Lean Canvas de Negocio SaaS Gastronómico",
            archetype="lean_canvas",
            payload={"variant": "lean_canvas"},
            output=os.path.join(OUTPUT_DIR, "01_matriz_lean_canvas.svg")
        )
        self.assertGreaterEqual(res_canvas.vcs_score, 90.0)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, "01_matriz_lean_canvas.svg")))

    def test_02_archetype_board_kanban(self):
        """2. BOARD: Tablero Kanban / Scrum de Gestión de Flujo."""
        res_board = sketion.render(
            diagram_title="Sprint Board 42 — Core Engine Execution",
            archetype="board",
            payload={},
            output=os.path.join(OUTPUT_DIR, "02_board_kanban.svg")
        )
        self.assertGreaterEqual(res_board.vcs_score, 90.0)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, "02_board_kanban.svg")))

    def test_03_archetype_flujo_user_journey(self):
        """3. FLUJO: User Journey Map y Swimlanes Operativos."""
        res_flujo = sketion.render(
            diagram_title="User Journey de Reserva y Operación en Sala",
            archetype="flujo",
            payload={},
            output=os.path.join(OUTPUT_DIR, "03_flujo_user_journey.svg")
        )
        self.assertGreaterEqual(res_flujo.vcs_score, 90.0)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, "03_flujo_user_journey.svg")))

    def test_04_archetype_timeline_roadmap(self):
        """4. TIMELINE: Roadmap Estratégico y Cronograma de Entregas."""
        res_timeline = sketion.render(
            diagram_title="Roadmap de Evolución Tecnológica 2026",
            archetype="timeline",
            payload={},
            output=os.path.join(OUTPUT_DIR, "04_timeline_roadmap.svg")
        )
        self.assertGreaterEqual(res_timeline.vcs_score, 90.0)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, "04_timeline_roadmap.svg")))

    def test_05_archetype_red_cloud_architecture(self):
        """5. RED: Arquitectura Cloud, Microservicios y Sistemas RAG."""
        res_red = sketion.render(
            diagram_title="Arquitectura Cloud-Native Zero-Trust & RAG",
            archetype="red",
            payload={},
            output=os.path.join(OUTPUT_DIR, "05_red_cloud_arch.svg")
        )
        self.assertGreaterEqual(res_red.vcs_score, 90.0)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, "05_red_cloud_arch.svg")))

    def test_06_archetype_dashboard_kpis(self):
        """6. DASHBOARD: Cockpit de KPIs y Métricas Financieras."""
        res_dash = sketion.render(
            diagram_title="Cockpit de Operaciones & Métricas Financieras en Tiempo Real",
            archetype="dashboard",
            payload={},
            output=os.path.join(OUTPUT_DIR, "06_dashboard_kpis.svg")
        )
        self.assertGreaterEqual(res_dash.vcs_score, 90.0)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, "06_dashboard_kpis.svg")))

    def test_07_archetype_cerebro_radial_hub(self):
        """7. CEREBRO: Mind Maps radiales, Hub & Spoke y Mapas de Empatía."""
        res_cerebro = sketion.render(
            diagram_title="El Cerebro Central — Hub & Spoke Transaccional",
            archetype="cerebro",
            payload={},
            output=os.path.join(OUTPUT_DIR, "07_cerebro_radial_hub.svg")
        )
        self.assertGreaterEqual(res_cerebro.vcs_score, 90.0)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, "07_cerebro_radial_hub.svg")))

    def test_08_archetype_arbol_hierarchy(self):
        """8. ARBOL: Organigramas y Jerarquías Descendentes."""
        res_arbol = sketion.render(
            diagram_title="Estructura Organizacional & Jerarquía de Ingeniería",
            archetype="arbol",
            payload={},
            output=os.path.join(OUTPUT_DIR, "08_arbol_organigrama.svg")
        )
        self.assertGreaterEqual(res_arbol.vcs_score, 90.0)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, "08_arbol_organigrama.svg")))

    def test_09_archetype_storyboard_presentation(self):
        """9. STORYBOARD: Marcos de Presentación Tipo Slides."""
        res_story = sketion.render(
            diagram_title="Executive Storyboard: Propuesta de Modernización Cloud",
            archetype="storyboard",
            payload={},
            output=os.path.join(OUTPUT_DIR, "09_storyboard_slides.svg")
        )
        self.assertGreaterEqual(res_story.vcs_score, 90.0)
        self.assertTrue(os.path.exists(os.path.join(OUTPUT_DIR, "09_storyboard_slides.svg")))

    def test_10_layout_solver_canonical_algorithms(self):
        """10. Verificar que LayoutSolver maneja los 9 algoritmos canónicos."""
        for alg_name in ["matrix", "board", "swimlane", "timeline", "network", "dashboard", "radial", "tree", "storyboard"]:
            solver = LayoutSolver(algorithm=alg_name)
            n1 = solver.add_node("n1", "Node 1", is_hero=True)
            n2 = solver.add_node("n2", "Node 2")
            n3 = solver.add_node("n3", "Node 3")
            solver.connect("n1", "n2", label="Conn 1-2")
            solver.connect("n2", "n3", label="Conn 2-3")
            
            scene = ExcalidrawScene()
            fid = scene.add_frame(f"Test Layout {alg_name.upper()}", 0, 0, 1440, 900)
            paths = solver.render_to_scene(scene, frame_id=fid)
            self.assertEqual(len(paths), 2)
            self.assertGreaterEqual(len(scene.elements), 5)


if __name__ == "__main__":
    unittest.main()
