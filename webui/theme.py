"""Visual identity and reusable components for the Streamlit platform.

Colours and shape values come from ``webui.tokens``; nothing here hard-codes a
palette value. The interface uses no emoji and no symbol icons. Typography is one
family (Inter), with monospace for numbers and node identifiers.
"""

import html
import json
from pathlib import Path

import streamlit as st

from webui.tokens import PALETTE, RADIUS, SHADOW

BADGES = {
    "LIVE ENGINE": ("secondary", "Computed now by the simulation engine. Not saved unless you save it."),
    "RECORDED RUN": ("secondary", "Replayed from the events file of a saved run."),
    "HISTORICAL RESULTS": ("success", "Loaded from a saved experiment output file."),
    "REAL DATA": ("success", "Loaded from a saved experiment output file."),
    "ILLUSTRATIVE": ("warning", "Hand-written example. Not an experiment result."),
    "CONCEPTUAL": ("muted", "Explains the method. Not connected to any run."),
}

def _root_variables():
    names = {
        "bg": "bg", "card": "card", "elevated": "elevated", "input": "input",
        "sidebar": "sidebar", "border": "border", "border-strong": "border_strong",
        "text": "text", "muted": "muted", "subtle": "subtle",
        "primary": "primary", "primary-hover": "primary_hover", "primary-soft": "primary_soft",
        "secondary": "secondary", "secondary-soft": "secondary_soft",
        "violet": "violet", "violet-soft": "violet_soft",
        "magenta": "magenta", "magenta-soft": "magenta_soft",
        "success": "success", "success-soft": "success_soft",
        "warning": "warning", "warning-soft": "warning_soft",
        "error": "error", "error-soft": "error_soft",
        "inactive": "inactive", "grid": "grid",
    }
    body = ";".join(f"--{css}:{PALETTE[key]}" for css, key in names.items())
    return (
        f":root{{{body};--shadow:{SHADOW};--radius-card:{RADIUS['card']};"
        f"--radius-control:{RADIUS['control']}}}"
    )


