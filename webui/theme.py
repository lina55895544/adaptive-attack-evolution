"""Visual identity and reusable components for the Streamlit platform.

Colours and shape values come from ``webui.tokens``; nothing here hard-codes a
palette value. The interface uses no emoji and no symbol icons. Typography is one
family (Inter), with monospace for numbers and node identifiers.
"""
 
import html
import json
from pathlib import Path
 
import streamlit as st
 
from webui.tokens import (
    DEFAULT_MODE,
    PALETTE,
    PALETTES,
    RADIUS,
    THEME_STATE_KEY,
    chart_colors,
    current_mode,
    palette,
)
 
BADGES = {
    "LIVE ENGINE": ("secondary", "Computed now by the simulation engine. Not saved unless you save it."),
    "RECORDED RUN": ("secondary", "Replayed from the events file of a saved run."),
    "HISTORICAL RESULTS": ("success", "Loaded from a saved experiment output file."),
    "VERSIONED EXPERIMENT RESULTS": ("success", "Loaded from an explicitly versioned experiment folder."),
    "REAL DATA": ("success", "Loaded from a saved experiment output file."),
    "ILLUSTRATIVE": ("warning", "Hand-written example. Not an experiment result."),
    "CONCEPTUAL": ("muted", "Explains the method. Not connected to any run."),
}
 
# ---------------------------------------------------------------------------
# Logo (hexagon with a network path) and the network drawing used on the cover
# ---------------------------------------------------------------------------
 
def logo_svg(mode=None):
    """Hexagon logo with a network path, in the colours of a theme."""
    p = palette(mode)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
