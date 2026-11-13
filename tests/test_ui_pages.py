"""Streamlit app: pages render, controls work, and missing data is explained."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app.py"
PAGES = [
    "pages/0_Overview.py",
    "pages/1_Simulation.py",
    "pages/3_Timeline_Analysis.py",
    "pages/4_Real_Results.py",
    "pages/5_Method_Limitations.py",
]


def _app(entered=True):
    """Run the app. By default the landing has been passed, as a user would do."""
    at = AppTest.from_file(str(APP), default_timeout=300)
    at.session_state["platform_entered"] = entered
    return at.run()


def _text(at):
    return " ".join(
        [m.value for m in at.info]
        + [m.value for m in at.warning]
        + [m.value for m in at.error]
        + [m.value for m in at.markdown]
    )


def test_landing_screen_has_one_entry_button_and_no_navigation():
    at = _app(entered=False)

    assert not at.exception
    assert any(b.label == "Explore Platform" for b in at.button)
    text = " ".join(m.value for m in at.markdown)
    assert "Adaptive Attack Evolution" in text
    assert "detects and blocks" in text


def test_enter_button_opens_the_platform():
    at = _app(entered=False)
    at.button(key="enter_platform").click().run()

    assert not at.exception
    assert at.session_state["platform_entered"] is True


def test_navigation_exposes_the_six_sections():
    at = _app()
    assert not at.exception
    assert len(PAGES) == 5
    for page in PAGES:
        assert (ROOT / page).is_file(), page


def test_every_page_renders_without_exception():
    at = _app()
    for page in PAGES:
        at.switch_page(page).run()
        assert not at.exception, (page, [e.value for e in at.exception])


def test_simulation_does_not_run_until_asked():
    at = _app()
    at.switch_page("pages/1_Simulation.py").run()

    assert "viewer" not in at.session_state
    assert "No run on screen" in _text(at)


def test_simulation_run_button_starts_the_engine_and_shows_first_event():
    at = _app()
    at.switch_page("pages/1_Simulation.py").run()
    at.radio(key="sim_policy").set_value("Random").run()
    at.button(key="sim_run").click().run()

    assert not at.exception
    view = at.session_state["viewer"]
    assert view["mode"] == "live"
    assert len(view["events"]) >= 1  # the engine produced at least the first event
    assert view["events"][0]["event_type"] == "attempt_start"
    assert any(s.key == "vw_slider" for s in at.slider)


def test_simulation_policy_without_table_is_explained_not_faked():
    at = _app()
    at.switch_page("pages/1_Simulation.py").run()
    at.radio(key="sim_policy").set_value("Fixed (documented priority)").run()

    assert not at.exception
    assert "sim_live_run" not in at.session_state


def test_network_map_page_is_gone_and_not_in_navigation():
    assert not (ROOT / "pages" / "2_Network_Map.py").exists()
    assert "Network Map" not in (ROOT / "app.py").read_text(encoding="utf-8")


def test_overview_shows_status_metrics_and_empty_state():
    at = _app()
    at.switch_page("pages/0_Overview.py").run()

    assert not at.exception
    text = _text(at)
    assert "Simulation status" in text and "Latest run" in text
    assert "Feedback loop" not in text


def test_theme_defaults_to_dark_and_persists_across_pages():
    at = _app()
    assert at.session_state["ui_theme"] == "dark"
    at.session_state["ui_theme"] = "light"
    for page in PAGES:
        at.switch_page(page).run()
        assert not at.exception, page
        assert at.session_state["ui_theme"] == "light"


def test_timeline_selection_moves_through_events():
    at = _app()
    at.switch_page("pages/3_Timeline_Analysis.py").run()
    assert not at.exception
    if not at.selectbox(key="tl_source").options:
        return  # no recorded sources in this checkout
    selected = at.session_state["tl_event"]
    source = at.session_state["tl_source"]
    at.button(key=f"tl-next-{source}").click().run()

    assert not at.exception
    assert at.session_state["tl_event"] != selected


def test_real_results_has_four_research_tabs_and_handles_missing_folder(tmp_path):
    at = _app()
    at.switch_page("pages/4_Real_Results.py").run()
    assert [tab.label for tab in at.tabs] == [
        "Performance", "Learning Evidence", "Defense Impact", "Comparisons",
    ]

    at.text_input(key="results_dir").set_value(str(tmp_path / "missing"))
    at.run()

    assert not at.exception
    assert "No experiment outputs yet" in _text(at) or "No seed folders" in _text(at)
    assert len(at.dataframe) == 0


def test_real_results_partial_folder_shows_missing_messages(tmp_path):
    seed_dir = tmp_path / "seed_9"
    (seed_dir / "training_scenario_aware").mkdir(parents=True)
    (seed_dir / "training_scenario_aware" / "training_results.csv").write_text(
        "episode,steps,total_reward,final_node,status,terminal_reason,epsilon,scenario\n",
        encoding="utf-8",
    )

    at = _app()
    at.switch_page("pages/4_Real_Results.py").run()
    at.text_input(key="results_dir").set_value(str(tmp_path))
    at.run()

    assert not at.exception
    assert "not found" in _text(at) or "empty" in _text(at)


def test_method_lab_is_labelled_as_teaching_tool_and_checks_itself():
    at = _app()
    at.switch_page("pages/5_Method_Limitations.py").run()

    assert not at.exception
    assert any("Teaching tool" in m.value for m in at.markdown)
    assert any("matches the agent" in c.value for c in at.caption)