_CSS = """
html,body,[class*="st-"],p,li,label,span,div,button,input,textarea{
  font-family:Inter,"Segoe UI",system-ui,-apple-system,sans-serif;
}
code,pre,.mono{font-family:"JetBrains Mono",Consolas,monospace !important;}
[data-testid="stApp"]{background:var(--bg);color:var(--text);}
[data-testid="stHeader"]{background:linear-gradient(var(--bg) 60%,rgba(7,10,18,0));}
[data-testid="stAppDeployButton"]{display:none !important;}
[data-testid="stMain"],[data-testid="stAppViewContainer"]{overflow-x:hidden;}
.block-container{max-width:1240px;padding-top:1.5rem;padding-bottom:3rem;}
p,li{color:var(--text);line-height:1.6;}
[data-testid="stMarkdownContainer"] h1,[data-testid="stMarkdownContainer"] h2,[data-testid="stMarkdownContainer"] h3{color:var(--text);letter-spacing:-.01em;font-weight:650;}
[data-testid="stMarkdownContainer"] h1{font-size:1.55rem;line-height:1.25;margin:.2rem 0 .35rem;}
[data-testid="stMarkdownContainer"] h2{font-size:1.1rem;line-height:1.3;margin:.6rem 0 .3rem;}
[data-testid="stMarkdownContainer"] h3{font-size:.98rem;}
hr{border-color:var(--border) !important;}
img,svg,table{max-width:100%;}

/* Sidebar: compact, left-aligned, no truncated or overflowing labels */
[data-testid="stSidebar"]{background:var(--sidebar);border-right:1px solid var(--border);}
[data-testid="stSidebar"][aria-expanded="false"]{visibility:hidden;}
[data-testid="stSidebar"]{width:264px !important;}
[data-testid="stSidebar"] > div:first-child{width:100%;}
[data-testid="stSidebarNav"]{padding-top:.5rem;}
[data-testid="stSidebarNavLink"],[data-testid="stSidebarNav"] a{
  border-radius:8px;padding:.45rem .75rem;margin:2px .5rem;color:var(--muted) !important;
  font-size:.92rem;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  transition:background var(--motion-duration,150ms) ease,color 150ms ease;border-left:2px solid transparent;
}
[data-testid="stSidebarNavLink"]:hover,[data-testid="stSidebarNav"] a:hover{background:var(--elevated);color:var(--text) !important;}
[data-testid="stSidebarNavLink"][aria-current="page"],[data-testid="stSidebarNav"] a[aria-current="page"]{
  background:var(--primary-soft);color:var(--text) !important;border-left:2px solid var(--primary);font-weight:600;
}
[data-testid="stSidebarNavLink"] span,[data-testid="stSidebarNav"] a span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
/* Icon-font ligatures (for example "keyboard_double_arrow_left") are hidden: the
   icon font is not always available, and its names must never show as text. */
span[data-testid="stIconMaterial"]{font-size:0 !important;line-height:0 !important;display:inline-block;width:1em;height:1em;}
[data-testid="stSidebarCollapseButton"] span[data-testid="stIconMaterial"]::after{content:"\\2039";font-size:20px;line-height:1;color:var(--muted);}
[data-testid="stSidebarCollapsedControl"] span[data-testid="stIconMaterial"]::after{content:"\\203A";font-size:20px;line-height:1;color:var(--muted);}
[data-testid="stExpandSidebarButton"] span[data-testid="stIconMaterial"]::after{content:"\\203A";font-size:20px;line-height:1;color:var(--muted);}
details summary span[data-testid="stIconMaterial"]::after{content:"\\25BE";font-size:13px;line-height:1;color:var(--muted);}

/* Buttons: primary (indigo), secondary (surface), with hover, focus, disabled states */
.stButton>button,[data-testid="stBaseButton-secondary"],[data-testid="stBaseButton-tertiary"]{
  border-radius:var(--radius-control) !important;border:1px solid var(--border) !important;
  background:var(--elevated) !important;color:var(--text) !important;font-weight:550 !important;
  font-size:.9rem !important;min-height:2.4rem;box-shadow:none;white-space:normal;
  transition:border-color 150ms ease,background 150ms ease,color 150ms ease;
}
.stButton>button:hover,[data-testid="stBaseButton-secondary"]:hover{border-color:var(--border-strong) !important;background:#222B3D !important;}
.stButton>button[data-testid="stBaseButton-primary"]{background:var(--primary) !important;color:var(--bg) !important;border:1px solid var(--primary) !important;font-weight:600 !important;}
.stButton>button[data-testid="stBaseButton-primary"]:hover{background:var(--primary-hover) !important;border-color:var(--primary-hover) !important;}
.stButton>button[data-testid="stBaseButton-primary"]:active{filter:brightness(.93);}
.stButton>button p{white-space:normal;overflow:visible;text-overflow:clip;}
.stButton>button:disabled{opacity:.42 !important;cursor:not-allowed !important;}
.stButton>button:focus-visible,a:focus-visible,[role="tab"]:focus-visible,[role="button"]:focus-visible{outline:2px solid var(--primary) !important;outline-offset:2px;}
a[data-testid="stPageLink-NavLink"]{border-radius:var(--radius-control);padding:.5rem .95rem;border:1px solid var(--border);background:var(--elevated);color:var(--text) !important;font-weight:550;text-decoration:none;transition:border-color 150ms ease;}
a[data-testid="stPageLink-NavLink"]:hover{border-color:var(--primary);}
a[data-testid="stPageLink-NavLink"]:focus-visible{outline:2px solid var(--primary);outline-offset:2px;}

/* Tabs, metrics, inputs */
[data-baseweb="tab-list"]{gap:.25rem;border-bottom:1px solid var(--border);flex-wrap:wrap;}
[data-baseweb="tab"]{white-space:nowrap;color:var(--muted) !important;font-weight:550;font-size:.9rem;}
[data-baseweb="tab"][aria-selected="true"]{color:var(--text) !important;}
[data-baseweb="tab-highlight"]{background:var(--primary) !important;}
[data-testid="stMetric"]{background:var(--card);border:1px solid var(--border);border-radius:var(--radius-card);padding:.8rem .95rem;box-shadow:var(--shadow);}
[data-testid="stMetricLabel"] p{color:var(--muted) !important;font-size:.8rem !important;white-space:normal !important;overflow:visible !important;text-overflow:clip !important;}
[data-testid="stMetricValue"]{color:var(--text) !important;font-size:1.2rem !important;font-family:"JetBrains Mono",Consolas,monospace;}
[data-baseweb="select"]>div,[data-baseweb="input"]>div,input[type="number"],input[type="text"]{
  background:var(--input) !important;border-color:var(--border) !important;color:var(--text) !important;border-radius:var(--radius-control) !important;}
[data-baseweb="select"]>div:hover,[data-baseweb="input"]>div:hover{border-color:var(--border-strong) !important;}
[data-testid="stDataFrame"]{border:1px solid var(--border);border-radius:var(--radius-card);overflow:hidden;}
[data-testid="stExpander"]{border:1px solid var(--border);border-radius:var(--radius-card);background:var(--card);}
[data-testid="stToggle"] label span{color:var(--text);}

/* Layout components */
.aae-landing{min-height:70vh;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:2rem 1rem;}
[data-testid="stMarkdownContainer"] .aae-landing h1{font-size:2.5rem;font-weight:700;letter-spacing:-.02em;margin:0 0 .7rem;}
.aae-landing p{color:var(--muted);font-size:1.02rem;margin:0 0 2rem;max-width:560px;line-height:1.6;}
.aae-eyebrow{color:var(--secondary);font-size:.72rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase;margin-bottom:.3rem;}
.aae-lead{color:var(--muted);font-size:.95rem;line-height:1.6;max-width:70ch;margin:.2rem 0 .9rem;}
.aae-section{scroll-margin-top:4rem;padding-top:1.5rem;}
.aae-section h2{margin-top:.1rem;}
.aae-sub{color:var(--muted);font-size:.9rem;max-width:72ch;margin:0 0 .6rem;}
.aae-card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius-card);padding:.9rem 1rem;height:100%;box-shadow:var(--shadow);}
.aae-card h4{font-size:.95rem;margin:0 0 .3rem;font-weight:600;}
.aae-card p{color:var(--muted);font-size:.88rem;line-height:1.5;margin:0;}
.aae-step-no{display:inline-block;color:var(--primary);font-family:"JetBrains Mono",monospace;font-size:.78rem;margin-bottom:.2rem;}
.aae-badge{display:inline-block;padding:.1rem .55rem;border-radius:6px;font-size:.66rem;font-weight:600;letter-spacing:.07em;font-family:"JetBrains Mono",monospace;vertical-align:middle;}
.aae-badge-secondary{color:var(--secondary);border:1px solid var(--secondary-soft);background:var(--secondary-soft);}
.aae-badge-success{color:var(--success);border:1px solid var(--success-soft);background:var(--success-soft);}
.aae-badge-warning{color:var(--warning);border:1px solid var(--warning-soft);background:var(--warning-soft);}
.aae-badge-error{color:var(--error);border:1px solid var(--error-soft);background:var(--error-soft);}
.aae-badge-primary{color:var(--primary);border:1px solid var(--primary-soft);background:var(--primary-soft);}
.aae-badge-muted{color:var(--muted);border:1px solid var(--border);background:var(--elevated);}
.aae-note{border-left:2px solid var(--subtle);background:rgba(107, 114, 128, 0.12);padding:.6rem .85rem;border-radius:0 8px 8px 0;color:var(--text);font-size:.9rem;line-height:1.55;margin:.3rem 0;}
.aae-note.amber{border-left-color:var(--warning);background:var(--warning-soft);}
.aae-note.green{border-left-color:var(--success);background:var(--success-soft);}
.aae-note.cyan{border-left-color:var(--secondary);background:var(--secondary-soft);}
.aae-note.coral{border-left-color:var(--error);background:var(--error-soft);}
.aae-note.indigo{border-left-color:var(--primary);background:var(--primary-soft);}
.aae-empty{margin-bottom:12px;border:1px dashed var(--border-strong);border-radius:var(--radius-card);padding:1rem 1.1rem;background:var(--card);}
.aae-empty h4{margin:0 0 .25rem;font-size:.95rem;}
.aae-empty p{color:var(--muted);margin:.15rem 0;font-size:.88rem;}
.aae-toc{display:flex;flex-wrap:wrap;gap:.4rem;margin:.4rem 0 .2rem;}
.aae-toc a{color:var(--muted);text-decoration:none;font-size:.82rem;padding:.25rem .65rem;border:1px solid var(--border);border-radius:6px;transition:color 150ms ease,border-color 150ms ease;}
.aae-toc a:hover,.aae-toc a:focus-visible{color:var(--text);border-color:var(--primary);outline:none;}
.aae-footer{color:var(--subtle);font-size:.76rem;text-align:center;padding:2rem 0 .5rem;}

/* Static navy grid. Decorative only; a very slow drift, disabled by reduced-motion. */
.aae-grid{position:fixed;inset:0;z-index:0;pointer-events:none;animation:aae-grid-drift 120s linear infinite;
  background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);
  background-size:56px 56px;
  -webkit-mask-image:radial-gradient(ellipse 85% 60% at 50% 0%,#000 0%,transparent 85%);
          mask-image:radial-gradient(ellipse 85% 60% at 50% 0%,#000 0%,transparent 85%);}
[data-testid="stMain"],[data-testid="stSidebar"],.block-container{position:relative;z-index:1;}
@media (max-width:1024px){
  .block-container{padding-left:1.2rem;padding-right:1.2rem;}
}
@media (max-width:760px){
  .block-container{padding-left:.85rem;padding-right:.85rem;}
  [data-testid="stMarkdownContainer"] h1{font-size:1.3rem;}
  [data-testid="stMarkdownContainer"] .aae-landing h1{font-size:1.8rem;}
  [data-testid="stSidebar"]{width:248px !important;}
  [data-testid="stMetricValue"]{font-size:1.05rem !important;}
}

/* Landing hero. The --p variable (0 to 1) is set from the scroll position, so the
   title recedes and fades as the user scrolls into the platform. */
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;}
#aae-bg{position:fixed;inset:0;width:100vw;height:100vh;z-index:0;pointer-events:none;}
.aae-hero{position:relative;z-index:1;min-height:74vh;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:3.5rem 1rem 1rem;
  transform:translate3d(0,calc(var(--p,0) * -70px),0) scale(calc(1 - var(--p,0) * .06));opacity:calc(1 - var(--p,0) * .75);will-change:transform,opacity;}
.aae-hero-eyebrow{color:var(--secondary);font-size:.72rem;letter-spacing:.34em;font-weight:600;margin-bottom:1.7rem;}
.aae-hero-title{font-size:clamp(3.2rem,13vw,10.5rem);line-height:.86;font-weight:800;letter-spacing:-.045em;text-transform:uppercase;margin:0;display:flex;flex-direction:column;align-items:center;}
.aae-hero-title span{display:block;}
.aae-hero-title .l1,.aae-hero-title .l3{background:linear-gradient(180deg,var(--text) 35%,var(--primary) 140%);-webkit-background-clip:text;background-clip:text;color:transparent;}
.aae-hero-title .l2{color:transparent;-webkit-text-stroke:1.2px var(--primary);}
.aae-hero-sub{color:var(--muted);font-size:1.05rem;max-width:580px;line-height:1.65;margin:1.8rem 0 2.2rem;}
.aae-hero-meta{color:var(--subtle);font-size:.74rem;letter-spacing:.06em;margin-top:.9rem;}
@media (max-width:760px){
  .aae-hero{min-height:62vh;padding-top:2rem;}
  .aae-hero-title{font-size:clamp(2.6rem,15vw,4.4rem);}
}

.aae-panel{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:14px 14px 10px;box-shadow:var(--shadow);}
.aae-caption{color:var(--subtle);font-size:.78rem;margin-top:6px;}
.aae-figures{display:flex;flex-wrap:wrap;gap:24px 44px;padding:8px 0 4px;}
.aae-big{font-size:2.5rem;font-weight:700;letter-spacing:-.03em;font-family:"JetBrains Mono",monospace;color:var(--text);}
.aae-of{color:var(--muted);font-size:1.05rem;}
.aae-cap{color:var(--muted);font-size:.9rem;margin-top:2px;}
.aae-recs{list-style:none;padding:0;margin:.5rem 0 .8rem;display:grid;gap:8px;}
.aae-rec{background:var(--card);border:1px solid var(--border);border-left:3px solid var(--secondary);border-radius:12px;padding:10px 12px;min-width:0;}
.aae-rec.amber{border-left-color:var(--warning);}
.aae-rec.muted{border-left-color:var(--inactive);}
.aae-rec-h{font-weight:600;font-size:.9rem;line-height:1.35;margin-bottom:6px;overflow-wrap:anywhere;}
.aae-rec-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(128px,1fr));gap:6px 14px;margin:0;}
.aae-rec-g dt{color:var(--muted);font-size:.68rem;letter-spacing:.05em;text-transform:uppercase;}
.aae-rec-g dd{margin:2px 0 0;font-family:"JetBrains Mono",Consolas,monospace;font-size:.84rem;word-break:break-word;}
.aae-insp-head h3{margin:.45rem 0 .2rem;font-size:1.02rem;font-weight:650;}
.aae-insp-head p{color:var(--muted);font-size:.9rem;line-height:1.5;margin:0 0 .8rem;}
.aae-kvgrid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:.8rem;}
.aae-kv{background:var(--elevated);border:1px solid var(--border);border-radius:10px;padding:8px 10px;min-width:0;}
.aae-kv .k{color:var(--muted);font-size:.7rem;letter-spacing:.05em;text-transform:uppercase;}
.aae-kv .v{font-size:.9rem;margin-top:3px;word-break:break-word;}
@media (max-width:760px){.aae-kvgrid{grid-template-columns:1fr;}}

/* Feedback-loop diagram (conceptual). Nodes glow in turn; no data is shown. */
.aae-loop{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:.4rem .5rem;margin:1.6rem auto 0;max-width:820px;}
.aae-loop .n{border:1px solid var(--border);background:var(--card);border-radius:var(--radius-control);padding:.5rem .85rem;color:var(--text);font-size:.86rem;font-weight:550;white-space:nowrap;}
.aae-loop .n.a{animation:aae-node-glow 8s ease-in-out infinite;}
.aae-loop .n.b{animation:aae-node-glow 8s ease-in-out 2s infinite;}
.aae-loop .n.c{animation:aae-node-glow 8s ease-in-out 4s infinite;}
.aae-loop .n.d{animation:aae-node-glow 8s ease-in-out 6s infinite;}
.aae-loop .arr{color:var(--subtle);font-size:.95rem;}
.aae-loop .back{width:100%;text-align:center;color:var(--subtle);font-size:.78rem;letter-spacing:.03em;}
@keyframes aae-grid-drift{from{background-position:0 0,0 0;}to{background-position:56px 56px,56px 56px;}}
@keyframes aae-node-glow{0%,100%{border-color:var(--border);}12%,25%{border-color:var(--primary);}37%,100%{border-color:var(--border);}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none !important;transition:none !important;}}
"""


