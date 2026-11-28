"""
Sketion Advanced Visual Archetypes (v12.2)
Cuatro arquetipos de organización avanzada con soporte completo de temas (Light / Dark BLUEPRINT / MONO):
  1. C4_MODEL         — C4 Context / Container / Component con frontera de sistema, personas, contenedores y protocolos.
  2. CUSTOMER_JOURNEY — Mapa de viaje del cliente con fases, acciones, touchpoints, curva emocional (-2..+2) y oportunidades.
  3. BENTO_KPI        — Tablero Bento editorial con tarjeta Hero, sparklines, barras de desglose y badges de estado.
  4. COMPARISON_TABLE — Matriz comparativa multi-columna con columna Hero recomendada y chips semánticos WCAG.
"""

from typing import Any, Dict, List, Optional, Tuple
from design.theme_engine import StyleDefinition, ThemeEngine, VisualStyleType
from render.excalidraw_builder import ExcalidrawScene, _ensure_readable_fg, _wrap_text
from visual_intelligence.brand_registry import BrandRegistry


V12_ARCHETYPE_ALIASES: Dict[str, str] = {
    "c4": "c4_model",
    "c4_model": "c4_model",
    "c4_context": "c4_model",
    "c4_container": "c4_model",
    "c4_component": "c4_model",
    "customer_journey": "customer_journey",
    "journey": "customer_journey",
    "journey_map": "customer_journey",
    "user_journey": "customer_journey",
    "bento": "bento_kpi",
    "bento_kpi": "bento_kpi",
    "bento_dashboard": "bento_kpi",
    "kpi_dashboard": "bento_kpi",
    "comparison": "comparison_table",
    "comparison_table": "comparison_table",
    "comparison_matrix": "comparison_table",
    "feature_matrix": "comparison_table",
}


def _resolve_palette(scene: ExcalidrawScene, theme: Optional[StyleDefinition]) -> StyleDefinition:
    if theme is not None:
        return theme
    if getattr(scene, "monochrome", False):
        return ThemeEngine.get_palette(VisualStyleType.MONO)
    bg = str(getattr(scene, "bg_color", "#FFFFFF")).lower()
    if bg in ("#0b1120", "#0f172a", "#111827", "#020617"):
        return ThemeEngine.get_palette(VisualStyleType.BLUEPRINT)
    return ThemeEngine.get_palette(VisualStyleType.TECH)


def _brand_or_icon(label: str, fallback: str) -> str:
    br = BrandRegistry.match_brand(label)
    if not br:
        return fallback
    bkey = getattr(br, "brand_id", None) or getattr(br, "vector_icon", None) or str(getattr(br, "display_name", "")).lower().replace(" ", "_")
    return f"brand:{bkey}" if bkey else fallback


def _is_dark(palette: Any) -> bool:
    return getattr(palette, "style_type", None) in (VisualStyleType.BLUEPRINT, VisualStyleType.OBSIDIAN) or str(getattr(palette, "background", "")).lower() in ("#0a0a0a", "#0b1120", "#0f172a", "#111827", "#141414")


def _is_mono(scene: ExcalidrawScene, palette: Any) -> bool:
    if bool(getattr(scene, "monochrome", False)) or getattr(palette, "style_type", None) == VisualStyleType.MONO:
        return True
    acc = str(getattr(palette, "accent", "")).strip().lstrip("#")
    if len(acc) == 6:
        try:
            r8, g8, b8 = int(acc[0:2], 16), int(acc[2:4], 16), int(acc[4:6], 16)
            return max(r8, g8, b8) - min(r8, g8, b8) == 0
        except ValueError:
            pass
    return False