<polygon points="32,4 56.2,18 56.2,46 32,60 7.8,46 7.8,18" fill="none" stroke="{p['border_strong']}" stroke-width="3" stroke-linejoin="round"/>
<g stroke="{p['border_strong']}" stroke-width="2" stroke-linecap="round">
<line x1="17.7" y1="43.8" x2="40.5" y2="40.5"/><line x1="35.1" y1="23.5" x2="40.5" y2="40.5"/><line x1="45.8" y1="20.4" x2="40.5" y2="40.5"/>
</g>
<line x1="26.6" y1="32" x2="38" y2="38.5" stroke="{p['warning']}" stroke-width="2.2" stroke-dasharray="3 2.5" stroke-linecap="round"/>
<polyline points="17.7,43.8 26.6,32 35.1,23.5 41,21.2" fill="none" stroke="{p['secondary']}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="17.7" cy="43.8" r="5.5" fill="{p['secondary']}"/>
<circle cx="26.6" cy="32" r="4" fill="{p['card']}" stroke="{p['secondary']}" stroke-width="2"/>
<circle cx="35.1" cy="23.5" r="4" fill="{p['card']}" stroke="{p['secondary']}" stroke-width="2"/>
<circle cx="45.8" cy="20.4" r="5.5" fill="{p['card']}" stroke="{p['text']}" stroke-width="2.5"/>
<circle cx="45.8" cy="20.4" r="2.2" fill="{p['secondary']}"/>
<circle cx="40.5" cy="40.5" r="5" fill="{p['card']}" stroke="{p['warning']}" stroke-width="2.2"/>
<path d="M38.2 38.2 L42.8 42.8 M42.8 38.2 L38.2 42.8" stroke="{p['warning']}" stroke-width="1.8" stroke-linecap="round"/>
</svg>"""
 
 
LOGO_SVG = logo_svg("dark")
 
 
def logo_path(mode=None):
    """Logo file for st.logo. Dark: assets/logo.svg; light: assets/logo-light.svg.
    A missing file is created from the palette."""
    mode = mode or current_mode()
    name = "logo.svg" if mode == "dark" else f"logo-{mode}.svg"
    path = Path(__file__).resolve().parent.parent / "assets" / name
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        path.write_text(logo_svg(mode), encoding="utf-8")
    return str(path)
 
 
# Network drawing on the right of the cover: an attack path through a small network,
# one blocked branch and the database as target. Decorative; it shows no data.
# Colours come from CSS classes, so it follows the active theme.
_NET_SVG = """<svg class="aae-net" viewBox="0 0 460 440" role="img" aria-label="Network paths: an attack path moves through nodes, one branch is blocked, the target is a database">
<g class="e">
<path d="M140 300 L130 200"/><path d="M130 200 L235 255"/><path d="M130 200 L250 140"/><path d="M235 255 L250 140"/>
<path d="M250 140 L350 190"/><path d="M250 140 L390 90"/><path d="M250 140 L300 50"/><path d="M300 50 L390 90"/>
<path d="M350 190 L410 250"/><path d="M340 330 L410 250"/><path d="M130 200 L60 110"/>
<path d="M60 370 L190 410"/><path d="M190 410 L340 330"/><path d="M190 410 L235 255"/>
</g>
<path class="blocked" d="M235 255 L340 330"/>
<polyline class="path" points="60,370 140,300 235,255 350,190 390,90"/>
<polyline class="flow" points="60,370 140,300 235,255 350,190 390,90"/>
<circle class="nd" cx="130" cy="200" r="8"/><circle class="nd" cx="250" cy="140" r="8"/><circle class="nd" cx="300" cy="50" r="8"/>
<circle class="nd" cx="60" cy="110" r="7"/><circle class="nd" cx="410" cy="250" r="8"/><circle class="nd" cx="190" cy="410" r="7"/>
<circle class="nd on" cx="140" cy="300" r="9"/><circle class="nd on" cx="235" cy="255" r="9"/><circle class="nd on" cx="350" cy="190" r="9"/>
<circle class="src pulse" cx="60" cy="370" r="11"/>
<circle class="tgt-ring pulse" cx="390" cy="90" r="15"/><circle class="tgt-dot" cx="390" cy="90" r="5"/>
<circle class="blk" cx="340" cy="330" r="10"/><path class="blk-x" d="M335.5 325.5 L344.5 334.5 M344.5 325.5 L335.5 334.5"/>
<text class="lbl" x="60" y="400" text-anchor="middle">ATTACKER</text>
<text class="lbl" x="390" y="60" text-anchor="middle">DATABASE</text>
<text class="lbl" x="340" y="358" text-anchor="middle">BLOCKED</text>
</svg>"""
_NET_SVG = " ".join(_NET_SVG.split())
 
 
def _root_variables():
    names = {
        "bg": "bg", "bg-2": "bg_2", "card": "card", "elevated": "elevated", "input": "input",
        "sidebar": "sidebar", "border": "border", "border-strong": "border_strong",
        "text": "text", "muted": "muted", "subtle": "subtle",
        "primary": "primary", "primary-hover": "primary_hover", "primary-soft": "primary_soft",
        "secondary": "secondary", "secondary-soft": "secondary_soft",
        "violet": "violet", "violet-soft": "violet_soft",
        "magenta": "magenta", "magenta-soft": "magenta_soft",
        "success": "success", "success-soft": "success_soft",
        "warning": "warning", "warning-soft": "warning_soft",
        "error": "error", "error-soft": "error_soft",
        "inactive": "inactive", "grid": "grid", "hover": "hover",
        "header-fade": "header_fade", "shadow": "shadow",
    }
    p = palette()
    body = ";".join(f"--{css}:{p[key]}" for css, key in names.items())
    return (
        f":root{{{body};--radius-card:{RADIUS['card']};"
        f"--radius-control:{RADIUS['control']};color-scheme:{current_mode()}}}"
    )
 
 
_CSS = """
html,body,[class*="st-"],p,li,label,span,div,button,input,textarea{
  font-family:Inter,"Segoe UI",system-ui,-apple-system,sans-serif;
}
code,pre,.mono{font-family:"JetBrains Mono",Consolas,monospace !important;}
[data-testid="stApp"]{background:var(--bg);color:var(--text);}
[data-testid="stHeader"]{background:linear-gradient(var(--bg) 60%,var(--header-fade));}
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
[data-testid="stMain"]{min-width:0;flex:1 1 0%;}
[data-testid="stAppViewContainer"]{min-width:0;}
.block-container{width:100%;box-sizing:border-box;}
[data-testid="stHorizontalBlock"]{min-width:0;}
[data-testid="column"]{min-width:0;}
 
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
.stButton>button:hover,[data-testid="stBaseButton-secondary"]:hover{border-color:var(--border-strong) !important;background:var(--hover) !important;}
.stButton>button[data-testid="stBaseButton-primary"]{background:var(--primary) !important;color:var(--bg) !important;border:1px solid var(--primary) !important;font-weight:600 !important;}
.stButton>button[data-testid="stBaseButton-primary"]:hover{background:var(--primary-hover) !important;border-color:var(--primary-hover) !important;}
.stButton>button[data-testid="stBaseButton-primary"]:active{filter:brightness(.93);}
.stButton>button p{white-space:normal;overflow:visible;text-overflow:clip;}
.stButton>button:disabled{opacity:.42 !important;cursor:not-allowed !important;}
.stButton>button:focus-visible,a:focus-visible,[role="tab"]:focus-visible,[role="button"]:focus-visible{outline:2px solid var(--primary) !important;outline-offset:2px;}
a[data-testid="stPageLink-NavLink"]{border-radius:var(--radius-control);padding:.5rem .95rem;border:1px solid var(--border);background:var(--elevated);color:var(--text) !important;font-weight:550;text-decoration:none;transition:border-color 150ms ease;}
a[data-testid="stPageLink-NavLink"]:hover{border-color:var(--primary);}
a[data-testid="stPageLink-NavLink"]:focus-visible{outline:2px solid var(--primary);outline-offset:2px;}
 