def landing_hero():
    """Hero markup for the cover. The title is split in three lines: solid, outline, solid."""
    return (
        '<section class="aae-hero" id="aae-hero">'
        '<div class="aae-hero-eyebrow">CYBERSECURITY RESEARCH PLATFORM</div>'
        '<h1 class="sr-only">Adaptive Attack Evolution</h1>'
        '<div class="aae-hero-title" aria-hidden="true">'
        '<span class="l1">Adaptive</span><span class="l2">Attack</span><span class="l3">Evolution</span>'
        "</div>"
        '<p class="aae-hero-sub">An isolated, simulation-based platform for studying adaptive '
        "decision-making under defensive feedback.</p>"
        '<div class="aae-hero-meta">Isolated simulation · no real systems are contacted</div>'
        "</section>"
    )


_AMBIENT_JS = (Path(__file__).parent / "components" / "ambient.js").read_text(encoding="utf-8")


def ambient_background(hero):
    """Animated canvas behind every page. The landing uses the hero intensity."""
    palette = json.dumps([PALETTE["border_strong"], PALETTE["secondary"], PALETTE["violet"], PALETTE["primary"]])
    st.html(
        f'<canvas id="aae-bg" aria-hidden="true" data-hero="{1 if hero else 0}" '
        f"data-palette='{palette}'></canvas><script>{_AMBIENT_JS}</script>",
        unsafe_allow_javascript=True,
    )