class AdvancedArchetypesV12Engine:
    """Renderizador de los 4 arquetipos editoriales avanzados de Sketion v12.2."""

    @classmethod
    def resolve_archetype_name(cls, name: str) -> Optional[str]:
        clean = str(name or "").strip().lower().replace("-", "_").replace(" ", "_")
        return V12_ARCHETYPE_ALIASES.get(clean)

    @classmethod
    def render(cls,
               scene: ExcalidrawScene,
               archetype: str,
               x: float,
               y: float,
               w: float,
               h: float,
               frame_id: Optional[str] = None,
               payload: Optional[Dict[str, Any]] = None,
               title: Optional[str] = None,
               theme: Optional[StyleDefinition] = None):
        canonical = cls.resolve_archetype_name(archetype) or "c4_model"
        palette = _resolve_palette(scene, theme)
        if canonical == "c4_model":
            cls.render_c4_model(scene, x, y, w, h, frame_id=frame_id, payload=payload, title=title, theme=palette)
        elif canonical == "customer_journey":
            cls.render_customer_journey(scene, x, y, w, h, frame_id=frame_id, payload=payload, title=title, theme=palette)
        elif canonical == "bento_kpi":
            cls.render_bento_kpi(scene, x, y, w, h, frame_id=frame_id, payload=payload, title=title, theme=palette)
        elif canonical == "comparison_table":
            cls.render_comparison_table(scene, x, y, w, h, frame_id=frame_id, payload=payload, title=title, theme=palette)

    # -----------------------------------------------------------------------------------------------
    # 1. C4 MODEL (Context / Container / Component)
    # -----------------------------------------------------------------------------------------------
    @classmethod
    def render_c4_model(cls,
                        scene: ExcalidrawScene,
                        x: float,
                        y: float,
                        w: float,
                        h: float,
                        frame_id: Optional[str] = None,
                        payload: Optional[Dict[str, Any]] = None,
                        title: Optional[str] = None,
                        theme: Optional[StyleDefinition] = None):
        pal = _resolve_palette(scene, theme)
        mono = _is_mono(scene, pal)
        dark = _is_dark(pal)
        p = payload or {}

        c4_level = str(p.get("level") or "Container").title()
        sys_name = str(p.get("system_name") or p.get("system") or title or "Core Platform System")

        actors = p.get("actors") or p.get("personas") or [
            {"id": "user", "label": "Enterprise Customer", "role": "Web & Mobile Persona", "device": "browser"},
            {"id": "admin", "label": "Ops & Risk Analyst", "role": "Backoffice Console", "device": "actor"},
        ]
        containers = p.get("containers") or p.get("components") or [
            {"id": "web", "label": "Next.js Web App", "tech": "TypeScript / React", "shape": "browser", "description": "SSR Portal & Checkout"},
            {"id": "api", "label": "FastAPI Core API", "tech": "Python 3.12 / gRPC", "shape": "hexagon", "is_hero": True, "description": "Domain Orchestrator"},
            {"id": "worker", "label": "Event Worker", "tech": "Celery / AsyncIO", "shape": "hexagon", "description": "Settlement & Webhooks"},
            {"id": "db", "label": "PostgreSQL Ledger", "tech": "ACID Primary DB", "shape": "database", "description": "Transactions & Accounts"},
            {"id": "bus", "label": "Apache Kafka", "tech": "Event Streaming", "shape": "queue", "description": "tx.authorized / tx.settled"},
        ]
        externals = p.get("external_systems") or p.get("externals") or [
            {"id": "stripe", "label": "Stripe Payments", "tech": "External PSP API", "description": "Card Clearing & Payouts"},
            {"id": "openai", "label": "OpenAI Risk LLM", "tech": "External AI Service", "description": "Fraud Explanation Engine"},
        ]
        relationships = p.get("relationships") or [
            {"from": "user", "to": "web", "label": "HTTPS / TLS"},
            {"from": "admin", "to": "api", "label": "SSO / OAuth2"},
            {"from": "web", "to": "api", "label": "REST / JSON"},
            {"from": "api", "to": "db", "label": "SQL / ACID"},
            {"from": "api", "to": "bus", "label": "Publish Events"},
            {"from": "bus", "to": "worker", "label": "Consume"},
            {"from": "api", "to": "stripe", "label": "HTTPS Charge"},
            {"from": "worker", "to": "openai", "label": "Risk Prompt"},
        ]

        # Header C4 Badge + Title
        hdr_bg = pal.surface_elevated
        hdr_fg = _ensure_readable_fg(pal.accent, hdr_bg, mono=mono)
        badge_txt = f"C4 MODEL // LEVEL: {c4_level.upper()}"
        bw = max(210.0, len(badge_txt) * 7.2 + 24.0)
        scene.add_rect(x + 28.0, y + 18.0, bw, 28.0, bg=hdr_bg, stroke=pal.accent, stroke_w=1.4, roundness_type=3, frame_id=frame_id)
        scene.add_text(x + 40.0, y + 24.0, badge_txt, font_size=11, font_family=3, color=hdr_fg, frame_id=frame_id)
        scene.add_text(x + bw + 44.0, y + 22.0, str(title or f"{sys_name} — C4 {c4_level} Diagram"), font_size=15, font_family=2, color=pal.text_main, frame_id=frame_id)

        pos_map: Dict[str, Tuple[float, float, float, float]] = {}

        # Band 1: Personas / Actors (Top)
        act_y = y + 66.0
        act_w, act_h = 250.0, 96.0
        n_act = min(4, len(actors))
        act_gap = 70.0
        total_act_w = n_act * act_w + max(0, n_act - 1) * act_gap
        act_x0 = x + max(40.0, (max(w, 1360.0) - total_act_w) * 0.42)
        for i, act in enumerate(actors[:4]):
            ax = act_x0 + i * (act_w + act_gap)
            aid = str(act.get("id") or f"actor_{i}")
            albl = str(act.get("label") or act.get("name") or f"Persona {i+1}")
            arole = str(act.get("role") or act.get("description") or "External Person")
            scene.add_actor_node(
                ax, act_y, act_w, act_h,
                albl, f"[Person] {arole}",
                icon=_brand_or_icon(albl, "user"),
                bg=pal.surface_elevated,
                stroke=pal.accent if i == 0 else pal.border,
                frame_id=frame_id,
            )
            pos_map[aid] = (ax, act_y, act_w, act_h)

        # Band 2: System Boundary Box (Left-Center) + External Systems Column (Right)
        sys_x = x + 36.0
        sys_y = act_y + act_h + 74.0
        c_list = containers[:6]
        cols = 3 if len(c_list) >= 3 else max(1, len(c_list))
        rows = (len(c_list) + cols - 1) // cols
        card_w, card_h = 268.0, 120.0
        c_gap_x, c_gap_y = 76.0, 90.0
        sys_w = 52.0 + cols * card_w + max(0, cols - 1) * c_gap_x + 52.0
        sys_h = 64.0 + rows * card_h + max(0, rows - 1) * c_gap_y + 48.0

        bound_bg = ("#121212" if (dark and mono) else ("#0F172A" if dark else ("#F5F5F5" if mono else "#F8FAFC")))
        scene.add_rect(sys_x, sys_y, sys_w, sys_h, bg=bound_bg, stroke=pal.accent, stroke_w=1.8, stroke_style="dashed", roundness_type=3, frame_id=frame_id)
        scene.add_text(sys_x + 20.0, sys_y + 14.0, f"[SYSTEM BOUNDARY]  {sys_name.upper()}", font_size=11, font_family=3, color=_ensure_readable_fg(pal.accent, bound_bg, mono=mono), frame_id=frame_id)

        for idx, cont in enumerate(c_list):
            r_idx = idx // cols
            c_idx = idx % cols
            cx = sys_x + 52.0 + c_idx * (card_w + c_gap_x)
            cy = sys_y + 56.0 + r_idx * (card_h + c_gap_y)
            cid = str(cont.get("id") or f"c_{idx}")
            clbl = str(cont.get("label") or cont.get("name") or f"Container {idx+1}")
            ctech = str(cont.get("tech") or cont.get("technology") or "Container")
            cdesc = str(cont.get("description") or "")
            sub_txt = f"[{ctech}] {cdesc}".strip()
            shp = str(cont.get("shape") or "hexagon").lower()
            is_h = bool(cont.get("is_hero", False))
            ico = _brand_or_icon(f"{clbl} {ctech}", "server")

            if shp == "database":
                scene.add_database_cylinder(cx, cy, card_w, card_h, clbl, sub_txt, badge="DATABASE", is_hero=is_h, bg=pal.surface, stroke=pal.accent if is_h else pal.border, icon=ico, frame_id=frame_id)
            elif shp == "queue":
                scene.add_streaming_pipe(cx, cy, card_w, card_h, clbl, [cdesc or ctech], badge="STREAM", bg=pal.surface, stroke=pal.accent if is_h else pal.border, icon=ico, frame_id=frame_id)
            elif shp == "browser":
                scene.add_device_mockup(cx, cy, card_w, card_h, clbl, sub_txt, device="browser", icon=ico, is_hero=is_h, bg=pal.surface, stroke=pal.accent if is_h else pal.border, frame_id=frame_id)
            elif shp == "cloud":
                scene.add_cloud_node(cx, cy, card_w, card_h, clbl, sub_txt, badge="CLOUD", icon=ico, is_hero=is_h, bg=pal.surface, stroke=pal.accent if is_h else pal.border, frame_id=frame_id)
            else:
                scene.add_hexagon_node(cx, cy, card_w, card_h, clbl, sub_txt, badge="CORE HERO" if is_h else "SERVICE", icon=ico, is_hero=is_h, bg=pal.surface_elevated if is_h else pal.surface, stroke=pal.accent if is_h else pal.border, frame_id=frame_id)
            pos_map[cid] = (cx, cy, card_w, card_h)

        # Band 3: External Systems (Right side of System Boundary)
        ext_x = sys_x + sys_w + 86.0
        ext_w, ext_h = 258.0, 116.0
        for ei, ext in enumerate(externals[:4]):
            ey = sys_y + 42.0 + ei * (ext_h + 64.0)
            eid = str(ext.get("id") or f"ext_{ei}")
            elbl = str(ext.get("label") or ext.get("name") or f"External {ei+1}")
            etech = str(ext.get("tech") or "External System")
            edesc = str(ext.get("description") or "")
            ico = _brand_or_icon(f"{elbl} {etech}", "globe")
            scene.add_quad_card(
                ext_x, ey, ext_w, ext_h,
                elbl, f"[{etech}] {edesc}".strip(),
                badge="EXTERNAL SYSTEM",
                icon=ico,
                is_hero=False,
                bg=pal.surface,
                stroke=pal.neutral,
                text_color=pal.text_main,
                frame_id=frame_id,
            )
            pos_map[eid] = (ext_x, ey, ext_w, ext_h)

        # Relationships via ManhattanRouter (0 perforaciones de nodos ni etiquetas encima de tarjetas)
        from layout.manhattan_router import ManhattanRouter, RoutingContext
        from layout.ports import NodeBoundary

        nb_map: Dict[str, NodeBoundary] = {
            nid: NodeBoundary(x=nx, y=ny, w=nw, h=nh, node_id=nid)
            for nid, (nx, ny, nw, nh) in pos_map.items()
        }
        obstacles: List[NodeBoundary] = list(nb_map.values())
        router = ManhattanRouter(RoutingContext(obstacles=obstacles, safe_padding=22.0))
        pill_bg = pal.surface_elevated
        pill_fg = _ensure_readable_fg(pal.text_main, pill_bg, mono=mono)
        placed_pills: List[Tuple[float, float, float, float]] = []

        for rel in relationships:
            src_id = str(rel.get("from") or rel.get("source") or "")
            dst_id = str(rel.get("to") or rel.get("target") or "")
            if src_id not in nb_map or dst_id not in nb_map:
                continue
            rlbl = str(rel.get("label") or "").strip()
            is_crit = bool(rel.get("critical", False)) or src_id in ("user", "merchant", "api")
            routed = router.route(nb_map[src_id], nb_map[dst_id], relation_type="critical" if is_crit else "sync", label=rlbl or None)
            pts = routed.points if (hasattr(routed, "points") and len(routed.points) >= 2) else []
            if len(pts) < 2:
                continue
            col = pal.accent if is_crit else pal.neutral
            rel_pts = [[float(px) - float(pts[0][0]), float(py) - float(pts[0][1])] for px, py in pts]
            arr_el = scene._base_element(
                "arrow", float(pts[0][0]), float(pts[0][1]),
                max(1.0, max(float(p[0]) for p in pts) - min(float(p[0]) for p in pts)),
                max(1.0, max(float(p[1]) for p in pts) - min(float(p[1]) for p in pts)),
                col, "transparent", stroke_w=1.8 if is_crit else 1.4, roundness=None, frame_id=frame_id,
            )
            arr_el.update({"points": rel_pts, "lastCommittedPoint": None, "startBinding": None, "endBinding": None, "startArrowhead": None, "endArrowhead": "triangle"})
            scene.elements.append(arr_el)

            if rlbl:
                seg_candidates: List[Tuple[float, float, float]] = []
                for si in range(len(pts) - 1):
                    x1, y1 = float(pts[si][0]), float(pts[si][1])
                    x2, y2 = float(pts[si + 1][0]), float(pts[si + 1][1])
                    seg_len = abs(x2 - x1) + abs(y2 - y1)
                    seg_candidates.append((seg_len, (x1 + x2) * 0.5, (y1 + y2) * 0.5))
                seg_candidates.sort(key=lambda t: t[0], reverse=True)
                pw = max(68.0, len(rlbl) * 6.0 + 16.0)
                ph = 22.0
                chosen_mx, chosen_my = seg_candidates[0][1], seg_candidates[0][2]
                for _, cand_x, cand_y in seg_candidates:
                    rx0, ry0 = cand_x - pw * 0.5, cand_y - ph * 0.5
                    hits_node = any(not (rx0 + pw < ob.x - 4 or rx0 > ob.x + ob.w + 4 or ry0 + ph < ob.y - 4 or ry0 > ob.y + ob.h + 4) for ob in obstacles)
                    hits_pill = any(not (rx0 + pw < px0 or rx0 > px0 + pw0 or ry0 + ph < py0 or ry0 > py0 + ph0) for px0, py0, pw0, ph0 in placed_pills)
                    if not hits_node and not hits_pill:
                        chosen_mx, chosen_my = cand_x, cand_y
                        break
                placed_pills.append((chosen_mx - pw * 0.5, chosen_my - ph * 0.5, pw, ph))
                scene.add_rect(chosen_mx - pw * 0.5, chosen_my - ph * 0.5, pw, ph, bg=pill_bg, stroke=col, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
                t_el = scene.add_text(chosen_mx - pw * 0.5 + 4.0, chosen_my - ph * 0.5 + 5.0, rlbl[:22], font_size=9, font_family=3, color=pill_fg, align="center", frame_id=frame_id)
                t_el["width"] = pw - 8.0

        # Footer Legend
        max_y_all = max((v[1] + v[3] for v in pos_map.values()), default=sys_y + sys_h)
        max_y_all = max(max_y_all, sys_y + sys_h)
        total_w_all = max(sys_w + 76.0 + ext_w, 1180.0)
        scene.add_legend_footer(
            sys_x, max_y_all + 36.0, total_w_all,
            swatches=[
                {"label": "Person / Actor", "bg": pal.surface_elevated, "stroke": pal.accent},
                {"label": f"C4 {c4_level} Container", "bg": pal.surface, "stroke": pal.border},
                {"label": "External System", "bg": pal.surface, "stroke": pal.neutral},
                {"label": "Primary Protocol", "bg": pal.surface, "stroke": pal.accent, "is_arrow": True},
            ],
            note=f"C4 {c4_level} Architecture — {sys_name}",
            mono=mono,
            frame_id=frame_id,
        )

    # -----------------------------------------------------------------------------------------------
    # 2. CUSTOMER JOURNEY MAP (Phases + Touchpoints + Emotional Curve + Opportunities)
    # -----------------------------------------------------------------------------------------------
    @classmethod
    def render_customer_journey(cls,
                                scene: ExcalidrawScene,
                                x: float,
                                y: float,
                                w: float,
                                h: float,
                                frame_id: Optional[str] = None,
                                payload: Optional[Dict[str, Any]] = None,
                                title: Optional[str] = None,
                                theme: Optional[StyleDefinition] = None):
        pal = _resolve_palette(scene, theme)
        mono = _is_mono(scene, pal)
        dark = _is_dark(pal)
        p = payload or {}

        persona = str(p.get("persona") or "B2B Product Buyer — Mid-Market SaaS")
        stages = p.get("stages") or [
            {"name": "Discovery", "channel": "Search & Docs", "action": "Finds interactive benchmark and API docs", "emotion": 1, "emotion_label": "+1 Curious", "opportunity": "Add live sandbox without signup"},
            {"name": "Evaluation", "channel": "Web Trial", "action": "Tests diagram import with real SQL schema", "emotion": 2, "emotion_label": "+2 Delighted", "is_hero": True, "opportunity": "Auto-share SVG link to team"},
            {"name": "Procurement", "channel": "Security Review", "action": "Checks offline mode and SOC2 compliance", "emotion": -1, "emotion_label": "-1 Friction", "opportunity": "One-click compliance packet"},
            {"name": "Onboarding", "channel": "CLI & IDE", "action": "Integrates CI pipeline and custom logos", "emotion": 1, "emotion_label": "+1 Confident", "opportunity": "Prebuilt GitHub Action template"},
            {"name": "Advocacy", "channel": "Team Gallery", "action": "Publishes dual-theme diagrams in READMEs", "emotion": 2, "emotion_label": "+2 Advocate", "opportunity": "Shared organization icon pack"},
        ]
        stages = stages[:6]
        n = max(1, len(stages))

        # Top Persona Header
        lbl_col_w = 158.0
        col_w = 236.0
        col_gap = 20.0
        total_w = lbl_col_w + 18.0 + n * col_w + max(0, n - 1) * col_gap

        scene.add_rect(x + 24.0, y + 18.0, total_w, 46.0, bg=pal.surface_elevated, stroke=pal.accent, stroke_w=1.5, roundness_type=3, frame_id=frame_id)
        scene.add_text(x + 40.0, y + 31.0, str(title or "CUSTOMER JOURNEY MAP").upper(), font_size=14, font_family=2, color=_ensure_readable_fg(pal.accent, pal.surface_elevated, mono=mono), frame_id=frame_id)
        persona_txt = f"PERSONA: {persona[:54]}"
        scene.add_text(x + total_w - len(persona_txt) * 6.8, y + 33.0, persona_txt, font_size=10, font_family=3, color=pal.text_muted, frame_id=frame_id)

        # Row bands geometry
        row_defs = [
            ("STAGES", 76.0),
            ("ACTIONS &\nTOUCHPOINTS", 128.0),
            ("EMOTION\nCURVE", 172.0),
            ("OPPORTUNITIES", 118.0),
        ]
        row_ys: List[float] = []
        cur_y = y + 82.0
        for _, rh in row_defs:
            row_ys.append(cur_y)
            cur_y += rh + 14.0

        band_bg_alt = "#111827" if dark else ("#F5F5F5" if mono else "#F8FAFC")
        for ri, (rlabel, rh) in enumerate(row_defs):
            ry = row_ys[ri]
            scene.add_rect(x + 24.0, ry, lbl_col_w, rh, bg=pal.surface_elevated if ri == 2 else band_bg_alt, stroke=pal.border, stroke_w=1.2, roundness_type=3, frame_id=frame_id)
            scene.add_text(x + 36.0, ry + (rh - (28.0 if "\n" in rlabel else 14.0)) * 0.5, rlabel, font_size=10, font_family=3, color=pal.text_main, frame_id=frame_id)

        # Emotion track full background + zero baseline
        emo_x0 = x + 24.0 + lbl_col_w + 18.0
        emo_w = total_w - lbl_col_w - 18.0
        emo_y = row_ys[2]
        emo_h = row_defs[2][1]
        scene.add_rect(emo_x0, emo_y, emo_w, emo_h, bg=band_bg_alt, stroke=pal.border, stroke_w=1.1, roundness_type=3, frame_id=frame_id)
        mid_emo_y = emo_y + emo_h * 0.52
        scene.add_line(emo_x0 + 16.0, mid_emo_y, emo_x0 + emo_w - 16.0, mid_emo_y, stroke=pal.border, stroke_w=1.0, dashed=True, frame_id=frame_id)
        scene.add_text(emo_x0 + 10.0, emo_y + 10.0, "+2 HIGH", font_size=9, font_family=3, color=pal.text_muted, frame_id=frame_id)
        scene.add_text(emo_x0 + 10.0, mid_emo_y - 14.0, "0 NEUTRAL", font_size=9, font_family=3, color=pal.text_muted, frame_id=frame_id)
        scene.add_text(emo_x0 + 10.0, emo_y + emo_h - 20.0, "-2 FRICTION", font_size=9, font_family=3, color=pal.text_muted, frame_id=frame_id)

        emo_points: List[Tuple[float, float, float, str]] = []

        for idx, st in enumerate(stages):
            cx = emo_x0 + idx * (col_w + col_gap)
            is_h = bool(st.get("is_hero", False))
            sname = str(st.get("name") or st.get("label") or f"Stage {idx+1}")
            channel = str(st.get("channel") or st.get("touchpoint") or "Digital")
            action = str(st.get("action") or st.get("description") or "")
            opp = str(st.get("opportunity") or st.get("pain_point") or "Streamline handoff")
            score = max(-2.0, min(2.0, float(st.get("emotion", st.get("score", 0.0)))))
            elbl = str(st.get("emotion_label") or (f"+{score:g}" if score > 0 else f"{score:g}"))

            # Row 0: Stage header card
            s_bg = pal.accent if (is_h and not mono) else (pal.surface_elevated if is_h else pal.surface)
            s_fg = _ensure_readable_fg("#FFFFFF" if (is_h and not mono) else pal.text_main, s_bg, mono=mono)
            scene.add_rect(cx, row_ys[0], col_w, row_defs[0][1], bg=s_bg, stroke=pal.accent if is_h else pal.border, stroke_w=2.0 if is_h else 1.3, roundness_type=3, frame_id=frame_id)
            scene.add_text(cx + 14.0, row_ys[0] + 12.0, f"0{idx+1}", font_size=10, font_family=3, color=s_fg, frame_id=frame_id)
            scene.add_text(cx + 14.0, row_ys[0] + 32.0, sname[:22], font_size=14, font_family=2, color=s_fg, frame_id=frame_id)
            if idx < n - 1:
                scene.add_arrow(cx + col_w, row_ys[0] + row_defs[0][1] * 0.5, cx + col_w + col_gap, row_ys[0] + row_defs[0][1] * 0.5, stroke=pal.accent if is_h else pal.neutral, stroke_w=1.6, frame_id=frame_id)

            # Row 1: Actions & Touchpoint pill
            scene.add_rect(cx, row_ys[1], col_w, row_defs[1][1], bg=pal.surface, stroke=pal.border, stroke_w=1.2, roundness_type=3, frame_id=frame_id)
            ch_w = min(col_w - 24.0, max(76.0, len(channel) * 6.5 + 16.0))
            scene.add_rect(cx + 12.0, row_ys[1] + 12.0, ch_w, 22.0, bg=pal.surface_elevated, stroke=pal.accent if is_h else pal.border, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            scene.add_text(cx + 18.0, row_ys[1] + 16.0, channel[:22], font_size=9, font_family=3, color=_ensure_readable_fg(pal.accent if is_h else pal.text_main, pal.surface_elevated, mono=mono), frame_id=frame_id)
            w_act = _wrap_text(action, col_w - 26.0, 11)
            scene.add_text(cx + 12.0, row_ys[1] + 46.0, "\n".join(w_act.split("\n")[:4]), font_size=11, font_family=2, color=pal.text_main, frame_id=frame_id)

            # Row 2: Record emotion point coordinates
            px = cx + col_w * 0.5
            py = mid_emo_y - (score / 2.0) * (emo_h * 0.32)
            emo_points.append((px, py, score, elbl))

            # Row 3: Opportunities / Pain Points card
            opp_stroke = ("#B91C1C" if (score < 0 and not mono) else (pal.accent if is_h else pal.border))
            scene.add_rect(cx, row_ys[3], col_w, row_defs[3][1], bg=pal.surface, stroke=opp_stroke, stroke_w=1.6 if score < 0 else 1.2, roundness_type=3, frame_id=frame_id)
            tag_txt = "FRICTION FIX" if score < 0 else "OPPORTUNITY"
            scene.add_text(cx + 12.0, row_ys[3] + 12.0, tag_txt, font_size=9, font_family=3, color=_ensure_readable_fg(opp_stroke, pal.surface, mono=mono), frame_id=frame_id)
            w_opp = _wrap_text(opp, col_w - 26.0, 11)
            scene.add_text(cx + 12.0, row_ys[3] + 34.0, "\n".join(w_opp.split("\n")[:4]), font_size=11, font_family=2, color=pal.text_main, frame_id=frame_id)

        # Draw Emotional Curve polyline & nodes
        if len(emo_points) >= 2:
            rel_pts = [[px - emo_points[0][0], py - emo_points[0][1]] for px, py, _, _ in emo_points]
            curve_el = scene._base_element(
                "line", emo_points[0][0], emo_points[0][1],
                max(1.0, emo_points[-1][0] - emo_points[0][0]),
                max(1.0, max(p[1] for p in emo_points) - min(p[1] for p in emo_points)),
                pal.accent, "transparent", stroke_w=2.6, roundness={"type": 2}, frame_id=frame_id,
            )
            curve_el.update({"points": rel_pts, "lastCommittedPoint": None, "startBinding": None, "endBinding": None, "startArrowhead": None, "endArrowhead": None})
            scene.elements.append(curve_el)

        for px, py, score, elbl in emo_points:
            node_col = ("#222222" if mono else ("#DC2626" if score < 0 else ("#059669" if score >= 1.5 else pal.accent)))
            scene.add_ellipse(px - 9.0, py - 9.0, 18.0, 18.0, bg=node_col, stroke=pal.surface, stroke_w=2.0, frame_id=frame_id)
            lbl_y = py - 34.0 if score >= 0 else py + 14.0
            pw = max(72.0, len(elbl) * 6.3 + 16.0)
            scene.add_rect(px - pw * 0.5, lbl_y, pw, 20.0, bg=pal.surface, stroke=node_col, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            t_el = scene.add_text(px - pw * 0.5 + 4.0, lbl_y + 3.0, elbl[:18], font_size=9, font_family=3, color=_ensure_readable_fg(node_col, pal.surface, mono=mono), align="center", frame_id=frame_id)
            t_el["width"] = pw - 8.0

        scene.add_legend_footer(
            x + 24.0, cur_y + 8.0, total_w,
            swatches=[
                {"label": "Hero Stage", "bg": pal.surface_elevated, "stroke": pal.accent},
                {"label": "Emotion Curve (-2..+2)", "bg": pal.surface, "stroke": pal.accent, "is_arrow": True},
                {"label": "Friction Alert", "bg": pal.surface, "stroke": "#333333" if mono else "#DC2626"},
            ],
            note=f"Customer Journey Map — {n} Stages with Sentiment Curve",
            mono=mono,
            frame_id=frame_id,
        )

    # -----------------------------------------------------------------------------------------------
    # 3. BENTO KPI DASHBOARD (Hero Metric + Sparklines + Breakdown Bars + Highlights)
    # -----------------------------------------------------------------------------------------------
    @classmethod
    def render_bento_kpi(cls,
                         scene: ExcalidrawScene,
                         x: float,
                         y: float,
                         w: float,
                         h: float,
                         frame_id: Optional[str] = None,
                         payload: Optional[Dict[str, Any]] = None,
                         title: Optional[str] = None,
                         theme: Optional[StyleDefinition] = None):
        pal = _resolve_palette(scene, theme)
        mono = _is_mono(scene, pal)
        dark = _is_dark(pal)
        p = payload or {}

        hero = p.get("hero") or {
            "title": "Monthly Recurring Revenue (MRR)",
            "value": "$1.42M",
            "delta": "+18.4% YoY",
            "badge": "CORE KPI",
            "trend": [820, 910, 960, 1080, 1190, 1310, 1420],
        }
        kpis = p.get("kpis") or [
            {"title": "Net Revenue Retention", "value": "124%", "delta": "+4.2%", "badge": "RETENTION", "trend": [112, 114, 117, 119, 121, 124]},
            {"title": "P99 API Latency", "value": "42 ms", "delta": "-28.0%", "badge": "SLA", "trend": [76, 68, 61, 55, 48, 42]},
            {"title": "Active Enterprise Teams", "value": "384", "delta": "+31", "badge": "GROWTH", "trend": [210, 248, 282, 315, 353, 384]},
            {"title": "Automated CI Pass Rate", "value": "99.4%", "delta": "+1.1%", "badge": "QUALITY", "trend": [96.2, 97.1, 98.0, 98.6, 99.1, 99.4]},
        ]
        breakdown = p.get("breakdown") or [
            {"label": "Enterprise Cloud", "pct": 54},
            {"label": "Self-Serve Pro", "pct": 31},
            {"label": "API Usage Tier", "pct": 15},
        ]
        highlights = p.get("highlights") or [
            "Zero P1 incidents in Q4",
            "SOC2 Type II renewed",
            "EU Frankfurt region live",
        ]

        # Bento Grid Geometry (4 columns x 2 rows)
        gx0 = x + 28.0
        gy0 = y + 66.0
        gap = 22.0
        unit_w = 290.0
        row1_h = 190.0
        row2_h = 205.0
        grid_w = 4 * unit_w + 3 * gap

        # Top Bar
        scene.add_text(gx0, y + 22.0, str(title or "EXECUTIVE BENTO KPI DASHBOARD").upper(), font_size=16, font_family=2, color=pal.text_main, frame_id=frame_id)
        period = str(p.get("period") or "Q4 2026 // LIVE TELEMETRY")
        pw = max(170.0, len(period) * 6.8 + 24.0)
        scene.add_rect(gx0 + grid_w - pw, y + 18.0, pw, 28.0, bg=pal.surface_elevated, stroke=pal.accent, stroke_w=1.2, roundness_type=3, frame_id=frame_id)
        scene.add_text(gx0 + grid_w - pw + 12.0, y + 24.0, period[:30], font_size=10, font_family=3, color=_ensure_readable_fg(pal.accent, pal.surface_elevated, mono=mono), frame_id=frame_id)

        # Row 1 Left: 2-Column Hero KPI Sparkline Card
        hero_w = 2 * unit_w + gap
        scene.add_kpi_sparkline_card(
            gx0, gy0, hero_w, row1_h,
            title=str(hero.get("title") or "Primary KPI"),
            value=str(hero.get("value") or "100%"),
            delta=str(hero.get("delta") or "+12.0%"),
            trend=hero.get("trend"),
            badge=str(hero.get("badge") or "HERO KPI"),
            is_hero=True,
            bg=pal.surface_elevated,
            stroke=pal.accent,
            frame_id=frame_id,
        )

        # Row 1 Right: 2 Side KPI Sparklines
        for idx, kpi in enumerate(kpis[:2]):
            kx = gx0 + hero_w + gap + idx * (unit_w + gap)
            scene.add_kpi_sparkline_card(
                kx, gy0, unit_w, row1_h,
                title=str(kpi.get("title") or f"KPI {idx+1}"),
                value=str(kpi.get("value") or "0"),
                delta=str(kpi.get("delta") or ""),
                trend=kpi.get("trend"),
                badge=str(kpi.get("badge") or "METRIC"),
                is_hero=False,
                bg=pal.surface,
                stroke=pal.accent if idx == 0 else ("#444444" if mono else "#059669"),
                frame_id=frame_id,
            )

        # Row 2 Left: 2 Secondary KPI Sparklines
        r2y = gy0 + row1_h + gap
        for idx, kpi in enumerate(kpis[2:4]):
            kx = gx0 + idx * (unit_w + gap)
            scene.add_kpi_sparkline_card(
                kx, r2y, unit_w, row2_h,
                title=str(kpi.get("title") or f"KPI {idx+3}"),
                value=str(kpi.get("value") or "0"),
                delta=str(kpi.get("delta") or ""),
                trend=kpi.get("trend"),
                badge=str(kpi.get("badge") or "METRIC"),
                is_hero=False,
                bg=pal.surface,
                stroke=pal.border if mono else pal.accent,
                frame_id=frame_id,
            )

        # Row 2 Col 3: Revenue / Segment Breakdown Progress Bars Tile
        bx = gx0 + 2 * (unit_w + gap)
        scene.add_rect(bx, r2y, unit_w, row2_h, bg=pal.surface, stroke=pal.border, stroke_w=1.4, roundness_type=3, frame_id=frame_id)
        scene.add_text(bx + 16.0, r2y + 14.0, "SEGMENT MIX", font_size=10, font_family=3, color=pal.text_muted, frame_id=frame_id)
        scene.add_icon("chart", bx + unit_w - 34.0, r2y + 10.0, size=18.0, color=pal.accent, frame_id=frame_id)
        track_bg = "#1E293B" if dark else ("#E5E5E5" if mono else "#E2E8F0")
        bar_col = "#222222" if mono else pal.accent
        for bi, bitem in enumerate(breakdown[:3]):
            by = r2y + 44.0 + bi * 48.0
            blbl = str(bitem.get("label") or f"Segment {bi+1}")
            pct = max(2.0, min(100.0, float(bitem.get("pct", 30))))
            scene.add_text(bx + 16.0, by, blbl[:22], font_size=11, font_family=2, color=pal.text_main, frame_id=frame_id)
            scene.add_text(bx + unit_w - 50.0, by, f"{int(round(pct))}%", font_size=11, font_family=3, color=_ensure_readable_fg(bar_col, pal.surface, mono=mono), frame_id=frame_id)
            bar_max_w = unit_w - 32.0
            scene.add_rect(bx + 16.0, by + 20.0, bar_max_w, 12.0, bg=track_bg, stroke=track_bg, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            scene.add_rect(bx + 16.0, by + 20.0, max(12.0, bar_max_w * (pct / 100.0)), 12.0, bg=bar_col, stroke=bar_col, stroke_w=1.0, roundness_type=3, frame_id=frame_id)

        # Row 2 Col 4: Operational Highlights Tile
        hx = gx0 + 3 * (unit_w + gap)
        scene.add_rect(hx, r2y, unit_w, row2_h, bg=pal.surface, stroke=pal.border, stroke_w=1.4, roundness_type=3, frame_id=frame_id)
        scene.add_text(hx + 16.0, r2y + 14.0, "KEY HIGHLIGHTS", font_size=10, font_family=3, color=pal.text_muted, frame_id=frame_id)
        scene.add_icon("check", hx + unit_w - 34.0, r2y + 10.0, size=18.0, color=pal.accent, frame_id=frame_id)
        for hi, htxt in enumerate(highlights[:3]):
            hy = r2y + 46.0 + hi * 48.0
            scene.add_callout_pin(
                hx + 14.0, hy, hi + 1, str(htxt)[:28],
                bg=pal.surface_elevated,
                stroke=pal.accent,
                frame_id=frame_id,
            )

        scene.add_legend_footer(
            gx0, r2y + row2_h + 26.0, grid_w,
            swatches=[
                {"label": "Hero Metric Tile", "bg": pal.surface_elevated, "stroke": pal.accent},
                {"label": "Trend Sparkline", "bg": pal.surface, "stroke": pal.accent, "is_arrow": True},
                {"label": "Breakdown & Milestones", "bg": pal.surface, "stroke": pal.border},
            ],
            note="Bento KPI Grid — Executive Telemetry Overview",
            mono=mono,
            frame_id=frame_id,
        )

    # -----------------------------------------------------------------------------------------------
    # 4. COMPARISON TABLE (Structured Feature Matrix with Recommended Hero Column)
    # -----------------------------------------------------------------------------------------------
    @classmethod
    def render_comparison_table(cls,
                                scene: ExcalidrawScene,
                                x: float,
                                y: float,
                                w: float,
                                h: float,
                                frame_id: Optional[str] = None,
                                payload: Optional[Dict[str, Any]] = None,
                                title: Optional[str] = None,
                                theme: Optional[StyleDefinition] = None):
        pal = _resolve_palette(scene, theme)
        mono = _is_mono(scene, pal)
        dark = _is_dark(pal)
        p = payload or {}

        columns = p.get("columns") or [
            {"name": "Sketion v12.2", "subtitle": "Deterministic Engine", "is_hero": True},
            {"name": "Generic LLM SVG", "subtitle": "Prompt-Only Output", "is_hero": False},
            {"name": "Manual Whiteboard", "subtitle": "Hand-Drawn Canvas", "is_hero": False},
        ]
        rows = p.get("rows") or [
            {"criterion": "Zero Collisions & WCAG Check", "values": ["YES", "NO", "PARTIAL"]},
            {"criterion": "Real Brand Logos (SVGL/Iconoir)", "values": ["NATIVE", "NO", "PARTIAL"]},
            {"criterion": "SQL / Docker / Repo AST Import", "values": ["YES", "PARTIAL", "NO"]},
            {"criterion": "Dual Light/Dark + Mermaid + PDF", "values": ["YES", "NO", "PARTIAL"]},
            {"criterion": "Generation Speed (160 diagrams)", "values": ["1.32 s", "~45 min", "~2 weeks"]},
        ]

        columns = columns[:5]
        rows = rows[:9]
        n_cols = max(1, len(columns))
        crit_w = 320.0
        col_w = 240.0
        total_w = crit_w + n_cols * col_w
        hdr_h = 74.0
        row_h = 54.0

        tx = x + 28.0
        ty = y + 66.0

        # Title
        scene.add_text(tx, y + 20.0, str(title or "TECHNICAL COMPARISON MATRIX").upper(), font_size=16, font_family=2, color=pal.text_main, frame_id=frame_id)

        # Outer table frame
        tbl_h = hdr_h + len(rows) * row_h
        scene.add_rect(tx, ty, total_w, tbl_h, bg=pal.surface, stroke=pal.border, stroke_w=1.5, roundness_type=3, frame_id=frame_id)

        # Left header cell
        scene.add_rect(tx, ty, crit_w, hdr_h, bg=pal.surface_elevated, stroke=pal.border, stroke_w=1.2, roundness_type=0, frame_id=frame_id)
        scene.add_icon("layers", tx + 16.0, ty + 26.0, size=18.0, color=pal.accent, frame_id=frame_id)
        scene.add_text(tx + 42.0, ty + 28.0, "EVALUATION CRITERION", font_size=11, font_family=3, color=pal.text_muted, frame_id=frame_id)

        # Column Headers
        for ci, col in enumerate(columns):
            cx = tx + crit_w + ci * col_w
            is_h = bool(col.get("is_hero", False))
            h_bg = pal.accent if (is_h and not mono) else (pal.surface_elevated if is_h else pal.surface)
            h_fg = _ensure_readable_fg("#FFFFFF" if (is_h and not mono) else pal.text_main, h_bg, mono=mono)
            scene.add_rect(cx, ty, col_w, hdr_h, bg=h_bg, stroke=pal.accent if is_h else pal.border, stroke_w=2.0 if is_h else 1.2, roundness_type=0, frame_id=frame_id)
            if is_h:
                scene.add_text(cx + 14.0, ty + 9.0, "RECOMMENDED", font_size=9, font_family=3, color=h_fg, frame_id=frame_id)
            scene.add_text(cx + 14.0, ty + (26.0 if is_h else 18.0), str(col.get("name") or f"Option {ci+1}")[:22], font_size=14, font_family=2, color=h_fg, frame_id=frame_id)
            sub = str(col.get("subtitle") or "")
            if sub:
                scene.add_text(cx + 14.0, ty + (48.0 if is_h else 42.0), sub[:26], font_size=10, font_family=2, color=h_fg if (is_h and not mono) else pal.text_muted, frame_id=frame_id)

        # Data Rows (disciplina cromática 90/10: máx 2 tonos neutros + 1 acento)
        zebra_bg = pal.surface_elevated
        hero_tint = "#13203A" if dark else (pal.surface_elevated if mono else "#EFF6FF")

        for ri, row in enumerate(rows):
            ry = ty + hdr_h + ri * row_h
            r_bg = zebra_bg if (ri % 2 == 1) else pal.surface
            scene.add_rect(tx, ry, crit_w, row_h, bg=r_bg, stroke=pal.border, stroke_w=1.0, roundness_type=0, frame_id=frame_id)
            crit_txt = _wrap_text(str(row.get("criterion") or f"Criterion {ri+1}"), crit_w - 28.0, 11).split("\n")[0]
            scene.add_text(tx + 18.0, ry + 18.0, crit_txt, font_size=11, font_family=2, color=pal.text_main, frame_id=frame_id)

            vals = row.get("values") or []
            for ci, col in enumerate(columns):
                cx = tx + crit_w + ci * col_w
                is_h = bool(col.get("is_hero", False))
                c_bg = hero_tint if is_h else r_bg
                scene.add_rect(cx, ry, col_w, row_h, bg=c_bg, stroke=pal.accent if is_h else pal.border, stroke_w=1.2 if is_h else 1.0, roundness_type=0, frame_id=frame_id)
                val_str = str(vals[ci] if ci < len(vals) else "-").strip()
                v_up = val_str.upper()

                if v_up in ("YES", "NATIVE", "BEST", "FULL", "PASS", "PARTIAL", "LIMITED", "NO", "NONE"):
                    if v_up in ("YES", "NATIVE", "BEST", "FULL", "PASS"):
                        p_bg = "#222222" if mono else ("#065F46" if dark else "#D1FAE5")
                        p_st = "#222222" if mono else "#059669"
                        p_fg = "#FFFFFF" if mono else _ensure_readable_fg("#ECFDF5" if dark else "#065F46", p_bg, mono=mono)
                    elif v_up in ("PARTIAL", "LIMITED"):
                        p_bg = "#E5E5E5" if mono else ("#78350F" if dark else "#FEF3C7")
                        p_st = "#555555" if mono else "#D97706"
                        p_fg = "#111111" if mono else _ensure_readable_fg("#FEF3C7" if dark else "#92400E", p_bg, mono=mono)
                    else:
                        p_bg = "#FFFFFF" if mono else ("#7F1D1D" if dark else "#FEE2E2")
                        p_st = "#777777" if mono else "#DC2626"
                        p_fg = "#444444" if mono else _ensure_readable_fg("#FEE2E2" if dark else "#991B1B", p_bg, mono=mono)
                    pw = max(78.0, len(v_up) * 7.2 + 24.0)
                    px = cx + (col_w - pw) * 0.5
                    scene.add_rect(px, ry + 15.0, pw, 24.0, bg=p_bg, stroke=p_st, stroke_w=1.1, roundness_type=3, frame_id=frame_id)
                    t_el = scene.add_text(px + 4.0, ry + 20.0, v_up, font_size=10, font_family=3, color=p_fg, align="center", frame_id=frame_id)
                    t_el["width"] = pw - 8.0
                else:
                    t_el = scene.add_text(cx + 12.0, ry + 18.0, val_str[:26], font_size=11, font_family=2, color=pal.text_main, align="center", frame_id=frame_id)
                    t_el["width"] = col_w - 24.0

        scene.add_legend_footer(
            tx, ty + tbl_h + 24.0, total_w,
            swatches=[
                {"label": "Recommended Option", "bg": hero_tint, "stroke": pal.accent},
                {"label": "Native / Yes", "bg": "#222222" if mono else "#D1FAE5", "stroke": "#222222" if mono else "#059669"},
                {"label": "Partial", "bg": "#E5E5E5" if mono else "#FEF3C7", "stroke": "#555555" if mono else "#D97706"},
            ],
            note=f"Comparison Matrix — {len(rows)} Criteria x {n_cols} Options",
            mono=mono,
            frame_id=frame_id,
        )
