"""Overview: what the platform does, what is running now, and what was recorded."""

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from webui import data, theme, viewer  # noqa: E402
from webui.diagrams import feedback_loop_svg  # noqa: E402
from webui.runs import summarize  # noqa: E402
from webui.sources import load_source, source_options  # noqa: E402

theme.inject_theme()
theme.hero(
    "OVERVIEW",
    "An attacker learns routes. Defenses answer. The loop repeats.",
    "Adaptive Attack Evolution is an isolated simulation. A Q-learning agent tries to reach a "
    "database through a network guarded by probabilistic sensors. Every attempt is recorded, and "
    "every recorded reward can change the values behind the next choice.",
)

# ───────────── loop and current state ─────────────

st.markdown(
    '<div class="aae-panel aae-loop-panel">' + feedback_loop_svg("overview")
    + '<div class="aae-caption">Conceptual loop. It describes the method and is not a recorded run.</div></div>',
    unsafe_allow_html=True,
)

left, right = st.columns([1, 1], gap="large")
with right:
    view = viewer._view()
    st.markdown('<div class="aae-eyebrow">RIGHT NOW</div>', unsafe_allow_html=True)
    if view is None:
        theme.show_badge("LIVE ENGINE", "Nothing runs until you start it.")
        st.markdown(
            '<div class="aae-empty"><h4>No run in this session</h4>'
            "<p>Start a simulation to watch the engine produce attempts one event at a time, "
            "or replay a saved run.</p></div>",
            unsafe_allow_html=True,
        )
    else:
        theme.show_badge("LIVE ENGINE", "The state of the run on the Simulation page.")
        pairs = [
            ("Status", viewer.run_status(view).capitalize()),
            ("Run", view["label"]),
            ("Events computed", str(len(view["events"]))),
            ("Scenario", str(view["config"].get("scenario", "not recorded"))),
            ("Policy", str(view["config"].get("policy", "not recorded"))),
        ]
        theme.kv_grid(pairs)
    b1, b2 = st.columns(2)
    with b1:
        st.page_link("pages/1_Simulation.py", label="Start a simulation", width="stretch")
    with b2:
        st.page_link("pages/4_Real_Results.py", label="Inspect recorded results", width="stretch")

with left:
    theme.section("recorded", "ON RECORD", "What the saved experiments show")
    options = source_options()
    if not options:
        theme.empty_state(
            "No recorded experiment yet",
            "Run the experiments to create saved attempt logs.",
            "python -m src.run_experiments --seeds 42",
        )
    else:
        option = options[0]
        loaded = load_source(option)
        summary = summarize(loaded["events"])
        attempts = summary["attempts"]
        reached = summary["reached_database"]
        blocked = summary["blocked_attempts"]
        theme.show_badge(loaded["badge"], f"Source: {option['label']}. Read it on Real Results.")
        st.markdown(
            f'<div class="aae-figures">'
            f'<div><span class="aae-big">{reached}</span><span class="aae-of"> of {attempts}</span>'
            f'<div class="aae-cap">attempts reached the database</div></div>'
            f'<div><span class="aae-big">{blocked}</span>'
            f'<div class="aae-cap">attempts ended by a block</div></div>'
            f'<div><span class="aae-big">{summary["decisions"]}</span>'
            f'<div class="aae-cap">recorded transitions</div></div>'
            "</div>",
            unsafe_allow_html=True,
        )
        theme.note(
            "These are counts from one saved source, not a claim about other scenarios or seeds. "
            "The Method page explains which results can and cannot be generalised.",
            "amber",
        )

seeds = data.discover_seed_dirs(data.DEFAULT_RESULTS_DIR)
if seeds:
    st.caption(
        "Saved experiment seeds: " + ", ".join(str(seed) for seed, _ in seeds)
        + ". Batch results, shown separately from live runs."
    )

theme.footer()