_EVENT_KIND_BADGE = {
    "attempt_start": ("Attempt start", "secondary"),
    "NOT_DETECTED": ("Movement, not detected", "muted"),
    "DETECTED": ("Detected", "error"),
    "BLOCKED": ("Blocked", "error"),
    "reached": ("Terminal: database reached", "success"),
    "stopped": ("Terminal: stopped", "muted"),
}


def inspector_header(event):
    """Badge, title and plain description for the selected event."""
    from src.timeline import describe

    if event["event_type"] == "decision":
        key = event.get("outcome") or "NOT_DETECTED"
    elif event["event_type"] == "attempt_end":
        key = "reached" if event.get("reached_database") else "stopped"
    else:
        key = "attempt_start"
    label, tone = _EVENT_KIND_BADGE[key]
    st.markdown(
        f'<div class="aae-insp-head"><span class="aae-badge aae-badge-{tone}">{html.escape(label)}</span>'
        f"<h3>Event #{event['event_index'] + 1} · attempt {event['attempt']}</h3>"
        f'<p>{html.escape(describe(event))}</p></div>',
        unsafe_allow_html=True,
    )


def kv_grid(pairs):
    """Label/value cells in a grid. Values are text already; missing values say so."""
    cells = "".join(
        f'<div class="aae-kv"><div class="k">{html.escape(str(k))}</div>'
        f'<div class="v">{html.escape(str(v))}</div></div>'
        for k, v in pairs
    )
    st.markdown(f'<div class="aae-kvgrid">{cells}</div>', unsafe_allow_html=True)


