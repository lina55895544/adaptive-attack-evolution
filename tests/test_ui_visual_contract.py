import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class TablePlacementAudit(ast.NodeVisitor):
    def __init__(self, path):
        self.path = path
        self.expander_depth = 0
        self.outside = []

    def visit_With(self, node):
        is_expander = any(
            isinstance(item.context_expr, ast.Call)
            and isinstance(item.context_expr.func, ast.Attribute)
            and isinstance(item.context_expr.func.value, ast.Name)
            and item.context_expr.func.value.id == "st"
            and item.context_expr.func.attr == "expander"
            for item in node.items
        )
        self.expander_depth += int(is_expander)
        self.generic_visit(node)
        self.expander_depth -= int(is_expander)

    def visit_Call(self, node):
        func = node.func
        if (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name)
                and func.value.id == "st" and func.attr in ("dataframe", "table")
                and self.expander_depth == 0):
            self.outside.append(node.lineno)
        self.generic_visit(node)


def test_all_streamlit_tables_are_inside_collapsed_advanced_evidence_expanders():
    offenders = []
    for path in sorted((ROOT / "pages").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        audit = TablePlacementAudit(path)
        audit.visit(tree)
        offenders.extend(f"{path.relative_to(ROOT)}:{line}" for line in audit.outside)
    assert offenders == []

    for path in (ROOT / "pages").glob("*.py"):
        source = path.read_text(encoding="utf-8")
        if "st.dataframe(" in source or "st.table(" in source:
            assert "Advanced Evidence" in source


def test_ui_component_markup_contains_no_html_data_tables_and_has_swimlanes():
    for path in (ROOT / "webui").rglob("*.html"):
        assert "<table" not in path.read_text(encoding="utf-8").lower()
    timeline = (ROOT / "webui" / "components" / "timeline" / "index.html").read_text(encoding="utf-8")
    assert ".lane{" in timeline and ".axis-row" in timeline
    assert "grid-template-columns:minmax(172px,23%) minmax(0,1fr)" in timeline
    assert "Decision mode" in timeline and "Event sequence" in timeline
    assert "Attempt not recorded" not in timeline
    assert "Q update" in timeline and "Verified strategy change" in timeline
    assert "aria-current" in timeline and "syncScroll" in timeline
    assert "meta-attempt" in timeline and "meta-outcome" in timeline and "meta-reward" in timeline
    assert "data-action=\"reset\"" in timeline
    assert "group-label" not in timeline
    assert "class=\"badge-q\"" in timeline
    assert "block?'blocked':''" in timeline


def test_timeline_markers_have_explicit_dark_theme_contrast_and_schema_guard():
    timeline = (ROOT / "webui" / "components" / "timeline" / "index.html").read_text(encoding="utf-8")
    for selector in (".kind-start .primary", ".kind-move .primary",
                     ".kind-detected .primary", ".kind-blocked .primary",
                     ".kind-success .primary", ".kind-stop .primary"):
        assert selector in timeline
    for fallback in ("#22D3EE", "#FBBF24", "#FB7185", "#34D399", "#4B5563"):
        assert fallback in timeline
    assert "a.schema_version!==2" in timeline


def test_simulation_and_attack_replay_share_the_evidence_inspector():
    viewer = (ROOT / "webui" / "viewer.py").read_text(encoding="utf-8")
    analysis = (ROOT / "pages" / "3_Timeline_Analysis.py").read_text(encoding="utf-8")
    inspector = (ROOT / "webui" / "replay_inspector.py").read_text(encoding="utf-8")
    assert "render_decision_inspector(events, event, analysis)" in viewer
    assert "render_decision_inspector(events, selected, analyse_strategy(events))" in analysis
    for text in ("ATTACK ACTION", "DEFENSE RESPONSE", "ATTACKER POSITION",
                 "LEARNING FEEDBACK", "NEXT DECISION", "No recorded Q update"):
        assert text in inspector


def test_results_share_cards_have_no_directional_delta_indicator():
    source = (ROOT / "pages" / "4_Real_Results.py").read_text(encoding="utf-8")
    assert "delta_color" not in source
    assert "rate_percent:.1f}%\", delta" not in source
    assert "all recorded transitions in this run" in source


def test_replay_uses_distinct_canonical_and_widget_selection_state():
    source = (ROOT / "pages" / "3_Timeline_Analysis.py").read_text(encoding="utf-8")
    assert "tl_replay_state::" in source
    assert "tl_scrubber::" in source
    assert "key=event_key" not in source
    assert "st.session_state[event_key]" not in source
    assert "on_change=_scrubber_changed" in source
    assert "resolve_selection(events" in source