/* Cover button (dark): glass, slightly transparent. Light mode overrides it below. */
.st-key-enter_platform .stButton>button[data-testid="stBaseButton-primary"]{
  background:linear-gradient(135deg,color-mix(in srgb,var(--primary) 32%,transparent),color-mix(in srgb,var(--violet) 32%,transparent)) !important;
  border:1px solid color-mix(in srgb,var(--primary) 70%,transparent) !important;color:var(--text) !important;
  min-height:3rem;font-size:1rem !important;font-weight:600 !important;letter-spacing:.01em;border-radius:12px !important;
  box-shadow:0 0 24px color-mix(in srgb,var(--primary) 20%,transparent) !important;backdrop-filter:blur(8px);}
.st-key-enter_platform .stButton>button[data-testid="stBaseButton-primary"]:hover{
  background:linear-gradient(135deg,color-mix(in srgb,var(--primary) 52%,transparent),color-mix(in srgb,var(--violet) 52%,transparent)) !important;
  border-color:var(--primary) !important;
  box-shadow:0 0 30px color-mix(in srgb,var(--primary) 34%,transparent) !important;}
/* Theme switch */
.st-key-theme_choice [data-testid="stButtonGroup"]{gap:0;}
.st-key-theme_choice button{min-height:2rem !important;padding:.2rem .9rem !important;font-size:.82rem !important;}
 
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
.aae-hero{position:relative;z-index:1;display:flex;flex-direction:column;justify-content:center;padding:4vh 0 .5rem;
  transform:translate3d(0,calc(var(--p,0) * -70px),0) scale(calc(1 - var(--p,0) * .06));opacity:calc(1 - var(--p,0) * .75);will-change:transform,opacity;}
.aae-hero-grid{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:1.5rem;align-items:center;}
.aae-hero-text{display:flex;flex-direction:column;align-items:flex-start;text-align:left;}
.aae-hero-eyebrow{color:var(--secondary);font-size:.72rem;letter-spacing:.34em;font-weight:600;margin-bottom:1.5rem;}
.aae-hero-title{font-size:clamp(2.6rem,6.6vw,5.8rem);line-height:.88;font-weight:800;letter-spacing:-.045em;text-transform:uppercase;margin:0;display:flex;flex-direction:column;align-items:flex-start;}
.aae-hero-title span{display:block;}
.aae-hero-title .l1,.aae-hero-title .l3{background:linear-gradient(180deg,var(--text) 35%,var(--primary) 140%);-webkit-background-clip:text;background-clip:text;color:transparent;}
.aae-hero-title .l2{color:transparent;-webkit-text-stroke:1.2px var(--primary);}
.aae-hero-sub{color:var(--muted);font-size:1.08rem;max-width:520px;line-height:1.65;margin:2.4rem 0 1rem;}
.aae-hero-net{display:flex;justify-content:center;align-items:center;}
 