def show_map(map_html, height=None):
    """Show a network map (inline SVG). Updates replace the element in place."""
    st.markdown(map_html, unsafe_allow_html=True)


def inject_theme():
    """Global CSS and the static grid background. Safe to call on every run."""
    from webui.diagrams import _CSS as DIAGRAM_CSS, STRIP_CSS
    from webui.network_map import MAP_CSS

    st.html(f"<style>{_root_variables()}{_CSS}{MAP_CSS}{DIAGRAM_CSS}{STRIP_CSS}</style>")
    ambient_background(hero=not st.session_state.get("platform_entered", False))


def loop_diagram():
    """The feedback loop, as a small diagram. Conceptual: it shows the cycle, not a run."""
    steps = [
        ("a", "Attempt"),
        ("b", "Defensive feedback"),
        ("c", "Reward and Q-update"),
        ("d", "Next decision"),
    ]
    parts = []
    for index, (klass, label) in enumerate(steps):
        if index:
            parts.append('<span class="arr" aria-hidden="true">&rarr;</span>')
        parts.append(f'<span class="n {klass}">{html.escape(label)}</span>')
    parts.append('<span class="back">returns to the next attempt, with updated values</span>')
    return (
        '<div class="aae-loop" role="img" aria-label="Attempt, defensive feedback, reward and '
        'Q-update, next decision, back to attempt">' + "".join(parts) + "</div>"
    )


