"""Static, conceptual diagrams (inline SVG). Nothing here shows run data.

Colours come from ``webui.tokens``. Every SVG id is prefixed, so several diagrams on one
page never collide. Motion is CSS and is switched off under reduced motion.
"""

import html

from webui.tokens import palette

_CSS = """
.aae-diag{width:100%;height:auto;display:block;overflow:visible;}
.aae-diag .box{fill:var(--card);stroke:var(--border-strong);stroke-width:1.2;}
.aae-diag .box.hi{stroke:var(--secondary);}
.aae-diag .box.amber{stroke:var(--warning);}
.aae-diag .box.green{stroke:var(--success);}
.aae-diag .box.violet{stroke:var(--violet);}
.aae-diag .t{fill:var(--text);font-size:14px;font-weight:600;}
.aae-diag .s{fill:var(--muted);font-size:11.5px;}
.aae-diag .tag{fill:var(--subtle);font-size:10.5px;letter-spacing:.08em;}
.aae-diag .link{fill:none;stroke:var(--border-strong);stroke-width:1.4;}
.aae-diag .link.live{stroke:var(--secondary);stroke-dasharray:6 6;animation:aae-flow 1.6s linear infinite;}
.aae-diag .arrowhead{fill:var(--border-strong);}
.aae-diag .signal{fill:var(--secondary);}
@keyframes aae-flow{to{stroke-dashoffset:-24;}}
@media (prefers-reduced-motion:reduce){.aae-diag .link.live{animation:none;}.aae-diag .signal{display:none;}}
"""


def _defs(prefix):
    return (
        f'<defs><marker id="{prefix}-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
        f'markerHeight="7" orient="auto"><path class="arrowhead" d="M0,0 L10,5 L0,10 z"/></marker></defs>'
    )


def feedback_loop_svg(prefix="loop"):
    """Four steps on a loop. The arrows move; a signal travels the loop."""
    nodes = [
        (150, 60, "Attempt", "The agent picks a route", "hi"),
        (430, 60, "Defensive feedback", "Sensors detect or block", "green"),
        (430, 170, "Reward and Q-update", "Recorded reward updates the value", "amber"),
        (150, 170, "Next decision", "Values shape the next choice", "violet"),
    ]
    w, h = 220, 70
    path_d = "M150 95 L430 95 L430 205 L150 205 Z"
    parts = [_defs(prefix)]
    parts.append(f'<path id="{prefix}-loop" class="link live" d="{path_d}" fill="none"/>')
    parts.append(
        f'<circle class="signal" r="5"><animateMotion dur="7s" repeatCount="indefinite">'
        f'<mpath href="#{prefix}-loop"/></animateMotion></circle>'
    )
    for x, y, title, sub, tone in nodes:
        parts.append(
            f'<rect class="box {tone}" x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="12"/>'
            f'<text class="t" x="{x}" y="{y - 4}" text-anchor="middle">{html.escape(title)}</text>'
            f'<text class="s" x="{x}" y="{y + 16}" text-anchor="middle">{html.escape(sub)}</text>'
        )
    parts.append('<text class="tag" x="290" y="18" text-anchor="middle">CONCEPTUAL · NOT A RUN</text>')
    return (
        f'<svg class="aae-diag" viewBox="0 0 580 250" role="img" aria-label="Feedback loop: attempt, '
        f'defensive feedback, reward and Q-update, next decision, back to attempt">'
        + "".join(parts)
        + "</svg>"
    )


def pipeline_svg(prefix="pipe"):
    """Training, attack evolution and evaluation, as three connected stages."""
    stages = [
        ("Training", "src/training.py", "Q-learning over the three training scenarios; exploration decays from 1.0 to 0.05.", "training_∗/", "hi"),
        ("Attack evolution", "src/attack_evolution.py", "Repeated attempts against one scenario from the trained table. Each transition updates the value it used.", "attack_evolution/", "amber"),
        ("Evaluation", "src/evaluate_agent.py", "Greedy policies on held-out scenarios, compared with Random and Fixed. No table is updated.", "evaluation_∗/", "green"),
    ]
    parts = [_defs(prefix)]
    bw, gap, top = 200, 40, 20
    for i, (title, module, text, folder, tone) in enumerate(stages):
        x = 10 + i * (bw + gap)
        parts.append(
            f'<rect class="box {tone}" x="{x}" y="{top}" width="{bw}" height="210" rx="12"/>'
            f'<text class="tag" x="{x + 14}" y="{top + 26}">STAGE {i + 1}</text>'
            f'<text class="t" x="{x + 14}" y="{top + 52}">{html.escape(title)}</text>'
            f'<text class="s" x="{x + 14}" y="{top + 72}">{html.escape(module)}</text>'
        )
        for j, line in enumerate(_wrap(text, 30)):
            parts.append(f'<text class="s" x="{x + 14}" y="{top + 100 + j * 16}">{html.escape(line)}</text>')
        parts.append(
            f'<text class="s" x="{x + 14}" y="{top + 190}">output: <tspan style="fill:var(--text)">{html.escape(folder)}</tspan></text>'
        )
        if i < len(stages) - 1:
            ax = x + bw + 4
            parts.append(
                f'<line class="link" x1="{ax}" y1="{top + 105}" x2="{ax + gap - 8}" y2="{top + 105}" '
                f'marker-end="url(#{prefix}-arr)"/>'
            )
    return (
        f'<svg class="aae-diag" viewBox="0 0 {3 * bw + 2 * gap + 20} 250" role="img" '
        f'aria-label="Three stages: training, attack evolution, evaluation">' + "".join(parts) + "</svg>"
    )


def _wrap(text, width):
    words, lines, line = text.split(), [], ""
    for word in words:
        if len(line) + len(word) + 1 > width:
            lines.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    if line:
        lines.append(line)
    return lines


def evidence_strip(items):
    """Horizontal strip that separates four kinds of claim. Each item: (label, question, answer)."""
    cells = "".join(
        f'<div class="aae-stage"><div class="aae-stage-n">{i + 1:02d}</div>'
        f'<div class="aae-stage-l">{html.escape(label)}</div>'
        f'<div class="aae-stage-q">{html.escape(question)}</div>'
        f'<div class="aae-stage-a">{html.escape(answer)}</div></div>'
        for i, (label, question, answer) in enumerate(items)
    )
    return f'<div class="aae-strip">{cells}</div>'


STRIP_CSS = """
.aae-strip{display:grid;grid-template-columns:repeat(4,1fr);gap:0;border:1px solid var(--border);border-radius:12px;overflow:hidden;background:var(--card);}
.aae-stage{padding:14px 16px;border-right:1px solid var(--border);min-width:0;}
.aae-stage:last-child{border-right:none;}
.aae-stage-n{font-family:"JetBrains Mono",monospace;font-size:.72rem;color:var(--subtle);}
.aae-stage-l{font-weight:650;font-size:.95rem;margin:4px 0 6px;}
.aae-stage-q{color:var(--muted);font-size:.8rem;line-height:1.45;}
.aae-stage-a{color:var(--text);font-size:.84rem;line-height:1.5;margin-top:8px;padding-top:8px;border-top:1px dashed var(--border);}
@media (max-width:900px){.aae-strip{grid-template-columns:1fr 1fr;}.aae-stage:nth-child(2){border-right:none;}.aae-stage:nth-child(-n+2){border-bottom:1px solid var(--border);}}
@media (max-width:560px){.aae-strip{grid-template-columns:1fr;}.aae-stage{border-right:none;border-bottom:1px solid var(--border);}}
"""