/* Network drawing next to the title. Every colour is a theme variable. */
.aae-net{width:100%;height:auto;max-height:640px;overflow:visible;transform:scale(1.12);transform-origin:center;}
.aae-net .e{stroke:var(--border-strong);stroke-width:1.4;fill:none;}
.aae-net .nd{fill:var(--card);stroke:var(--border-strong);stroke-width:2;}
.aae-net .nd.on{stroke:var(--secondary);}
.aae-net .path{stroke:var(--secondary);stroke-width:3;fill:none;stroke-linecap:round;stroke-linejoin:round;opacity:.35;}
.aae-net .flow{stroke:var(--secondary);stroke-width:3;fill:none;stroke-linecap:round;stroke-dasharray:3 13;animation:aae-flow 1.6s linear infinite;}
.aae-net .blocked{stroke:var(--warning);stroke-width:2.2;fill:none;stroke-dasharray:5 5;stroke-linecap:round;}
.aae-net .src{fill:var(--secondary);}
.aae-net .tgt-ring{fill:var(--card);stroke:var(--text);stroke-width:2.5;}
.aae-net .tgt-dot{fill:var(--secondary);}
.aae-net .blk{fill:var(--card);stroke:var(--warning);stroke-width:2.2;}
.aae-net .blk-x{stroke:var(--warning);stroke-width:2;stroke-linecap:round;fill:none;}
.aae-net .lbl{fill:var(--subtle);font-family:"JetBrains Mono",Consolas,monospace;font-size:11px;letter-spacing:.12em;}
.aae-net .pulse{animation:aae-pulse 3s ease-in-out infinite;}
@keyframes aae-flow{to{stroke-dashoffset:-32;}}
@keyframes aae-pulse{0%,100%{opacity:.6;}50%{opacity:1;}}
 
/* Top bar with the logo (landing page) */
.aae-topbar{position:relative;z-index:1;display:flex;align-items:center;gap:.8rem;padding:.4rem 0 0;}
.aae-topbar svg{width:46px;height:46px;flex:none;}
.aae-topbar b{font-size:1.15rem;font-weight:650;letter-spacing:-.01em;color:var(--text);}
.aae-topbar b em{font-style:normal;color:var(--secondary);}
 
@media (max-width:900px){
  .aae-hero-grid{grid-template-columns:1fr;}
  .aae-hero-net{max-width:380px;margin:0 auto;}
  .aae-net{transform:none;}
}
@media (max-width:760px){
  .aae-hero{padding-top:2vh;}
  .aae-hero-title{font-size:clamp(2.4rem,13vw,4rem);}
}
 