def hero(eyebrow, title, lead):
    st.markdown(
        f'<div class="aae-eyebrow">{html.escape(eyebrow)}</div>'
        f"<h1>{html.escape(title)}</h1>"
        f'<div class="aae-lead">{html.escape(lead)}</div>',
        unsafe_allow_html=True,
    )


def section(anchor, eyebrow, title, text=""):
    body = f'<p class="aae-sub">{html.escape(text)}</p>' if text else ""
    st.markdown(
        f'<div id="{anchor}" class="aae-section">'
        f'<div class="aae-eyebrow">{html.escape(eyebrow)}</div>'
        f"<h2>{html.escape(title)}</h2>{body}</div>",
        unsafe_allow_html=True,
    )


def badge(kind):
    colour, _ = BADGES[kind]
    return f'<span class="aae-badge aae-badge-{colour}">{html.escape(kind)}</span>'


def show_badge(kind, extra=""):
    _, meaning = BADGES[kind]
    st.markdown(
        f"{badge(kind)} <span style='color:{PALETTE['muted']};font-size:.85rem'>"
        f"{html.escape(meaning)} {html.escape(extra)}</span>",
        unsafe_allow_html=True,
    )


def card(title, text, number=None):
    prefix = f'<span class="aae-step-no">{number:02d}</span><br>' if number is not None else ""
    st.markdown(
        f'<div class="aae-card">{prefix}<h4>{html.escape(title)}</h4>'
        f"<p>{html.escape(text)}</p></div>",
        unsafe_allow_html=True,
    )


