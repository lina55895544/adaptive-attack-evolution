
import time
 
import streamlit as st
import streamlit.components.v1 as components
 
st.set_page_config(
    page_title="Adaptive Attack Evolution",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)
 
# ───────────────────────── Constants ─────────────────────────
CY, RD, AM, GR = "#70d5f0", "#ff5c58", "#ffba45", "#75d9ac"
IDLE = "#667da8"
 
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
        "detail": "The agent observes the simulated outcome and records the failure.",
        "why": "Feedback from the block is what the agent learns from.",
        "log": "Outcome recorded: route A marked as unreliable.",
        "color": CY,
    },
    {
        "name": "STRATEGY EVOLVES",
        "short": "Strategy evolves",
        "detail": "Illustrative adaptation stage; real learning is not connected yet.",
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
N = len(STAGES)
 
# Edge geometry (viewBox 800 x 400)
EDGES = {
    "e1": "M120 200 H160",
    "e2": "M260 200 H300",
    "e3": "M400 200 C435 200 435 118 470 118",
    "e4": "M400 200 C435 200 435 282 470 282",
    "e5": "M570 118 C610 118 610 200 650 200",
    "e6": "M570 282 C610 282 610 200 650 200",
}
 
# stage -> {edge: color}
ACTIVE = {
    0: {"e1": CY, "e2": CY, "e3": CY, "e5": CY},
    1: {"e1": RD, "e2": RD, "e3": RD, "e5": RD},
    2: {"e1": RD, "e2": RD, "e3": RD, "e5": RD},
    3: {"e1": RD, "e2": RD, "e3": RD, "e5": RD},
    4: {"e1": AM, "e2": AM, "e4": AM},
    5: {"e1": CY, "e2": CY, "e4": CY, "e6": CY},
}
DIMMED = {2, 3}          # failed route fades while the agent thinks
ANIMATED = {0, 4, 5}     # flowing dashes only while a route is "live"
 
# stage -> {node: border color}
NODE_COLORS = {
    0: {"agent": CY, "internet": CY, "web": CY, "internal": CY},
    1: {"internal": RD},
    2: {"internal": RD},
    3: {"web": AM},
    4: {"alt": AM, "web": AM},
    5: {"alt": CY, "db": CY, "web": CY},
}
 
# ───────────────────────── State ─────────────────────────
ss = st.session_state
ss.setdefault("stage", 0)
ss.setdefault("playing", False)
stage = ss.stage
 
# ───────────────────────── Styling ─────────────────────────
st.markdown(
    """
<style>
.stApp {
    background: radial-gradient(ellipse at 50% 0%, #182440 0%, transparent 60%), #080d1b;
    color: #e5edff;
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1500px; padding: 1.2rem 1.6rem 2rem; }
h1,h2,h3,p,label { color: #e5edff; }
footer { visibility: hidden; }
hr { border-color: #293854; }
 
.eyebrow { color:#71d9f3; font-size:11px; letter-spacing:3px; font-weight:800; }
.hero { color:#ffc75b; font-size:clamp(28px,3.6vw,46px); font-weight:900;
        letter-spacing:1px; text-shadow:0 0 20px #ffb52d55; line-height:1.15; margin:6px 0; }
.subtitle { color:#9db0d2; font-size:13px; }
.status { color:#75e0b0; border:1px solid #286a54; background:#15372f;
          padding:5px 12px; border-radius:20px; font-size:11px; font-weight:800; }
 
.card { background:linear-gradient(145deg,#19243b,#10192c); border:1px solid #344565;
        border-radius:16px; padding:16px 18px; }
.card-title { font-size:15px; font-weight:800; margin-bottom:10px; color:#edf3ff; }
.muted { color:#93a8cb; font-size:12px; line-height:1.6; }
 
.stepper { display:flex; gap:8px; margin:6px 0 4px; }
.step { flex:1; border-radius:12px; padding:10px 10px 9px; background:#111a2b;
        border:1px solid #2b3b59; transition:all .2s; }
.step .n { font-size:10px; font-weight:900; letter-spacing:1px; }
.step .t { font-size:11px; font-weight:700; color:#cdd9f0; margin-top:4px; }
.step.done { border-color:#286a54; background:#122a28; }
.step.done .n { color:#75e0b0; }
.step.cur { background:#202b42; box-shadow:0 0 18px -4px var(--c); border-color:var(--c); }
.step.cur .n { color:var(--c); }
.step.todo .n { color:#5d7098; }
.step.todo .t { color:#6f82a8; }
 
.log { max-height:250px; overflow:auto; font-family:ui-monospace,Menlo,Consolas,monospace; }
.log-row { display:flex; gap:10px; padding:7px 0; border-bottom:1px dashed #263652;
           font-size:12px; color:#c6d3ee; }
.log-row:first-child { color:#fff; }
.log-row .tm { color:#5f7aa8; min-width:44px; }
.dot { width:8px; height:8px; border-radius:50%; margin-top:5px; flex:none; }
 
div.stButton > button { border-radius:10px; min-height:44px; background:#1b2942; color:#edf3ff;
    border:1px solid #435b82; font-weight:750; }
div.stButton > button:hover { border-color:#8b7cff; color:#fff; background:#273657; }
div.stButton > button:disabled { opacity:.4; }
div[data-testid="stMetric"] { background:#121d31; border:1px solid #2b3b59;
    border-radius:12px; padding:12px; }
div[data-testid="stMetricLabel"] { color:#9fb3d8; }
div[data-testid="stMetricValue"] { color:#eef3ff; }
</style>
""",
    unsafe_allow_html=True,
)
 
# ───────────────────────── Header ─────────────────────────
left, right = st.columns([3, 1])
with left:
    st.markdown('<div class="eyebrow">ADAPTIVE ATTACK EVOLUTION</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero">THE ATTACK EVOLVES</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">AI-DRIVEN CYBER ATTACK SIMULATION · ISOLATED PROTOTYPE</div>',
        unsafe_allow_html=True,
    )
with right:
    st.markdown(
        '<div style="text-align:right;padding-top:18px"><span class="status">● DEMO MODE</span>'
        '<div class="muted" style="margin-top:8px">Illustrative events · No real systems</div></div>',
        unsafe_allow_html=True,
    )
 
st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
 
# ───────────────────────── Stepper ─────────────────────────
steps_html = ""
for i, s in enumerate(STAGES):
    cls = "cur" if i == stage else ("done" if i < stage else "todo")
    steps_html += (
        f'<div class="step {cls}" style="--c:{s["color"]}">'
        f'<div class="n">{"✓ " if i < stage else ""}STEP {i + 1:02}</div>'
        f'<div class="t">{s["short"]}</div></div>'
    )
st.markdown(f'<div class="stepper">{steps_html}</div>', unsafe_allow_html=True)
 
# ───────────────────────── Network SVG ─────────────────────────
active = ACTIVE[stage]
opacity = 0.35 if stage in DIMMED else 1
animate = stage in ANIMATED
node_col = NODE_COLORS.get(stage, {})
 
 
def node(key, x, y, w, h, title, sub=None, default=IDLE):
    col = node_col.get(key, default)
    cx = x + w / 2
    lit = key in node_col
    fill = "#26304c" if lit else "#202d48"
    cls = "pulse" if (key == "web" and stage == 3) else ""
    ty = y + h / 2 + (4 if not sub else -2)
    glow = 'filter="url(#glow)"' if lit else ""
    out = (
        f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" '
        f'fill="{fill}" stroke="{col}" stroke-width="{2.2 if lit else 1.6}" '
        f'{glow}/>'
        f'<text x="{cx}" y="{ty}" font-size="12" font-weight="700" fill="#edf3ff">{title}</text>'
    )
    if sub:
        out += f'<text x="{cx}" y="{y + h / 2 + 14}" font-size="8.5" fill="{col}" letter-spacing=".6">{sub}</text>'
    return out
 
 
base_edges = "".join(f'<path d="{d}"/>' for d in EDGES.values())
overlay = ""
for eid, col in active.items():
    overlay += (
        f'<path class="{"flow" if animate else ""}" d="{EDGES[eid]}" stroke="{col}" '
        f'stroke-width="4" fill="none" stroke-linecap="round" '
        f'stroke-dasharray="{"9 7" if animate else "0"}" opacity="{opacity}" filter="url(#glow)"/>'
    )
 
# Block marker (only from stage 2 onward; fades once the agent re-routes)
block = ""
if stage >= 1:
    bo = 1 if stage <= 3 else 0.35
    block = (
        f'<g opacity="{bo}" class="{"pop" if stage == 1 else ""}">'
        '<circle cx="610" cy="159" r="14" fill="#3a202c" stroke="#ff5c58" stroke-width="2"/>'
        '<path d="M603 152 L617 166 M617 152 L603 166" stroke="#ff7774" stroke-width="2.6" stroke-linecap="round"/>'
        '<text x="610" y="136" text-anchor="middle" font-size="9" font-weight="700" fill="#ff7774">BLOCKED</text>'
        "</g>"
    )
 
s = STAGES[stage]
svg = f"""
<style>
 body {{ margin:0; background:transparent; font-family:Arial,sans-serif; }}
 .flow {{ animation: dash 0.9s linear infinite; }}
 @keyframes dash {{ to {{ stroke-dashoffset:-32; }} }}
 .pulse {{ animation: pulse 1.2s ease-in-out infinite; }}
 @keyframes pulse {{ 50% {{ stroke-width:4.5; opacity:.75; }} }}
 .pop {{ animation: pop .45s ease-out; transform-origin:610px 159px; }}
 @keyframes pop {{ from {{ transform:scale(.2); opacity:0; }} to {{ transform:scale(1); opacity:1; }} }}
</style>
<div style="background:linear-gradient(145deg,#1b263d,#10182b);border:1px solid #3b4c6d;
border-radius:18px;padding:12px 14px 8px;">
 <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;padding:4px 8px 8px">
  <div style="font-size:17px;font-weight:800;color:#edf3ff">⌘ Network Topology
   <span style="font-size:11px;font-weight:700;color:{s['color']};margin-left:10px">
   STAGE {stage + 1}/{N} · {s['short'].upper()}</span></div>
  <div style="font-size:11px;color:#a8b9d7">
   <span style="color:{CY}">● ACTIVE</span> &nbsp;
   <span style="color:{RD}">● BLOCKED</span> &nbsp;
   <span style="color:{AM}">● ADAPTATION</span></div>
 </div>
 <svg viewBox="0 0 800 380" width="100%" xmlns="http://www.w3.org/2000/svg" role="img"
  aria-label="Illustrative six-node network topology">
  <defs>
   <pattern id="grid" width="25" height="25" patternUnits="userSpaceOnUse">
    <path d="M25 0H0V25" fill="none" stroke="#344565" stroke-width=".65" opacity=".45"/></pattern>
   <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur stdDeviation="3.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
   <marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
    <path d="M0,0 L0,6 L6,3 z" fill="#8198c4"/></marker>
  </defs>
  <rect width="800" height="380" rx="12" fill="url(#grid)"/>
  <g stroke="#435779" stroke-width="2.4" fill="none" marker-end="url(#arrow)">{base_edges}</g>
  {overlay}
  <g font-family="Arial,sans-serif" text-anchor="middle">
   {node("agent", 20, 172, 100, 56, "AI AGENT", "SIMULATED", default=CY)}
   {node("internet", 160, 172, 100, 56, "INTERNET")}
   {node("web", 300, 172, 100, 56, "WEB SERVER")}
   {node("internal", 470, 90, 100, 56, "INTERNAL", "SERVER")}
   {node("alt", 470, 254, 100, 56, "ALTERNATE", "SERVER")}
   {node("db", 650, 172, 100, 56, "DATABASE", "TARGET ASSET", default=CY)}
  </g>
  {block}
  <text x="20" y="362" font-family="Arial" font-size="9" fill="{GR}" letter-spacing="1">
   ISOLATED SIMULATION ENVIRONMENT</text>
  <text x="780" y="362" text-anchor="end" font-family="Arial" font-size="9" fill="#6f82a8">
   ROUTE A: via Internal · ROUTE B: via Alternate</text>
 </svg>
</div>
"""
 
net_col, side_col = st.columns([2.3, 1], gap="large")
 
with net_col:
    components.html(svg, height=480, scrolling=False)
 
with side_col:
    st.markdown(
        f"""
<div class="card" style="border-color:{s['color']}66;margin-bottom:14px">
 <div class="eyebrow" style="color:{s['color']}">STAGE {stage + 1} · {s['name']}</div>
 <div style="font-size:14px;color:#edf3ff;margin:8px 0 10px;line-height:1.5">{s['detail']}</div>
 <div class="muted"><b style="color:#cdd9f0">Why it matters:</b> {s['why']}</div>
</div>
""",
        unsafe_allow_html=True,
    )
 
    rows = ""
    for i in range(stage, -1, -1):
        rows += (
            f'<div class="log-row"><span class="tm">T+{i:02}</span>'
            f'<span class="dot" style="background:{STAGES[i]["color"]}"></span>'
            f'<span>{STAGES[i]["log"]}</span></div>'
        )
    st.markdown(
        f'<div class="card"><div class="card-title">◷ Event Log</div><div class="log">{rows}</div></div>',
        unsafe_allow_html=True,
    )
 
# ───────────────────────── Controls ─────────────────────────
st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
 
with c1:
    if st.button("← Previous", use_container_width=True, disabled=(stage == 0)):
        ss.playing = False
        ss.stage -= 1
        st.rerun()
 
with c2:
    play_label = "⏸ Pause" if ss.playing else "▶ Auto-play"
    if st.button(play_label, use_container_width=True):
        if ss.playing:
            ss.playing = False
        else:
            if stage == N - 1:
                ss.stage = 0
            ss.playing = True
        st.rerun()
 
with c3:
    if st.button("Next Stage →", type="primary", use_container_width=True, disabled=(stage == N - 1)):
        ss.playing = False
        ss.stage += 1
        st.rerun()
 
with c4:
    if st.button("↻ Reset", use_container_width=True):
        ss.stage = 0
        ss.playing = False
        st.rerun()
 
# ───────────────────────── Metrics ─────────────────────────
st.markdown("---")
route = "—" if stage == 0 and False else ("A" if stage <= 3 else "B")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Active Route", f"Route {route}")
m2.metric("Blocked Links", "0" if stage == 0 else "1")
m3.metric("Adaptations", "0" if stage < 3 else "1")
m4.metric("Real Agent / Defense", "Not connected")
 
st.markdown(
    '<div style="color:#8499bd;font-size:11px;text-align:center;padding:14px">'
    "ADAPTIVE ATTACK EVOLUTION · UI PROTOTYPE · Highlighted routes and events are "
    "illustrative, not live simulation results.</div>",
    unsafe_allow_html=True,
)
 
# ───────────────────────── Auto-play loop ─────────────────────────
if ss.playing:
    if ss.stage < N - 1:
        time.sleep(1.8)
        ss.stage += 1
        st.rerun()
    else:
        ss.playing = False
 