.aae-panel{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:14px 14px 10px;box-shadow:var(--shadow);}
.aae-caption{color:var(--subtle);font-size:.78rem;margin-top:6px;}
.aae-route-diagram{display:flex;flex-wrap:wrap;align-items:center;gap:.55rem .35rem;padding:.75rem 0;color:var(--text);}
.aae-route-node{display:inline-flex;align-items:center;padding:.42rem .62rem;border:1px solid var(--border);border-radius:999px;background:var(--elevated);font-size:.84rem;line-height:1.2;}
.aae-route-link{color:var(--secondary);font-size:1rem;}
.aae-route-branches{display:flex;flex-wrap:wrap;gap:.55rem;margin:.25rem 0 .75rem;}
.aae-route-block{display:grid;grid-template-columns:auto auto auto;align-items:center;gap:.35rem .5rem;padding:.5rem .65rem;border:1px dashed var(--error);border-radius:9px;color:var(--text);font-size:.8rem;}
.aae-route-block b{color:var(--error);font-size:.72rem;letter-spacing:.04em;}
.aae-route-block small{grid-column:1/-1;color:var(--muted);}
.aae-sensor-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1rem;align-items:start;}
.aae-sensor-gauge{display:grid;justify-items:center;gap:.28rem;text-align:center;min-width:0;color:var(--text);padding:.75rem .5rem;border:1px solid var(--border);border-radius:12px;background:var(--card);}
.aae-sensor-pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.55rem;align-items:start;width:100%;margin-top:.25rem;}
.aae-sensor-meter{display:grid;justify-items:center;gap:.18rem;min-width:0;}
.aae-gauge{width:72px;aspect-ratio:1;border-radius:50%;display:grid;place-items:center;background:conic-gradient(var(--gauge-color) var(--gauge-angle),var(--border) 0);}
.aae-gauge-center{width:56px;aspect-ratio:1;border-radius:50%;display:grid;place-items:center;background:var(--card);font-weight:700;font-variant-numeric:tabular-nums;font-size:.8rem;}
.aae-sensor-gauge span{color:var(--muted);font-size:.75rem;}
.aae-sensor-gauge small{color:var(--subtle);font-size:.65rem;}
.aae-feed{display:grid;gap:.4rem;max-height:360px;overflow:auto;}
.aae-feed-row{display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;gap:.5rem;padding:.38rem 0;border-bottom:1px solid var(--border);font-family:"JetBrains Mono",Consolas,monospace;font-size:.76rem;}
.aae-feed-dot{width:8px;height:8px;border-radius:50%;background:var(--secondary);}
.aae-feed-dot.blocked{background:var(--error);border-radius:2px;}
.aae-feed-dot.detected{background:var(--warning);}
.aae-feed-dot.q-update{background:var(--violet);}
.aae-feed-dot.success{background:var(--success);}
.aae-feed-dot.movement{background:var(--secondary);}
.aae-feed-row small{color:var(--subtle);white-space:normal;overflow-wrap:anywhere;text-align:right;}
@media(max-width:900px){.aae-route-diagram{gap:.42rem .25rem}.aae-route-node{font-size:.78rem;padding:.35rem .5rem}}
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
.aae-feedback-flow{display:flex;align-items:stretch;gap:6px;overflow-x:auto;padding:6px 0 10px;}
.aae-feedback-step{display:grid;align-content:center;gap:4px;min-width:112px;max-width:220px;flex:1;padding:8px 9px;border:1px solid var(--border);border-radius:9px;background:var(--card);}
.aae-feedback-step small{color:var(--muted);font-size:.65rem;letter-spacing:.045em;text-transform:uppercase;}
.aae-feedback-step strong{font-size:.76rem;line-height:1.35;font-weight:600;overflow-wrap:anywhere;}
.aae-feedback-arrow{align-self:center;color:var(--secondary);font-size:1rem;flex:none;}
@media(max-width:760px){.aae-feedback-flow{flex-wrap:wrap}.aae-feedback-step{min-width:132px}}
 