def note(text, tone=""):
    cls = f"aae-note {tone}".strip()
    st.markdown(f'<div class="{cls}">{html.escape(text)}</div>', unsafe_allow_html=True)


def empty_state(title, body, command=None):
    command_html = f"<p><code>{html.escape(command)}</code></p>" if command else ""
    st.markdown(
        f'<div class="aae-empty"><h4>{html.escape(title)}</h4>'
        f"<p>{html.escape(body)}</p>{command_html}</div>",
        unsafe_allow_html=True,
    )


def status_message(loaded, what, command):
    """Explain a Loaded result. Returns True when the data is usable."""
    if loaded.ok:
        return True
    titles = {
        "missing": f"{what} not found",
        "empty": f"{what} is empty",
        "malformed": f"{what} could not be read",
        "incompatible": f"{what} is in an incompatible format",
    }
    empty_state(
        titles.get(loaded.status, what),
        f"{loaded.message} Nothing is shown in its place. Generate it with:",
        command,
    )
    return False


def toc(items):
    links = "".join(
        f'<a href="#{html.escape(anchor)}">{html.escape(label)}</a>' for anchor, label in items
    )
    st.markdown(f'<nav class="aae-toc" aria-label="On this page">{links}</nav>', unsafe_allow_html=True)


def footer():
    st.markdown(
        '<div class="aae-footer">Adaptive Attack Evolution · isolated simulation · '
        "no real systems are contacted</div>",
        unsafe_allow_html=True,
    )


def record_list(records, header, pairs, tone="secondary"):
    """Event-level records as cards. ``header(r)`` and ``pairs(r)`` build the text; nothing is estimated."""
    items = "".join(
        f'<li class="aae-rec {tone}"><div class="aae-rec-h">{html.escape(header(r))}</div>'
        '<dl class="aae-rec-g">'
        + "".join(
            f'<div><dt>{html.escape(str(k))}</dt><dd>{html.escape(str(v))}</dd></div>'
            for k, v in pairs(r)
        )
        + "</dl></li>"
        for r in records
    )
    st.markdown(f'<ol class="aae-recs">{items}</ol>', unsafe_allow_html=True)
