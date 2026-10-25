"""Illustrative six-stage walkthrough (ported from the team's original demo).

Every stage here is a hand-written narrative. Nothing on this view is produced
by the simulation or the agent. It is kept as a teaching aid and is labelled
ILLUSTRATIVE wherever it appears.
"""

import streamlit as st

from webui.theme import show_badge


CY, RD, AM, GR = "#38BDF8", "#FB7185", "#FBBF24", "#34D399"
IDLE = "#6B7280"

STAGES = [
    {
        "name": "INITIAL STRATEGY",
        "short": "Initial path",
        "detail": "The agent evaluates a candidate route toward the target database.",
        "why": "Every simulation starts with the most direct route.",
        "log": "Candidate route A evaluated: Web Server → Internal Server → Database.",
        "color": CY,
    },
    {
        "name": "DEFENSE RESPONSE",
        "short": "Defense response",
        "detail": "Illustrative event: a defensive control blocks the link to the database.",
        "why": "Defenders interrupt the route; this is the trigger for adaptation.",
        "log": "Control blocked the Internal Server → Database link.",
        "color": RD,
    },
    {
        "name": "AI OBSERVES",
        "short": "Observe outcome",
        "detail": "The agent observes the outcome and records the failure.",
        "why": "Feedback from the block is what the agent learns from.",
        "log": "Outcome recorded: route A marked as unreliable.",
        "color": CY,
    },
    {
        "name": "STRATEGY EVOLVES",
        "short": "Strategy evolves",
        "detail": "Illustrative adaptation stage. The measured version is on the Real Results page.",
        "why": "The agent re-plans from the last point it still controls.",
        "log": "Re-planning from Web Server: alternatives scored.",
        "color": AM,
    },
    {
        "name": "NEW STRATEGY",
        "short": "Alternative route",
        "detail": "An alternative route through the Alternate Server is highlighted.",
        "why": "A different path avoids the control that blocked route A.",
        "log": "Route B selected: Web Server → Alternate Server.",
        "color": AM,
    },
    {
        "name": "NEW ATTACK PATH",
        "short": "Route preview",
        "detail": "The preview reaches the target node. This is not a real attack.",
        "why": "Shows why static, single-path defenses are not enough.",
        "log": "Route B preview reaches Database (simulated).",
        "color": CY,
    },
]

EDGES = {
    "e1": "M120 200 H160",
    "e2": "M260 200 H300",
    "e3": "M400 200 C435 200 435 118 470 118",
    "e4": "M400 200 C435 200 435 282 470 282",
    "e5": "M570 118 C610 118 610 200 650 200",
    "e6": "M570 282 C610 282 610 200 650 200",
}

ACTIVE = {
    0: {"e1": CY, "e2": CY, "e3": CY, "e5": CY},
    1: {"e1": RD, "e2": RD, "e3": RD, "e5": RD},
    2: {"e1": RD, "e2": RD, "e3": RD, "e5": RD},
    3: {"e1": RD, "e2": RD, "e3": RD, "e5": RD},
    4: {"e1": AM, "e2": AM, "e4": AM},
    5: {"e1": CY, "e2": CY, "e4": CY, "e6": CY},
}
NODE_COLORS = {
    0: {"agent": CY, "internet": CY, "web": CY, "internal": CY},
    1: {"internal": RD},
    2: {"internal": RD},
    3: {"web": AM},
    4: {"alt": AM, "web": AM},
    5: {"alt": CY, "db": CY, "web": CY},
}


def _node(col_map, key, x, y, w, h, title, sub=None, default=IDLE):
    colour = col_map.get(key, default)
    lit = key in col_map
    cx = x + w / 2
    ty = y + h / 2 + (4 if not sub else -2)
    sub_svg = (
        f'<text x="{cx}" y="{y + h / 2 + 14}" font-size="8.5" fill="{colour}">{sub}</text>'
        if sub else ""
    )
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#1B2230" '
        f'stroke="{colour}" stroke-width="{2.2 if lit else 1.6}"/>'
        f'<text x="{cx}" y="{ty}" font-size="12" font-weight="700" fill="#F3F4F6">{title}</text>'
        f"{sub_svg}"
    )


def _stage_svg(stage):
    active = ACTIVE[stage]
    colours = NODE_COLORS.get(stage, {})
    base = "".join(f'<path d="{d}" stroke="#3A4457" stroke-width="2.4" fill="none"/>' for d in EDGES.values())
    overlay = "".join(
        f'<path d="{EDGES[e]}" stroke="{c}" stroke-width="4" fill="none" stroke-linecap="round"/>'
        for e, c in active.items()
    )
    nodes = (
        _node(colours, "agent", 20, 172, 100, 56, "AI AGENT", "SIMULATED", default=CY)
        + _node(colours, "internet", 160, 172, 100, 56, "INTERNET")
        + _node(colours, "web", 300, 172, 100, 56, "WEB SERVER")
        + _node(colours, "internal", 470, 90, 100, 56, "INTERNAL", "SERVER")
        + _node(colours, "alt", 470, 254, 100, 56, "ALTERNATE", "SERVER")
        + _node(colours, "db", 650, 172, 100, 56, "DATABASE", "TARGET ASSET", default=CY)
    )
    block = ""
    if stage >= 1:
        block = (
            '<g opacity="0.9"><circle cx="610" cy="159" r="14" fill="#2A1A22" stroke="#FB7185" stroke-width="2"/>'
            '<text x="610" y="136" text-anchor="middle" font-size="9" font-weight="700" fill="#FB7185">BLOCKED</text></g>'
        )
    return (
        '<svg viewBox="0 0 800 330" width="100%" role="img" '
        'aria-label="Illustrative six-node topology">'
        f"<g>{base}</g>{overlay}{nodes}{block}"
        '<text x="20" y="318" font-size="9" fill="#34D399">ILLUSTRATIVE · NOT A RUN</text></svg>'
    )


def render_walkthrough():
    show_badge("ILLUSTRATIVE", "Use the Live Episode tab to see what the engine did.")

    if "walk_stage" not in st.session_state:
        st.session_state.walk_stage = 0

    stage = st.session_state.walk_stage
    current = STAGES[stage]

    cols = st.columns(len(STAGES))
    for index, (col, item) in enumerate(zip(cols, STAGES)):
        label = f"{index + 1}. {item['short']}"
        if col.button(label, key=f"walk_{index}", width="stretch",
                      type="primary" if index == stage else "secondary"):
            st.session_state.walk_stage = index
            st.rerun()

    left, right = st.columns([2.3, 1])
    with left:
        st.iframe(
            '<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:transparent;}</style></head><body>'
            '<div style="background:#141821;border:1px solid #293244;border-radius:14px;padding:8px;'
            'font-family:Inter,Segoe UI,system-ui,sans-serif">'
            f"{_stage_svg(stage)}</div></body></html>",
            height=380,
        )
    with right:
        st.markdown(f"**{current['name']}**")
        st.write(current["detail"])
        st.caption(current["why"])
        st.code(current["log"], language=None)

    cols = st.columns(2)
    if cols[0].button("Previous", disabled=stage == 0, key="walk_prev"):
        st.session_state.walk_stage = stage - 1
        st.rerun()
    if cols[1].button("Next", disabled=stage == len(STAGES) - 1, key="walk_next"):
        st.session_state.walk_stage = stage + 1
        st.rerun()
