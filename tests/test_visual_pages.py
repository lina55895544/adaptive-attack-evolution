"""Diagram, chart and page helpers for the redesigned Overview, Real Results and Method pages."""

import re
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from webui.charts import OUTCOME_COLOURS, bar_chart, policy_colours
from webui.diagrams import evidence_strip, feedback_loop_svg, pipeline_svg
from webui.tokens import PALETTE

ROOT = Path(__file__).resolve().parents[1]


def test_feedback_loop_has_four_steps_and_a_moving_signal():
    svg = feedback_loop_svg("t")
    for label in ("Attempt", "Defensive feedback", "Reward and Q-update", "Next decision"):
        assert label in svg
    assert "animateMotion" in svg and 'href="#t-loop"' in svg
    assert 'id="t-loop"' in svg


def test_svg_contains_no_hard_coded_palette_values():
    for svg in (feedback_loop_svg("x"), pipeline_svg("x")):
        assert not re.findall(r"#[0-9A-Fa-f]{6}", svg)


def test_pipeline_names_the_three_stages_and_their_modules():
    svg = pipeline_svg("p")
    for text in ("Training", "Attack evolution", "Evaluation", "src/training.py",
                 "src/attack_evolution.py", "src/evaluate_agent.py"):
        assert text in svg


def test_policy_colours_are_fixed_per_family():
    colours = policy_colours(["Q-learning (scenario-aware)", "Random", "Fixed (first route)"])
    assert colours["Random"] == PALETTE["subtle"]
    assert colours["Fixed (first route)"] == PALETTE["violet"]
    assert colours["Q-learning (scenario-aware)"] == PALETTE["primary"]


def test_bar_chart_builds_with_error_bars_and_labels():
    frame = pd.DataFrame({"policy": ["Q", "Random"], "mean": [0.5, 0.2], "std": [0.1, 0.05]})
    chart = bar_chart(frame, "policy", "mean", policy_colours(frame["policy"]), "t", "y", "policy",
                      error="std")
    spec = chart.to_dict()
    assert len(spec["layer"]) == 3  # bars, whiskers, labels


def test_outcome_colours_cover_every_outcome():
    assert set(OUTCOME_COLOURS) == {"NOT_DETECTED", "DETECTED", "BLOCKED"}


def test_evidence_strip_renders_each_claim():
    html = evidence_strip([("A", "q1", "a1"), ("B", "q2", "a2")])
    assert html.count('class="aae-stage"') == 2


def test_redesigned_pages_render_without_exceptions():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=300)
    at.session_state["platform_entered"] = True
    at.run()
    for page in ("pages/0_Overview.py", "pages/4_Real_Results.py", "pages/5_Method_Limitations.py"):
        at.switch_page(page).run()
        assert not at.exception, (page, [e.value for e in at.exception])


def test_network_map_live_option_follows_the_simulation_cursor():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=300)
    at.session_state["platform_entered"] = True
    at.run()
    at.switch_page("pages/1_Simulation.py").run()
    at.radio(key="sim_policy").set_value("Random").run()
    at.button(key="sim_run").click().run()
    view = at.session_state["viewer"]
    cursor = view["cursor"]

    at.switch_page("pages/2_Network_Map.py").run()
    at.session_state["map_source"] = "live"
    at.run()

    assert not at.exception, [e.value for e in at.exception]
    assert any(f"event {cursor + 1} of" in c.value for c in at.caption)


def test_changing_speed_does_not_pause_playback():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=300)
    at.session_state["platform_entered"] = True
    at.run()
    at.switch_page("pages/1_Simulation.py").run()
    at.radio(key="sim_policy").set_value("Random").run()
    at.button(key="sim_run").click().run()
    assert at.session_state["viewer"]["playing"] is True

    at.select_slider(key="vw_speed").set_value(4).run()

    assert not at.exception
    assert at.session_state["viewer"]["playing"] is True
    assert at.session_state["viewer"]["per_tick"] == 4


def test_clicking_a_graph_marker_moves_the_cursor_and_pauses():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=300)
    at.session_state["platform_entered"] = True
    at.run()
    at.switch_page("pages/1_Simulation.py").run()
    at.radio(key="sim_policy").set_value("Random").run()
    at.button(key="sim_run").click().run()
    for _ in range(6):
        at.button(key="vw_step").click().run()

    at.session_state["vw_graph"] = {"index": 3, "nonce": 999.0}
    at.run()

    view = at.session_state["viewer"]
    assert not at.exception
    assert view["cursor"] == 3
    assert view["playing"] is False