@keyframes aae-grid-drift{from{background-position:0 0,0 0;}to{background-position:56px 56px,56px 56px;}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none !important;transition:none !important;}}
"""
LIGHT_CSS = """
/* Light palette refinements. Colours resolve through the active design tokens. */
[data-testid="stApp"] {
  background: linear-gradient(135deg, var(--bg), var(--bg_2) 52%, var(--bg)) !important;
  background-size: 220% 220% !important;
  animation: aae-aurora 28s ease-in-out infinite;
}
@keyframes aae-aurora {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}
[data-testid="stHeader"] { background: linear-gradient(var(--card) 55%, transparent); }
#aae-bg { opacity: .72 !important; }
#aae-bg svg line, #aae-bg svg path { stroke-opacity: .28; }
#aae-bg svg circle { opacity: .56; }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, var(--card), var(--sidebar));
  border-right: 1px solid var(--border);
  box-shadow: 6px 0 24px -22px rgba(29,48,77,.32);
}
[data-testid="stSidebarNavLink"][aria-current="page"],
[data-testid="stSidebarNav"] a[aria-current="page"] {
  background: var(--primary-soft); color: var(--primary) !important;
}
[data-testid="stSidebarNavLink"]:hover, [data-testid="stSidebarNav"] a:hover {
  background: var(--hover);
}
.aae-card, .aae-panel, .aae-rec, .aae-empty, [data-testid="stExpander"] {
  background: var(--card); border-color: var(--border);
  box-shadow: var(--shadow); backdrop-filter: blur(8px);
}
.aae-kv { background: var(--elevated); box-shadow: none; }
.aae-empty { border-color: var(--border-strong); background: var(--elevated); }
[data-testid="stMetric"] {
  background: linear-gradient(180deg, var(--card), var(--elevated));
  border: 1px solid var(--border); border-top: 3px solid var(--primary);
}
[data-testid="stMetricValue"] { color: var(--text) !important; }
[data-testid="stDataFrame"] {
  background: var(--card); border-color: var(--border); box-shadow: var(--shadow);
}
.aae-note { background: var(--primary-soft); border-left-color: var(--primary); }
.aae-note.amber { background: var(--warning-soft); border-left-color: var(--warning); }
.aae-note.green { background: var(--success-soft); border-left-color: var(--success); }
.aae-note.cyan { background: var(--secondary-soft); border-left-color: var(--secondary); }
.aae-note.coral { background: var(--error-soft); border-left-color: var(--error); }
.aae-note.indigo { background: var(--primary-soft); border-left-color: var(--primary); }
.aae-badge, .aae-toc a { background: var(--card); }
.aae-tl-list { border-left-color: var(--border-strong); }
.stButton > button, [data-testid="stBaseButton-secondary"] {
  background: var(--card) !important; border: 1px solid var(--border-strong) !important;
  color: var(--text) !important; box-shadow: 0 2px 5px rgba(29,48,77,.05);
}
.stButton > button:hover, [data-testid="stBaseButton-secondary"]:hover {
  border-color: var(--primary) !important; color: var(--primary) !important;
  background: var(--primary-soft) !important;
}
.stButton > button p, [data-testid^="stBaseButton"] p { color: inherit !important; }
.stButton > button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(110deg, var(--primary), var(--secondary)) !important;
  color: #fff !important; border: 1px solid var(--primary) !important;
  box-shadow: 0 8px 20px -10px rgba(53,95,196,.42) !important;
}
.stButton > button[data-testid="stBaseButton-primary"] p { color: #fff !important; }
.stButton > button[data-testid="stBaseButton-primary"]:hover {
  background: linear-gradient(110deg, var(--primary-hover), var(--secondary)) !important;
  border-color: var(--primary-hover) !important;
}
.st-key-enter_platform .stButton > button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, var(--primary-soft), var(--secondary-soft)) !important;
  border: 1.5px solid var(--primary) !important; color: var(--primary) !important;
  backdrop-filter: blur(8px); box-shadow: 0 5px 20px rgba(53,95,196,.10) !important;
}
.st-key-enter_platform .stButton > button[data-testid="stBaseButton-primary"] p { color: var(--primary) !important; }
.st-key-enter_platform .stButton > button[data-testid="stBaseButton-primary"]:hover {
  background: var(--primary-soft) !important; border-color: var(--primary-hover) !important;
  color: var(--primary-hover) !important;
}
a[data-testid="stPageLink-NavLink"] {
  background: var(--card); border-color: var(--border-strong); color: var(--primary) !important;
}
[data-baseweb="select"] > div, [data-baseweb="input"] > div,
input[type="number"], input[type="text"] {
  background: var(--input) !important; border-color: var(--border-strong) !important;
  color: var(--text) !important; box-shadow: 0 1px 3px rgba(29,48,77,.04);
}
[data-baseweb="tab-list"] { border-bottom-color: var(--border); }
[data-baseweb="tab"][aria-selected="true"] { color: var(--primary) !important; }
.aae-hero-title .l1, .aae-hero-title .l3 {
  background: linear-gradient(180deg, var(--text), var(--primary));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.aae-hero-title .l2 { -webkit-text-stroke: 1.3px var(--primary); }
.aae-hero-eyebrow, .aae-eyebrow, .aae-hero-sub { color: var(--muted); }
.aae-topbar b { color: var(--text); }
.aae-topbar b em { color: var(--primary); }
.aae-net .e { stroke: var(--border-strong); stroke-width: 1.8; }
.aae-net .nd { fill: var(--card); stroke: var(--subtle); }
.aae-net .nd.on { stroke: var(--secondary); }
.aae-net .path { stroke: var(--primary); opacity: .82; stroke-width: 2.8; }
.aae-net .flow { stroke: var(--secondary); stroke-width: 3.5; }
.aae-net .src { fill: var(--secondary); }
.aae-net .tgt-ring { fill: var(--card); stroke: var(--success); }
.aae-net .tgt-dot { fill: var(--success); }
.aae-net .blk { fill: var(--error-soft); stroke: var(--error); }
.aae-net .blk-x, .aae-net .blocked, .aae-net .blocked-path { stroke: var(--error) !important; }
.aae-net .lbl { fill: var(--muted); }
"""

 
# Forces Western digits (0-9) and English formatting whatever the browser language is.
# Streamlit formats metrics, tables and dates with the browser locale, which shows
# Arabic-Indic digits for an Arabic locale.
LOCALE_JS = r"""
(function () {
  if (window.__aaeLatn) { return; }
  window.__aaeLatn = true;
  document.documentElement.lang = 'en';
  // The interface is English-only: always format with en-US and Latin digits.
  function fix() { return 'en-US-u-nu-latn'; }
  ['NumberFormat', 'DateTimeFormat', 'RelativeTimeFormat', 'ListFormat'].forEach(function (name) {
    var Orig = Intl[name];
    if (!Orig) { return; }
    var Wrapped = function (loc, opts) { return new Orig(fix(loc), opts); };
    Wrapped.prototype = Orig.prototype;
    Wrapped.supportedLocalesOf = Orig.supportedLocalesOf;
    Intl[name] = Wrapped;
  });
  var nTL = Number.prototype.toLocaleString;
  Number.prototype.toLocaleString = function (loc, opts) { return nTL.call(this, fix(loc), opts); };
  ['toLocaleString', 'toLocaleDateString', 'toLocaleTimeString'].forEach(function (m) {
    var o = Date.prototype[m];
    Date.prototype[m] = function (loc, opts) { return o.call(this, fix(loc), opts); };
  });
  var map = {};
  for (var i = 0; i < 10; i++) {
    map[String.fromCharCode(0x0660 + i)] = String(i);
    map[String.fromCharCode(0x06F0 + i)] = String(i);
  }
  var re = /[\u0660-\u0669\u06F0-\u06F9]/g;
  function clean(node) {
    if (node.nodeType === 3) {
      if (re.test(node.nodeValue)) { node.nodeValue = node.nodeValue.replace(re, function (c) { return map[c]; }); }
      re.lastIndex = 0;
    } else if (node.childNodes) {
      node.childNodes.forEach(clean);
    }
  }
  var root = document.body;
  if (!root) { return; }
  clean(root);
  new MutationObserver(function (list) {
    list.forEach(function (m) {
      if (m.type === 'characterData') { clean(m.target); }
      m.addedNodes.forEach(clean);
    });
  }).observe(root, {childList: true, subtree: true, characterData: true});
})();
"""
 
 
def landing_hero():
    """Cover: logo top bar, title and summary on the left, network drawing on the right."""
    logo = " ".join(logo_svg().split())
    return (
        '<div class="aae-topbar">' + logo + '<b>Adaptive Attack <em>Evolution</em></b></div>'
        '<section class="aae-hero" id="aae-hero"><div class="aae-hero-grid">'
        '<div class="aae-hero-text">'
        '<div class="aae-hero-eyebrow">CYBERSECURITY RESEARCH PLATFORM</div>'
        '<h1 class="sr-only">Adaptive Attack Evolution</h1>'
        '<div class="aae-hero-title" aria-hidden="true">'
        '<span class="l1">Adaptive</span><span class="l2">Attack</span><span class="l3">Evolution</span>'
        "</div>"
        '<p class="aae-hero-sub">How an attacker adapts when a defense detects and blocks it, '
        "studied in an isolated reinforcement-learning simulation.</p>"
        "</div>"
        '<div class="aae-hero-net">' + _NET_SVG + "</div>"
        "</div></section>"
    )
 
 
_AMBIENT_JS = (Path(__file__).parent / "components" / "ambient.js").read_text(encoding="utf-8")
 
 
def ambient_background(hero):
    """Animated canvas behind every page. The landing uses the hero intensity."""
    p = palette()
    colours = json.dumps([p["border_strong"], p["secondary"], p["violet"], p["primary"]])
    st.html(
        f'<canvas id="aae-bg" aria-hidden="true" data-hero="{1 if hero else 0}" '
        f'data-mode="{current_mode()}" '
        f"data-palette='{colours}'></canvas><script>{_AMBIENT_JS}</script>",
        unsafe_allow_javascript=True,
    )
 
 
THEME_LABELS = {"dark": "Dark", "light": "Light"}
THEME_WIDGET_KEY = "theme_choice"
 
 
def init_theme():
    """Set the session theme once: from the URL (?theme=light) or the default (dark)."""
    if THEME_STATE_KEY not in st.session_state:
        requested = st.query_params.get("theme", DEFAULT_MODE)
        st.session_state[THEME_STATE_KEY] = requested if requested in PALETTES else DEFAULT_MODE
    return st.session_state[THEME_STATE_KEY]
 
 
def _on_theme_change():
    label = st.session_state.get(THEME_WIDGET_KEY)
    mode = next((m for m, text in THEME_LABELS.items() if text == label), None)
    if mode is None:  # clicking the selected option again clears it; keep the theme
        return
    st.session_state[THEME_STATE_KEY] = mode
    st.query_params["theme"] = mode
 
 
def theme_selector(container=None):
    """Dark / Light switch. The choice is kept in the session and in the URL."""
    container = container or st
    st.session_state[THEME_WIDGET_KEY] = THEME_LABELS[current_mode()]
    container.segmented_control(
        "Theme", list(THEME_LABELS.values()), key=THEME_WIDGET_KEY,
        on_change=_on_theme_change, label_visibility="collapsed",
    )
 
 
def _sync_streamlit_theme():
    """Give Streamlit's own widgets (tables, inputs, menus) the active palette.
 
    Streamlit reads these options when a script run starts, so a change made here
    is applied with one immediate rerun. Returns True when an option changed.
    """
    from streamlit import config
 
    mode = current_mode()
    p = palette()
    wanted = {
        "theme.base": mode,
        "theme.primaryColor": p["primary"],
        "theme.backgroundColor": p["bg"],
        "theme.secondaryBackgroundColor": p["elevated"],
        "theme.textColor": p["text"],
        "theme.chartCategoricalColors": chart_colors(mode),
    }
    changed = False
    for name, value in wanted.items():
        try:
            if config.get_option(name) != value:
                config.set_option(name, value)
                changed = True
        except Exception:  # option not available in this Streamlit version
            continue
    return changed
 
 
_EVENT_KIND_BADGE = {
    "attempt_start": ("Attempt start", "secondary"),
    "decision_made": ("Decision selected", "secondary"),
    "NOT_DETECTED": ("Movement, not detected", "muted"),
    "DETECTED": ("Detected", "error"),
    "BLOCKED": ("Blocked", "error"),
    "defense_responded": ("Defense response", "error"),
    "q_updated": ("Q update", "secondary"),
    "q_update_skipped": ("Q update skipped", "muted"),
    "reached": ("Terminal: database reached", "success"),
    "stopped": ("Terminal: stopped", "muted"),
}
 
 
def inspector_header(event):
    """Badge, title and plain description for the selected event."""
    from src.timeline import describe
 
    if event["event_type"] == "decision":
        key = event.get("outcome") or "NOT_DETECTED"
    elif event["event_type"] in ("decision_made", "defense_responded", "q_updated", "q_update_skipped"):
        key = event["event_type"]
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
    """Global CSS for the active theme and the background. Safe to call on every run."""
    from webui.diagrams import _CSS as DIAGRAM_CSS, STRIP_CSS
    from webui.network_map import MAP_CSS
 
    init_theme()
    if _sync_streamlit_theme() and not st.session_state.get("_theme_rerun"):
        st.session_state["_theme_rerun"] = True
        st.rerun()
    st.session_state["_theme_rerun"] = False
    light = LIGHT_CSS if current_mode() == "light" else ""
    st.html(f"<style>{_root_variables()}{_CSS}{MAP_CSS}{DIAGRAM_CSS}{STRIP_CSS}{light}</style>")
    st.html(f"<script>{LOCALE_JS}</script>", unsafe_allow_javascript=True)
    ambient_background(hero=not st.session_state.get("platform_entered", False))
 
 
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
    colour, _ = BADGES.get(kind, ("muted", "Status label supplied by this page."))
    return f'<span class="aae-badge aae-badge-{colour}">{html.escape(str(kind))}</span>'
 
 
def show_badge(kind, extra=""):
    _, meaning = BADGES.get(kind, ("muted", "Status label supplied by this page."))
    st.markdown(
        f"{badge(kind)} <span style='color:{palette()['muted']};font-size:.85rem'>"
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

