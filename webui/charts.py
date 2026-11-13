"""Styled bar charts for recorded experiment results (Altair, already a Streamlit dependency).

Colours come from ``webui.tokens``. Every chart states its title, axis titles and the
source of its numbers in the caption that the page writes next to it.
"""

import altair as alt
import pandas as pd
from src.timeline import decision_events

from webui.tokens import palette

CHART_FONT = "Segoe UI, Inter, system-ui, sans-serif"


def policy_colours(names):
    """Fixed colour per policy family, so the same policy looks the same everywhere."""
    colours = {}
    for name in names:
        lowered = str(name).lower()
        if "random" in lowered:
            colours[name] = palette()["subtle"]
        elif "fixed" in lowered:
            colours[name] = palette()["violet"]
        elif "q" in lowered:
            colours[name] = palette()["primary"]
        else:
            colours[name] = palette()["secondary"]
    return colours


def outcome_colours():
    """Colour per defense outcome, for the current theme."""
    p = palette()
    return {"NOT_DETECTED": p["subtle"], "DETECTED": p["violet"], "BLOCKED": p["error"]}


OUTCOME_COLOURS = outcome_colours()


def _style(chart):
    # Fill the card width, so charts shrink on phones instead of clipping.
    chart = chart.properties(width="container")
    return (
        chart.configure_view(strokeWidth=0, fill=None)
        .configure_axis(
            labelColor=palette()["muted"], titleColor=palette()["muted"],
            gridColor=palette()["border"], domainColor=palette()["border_strong"],
            labelFont=CHART_FONT, titleFont=CHART_FONT, labelFontSize=12, titleFontSize=12,
            titlePadding=10,
        )
        .configure_title(color=palette()["text"], font=CHART_FONT, fontSize=14, anchor="start", offset=12)
        .configure(background="transparent")
    )


def bar_chart(frame, category, value, colours, title, value_title, category_title,
              error=None, value_format=".2f", height=280):
    """Vertical bars with value labels. ``error`` names a column of +/- spread (optional)."""
    data = frame.copy()
    order = list(data[category])
    scale = alt.Scale(domain=order, range=[colours.get(name, palette()["secondary"]) for name in order])
    x = alt.X(f"{category}:N", sort=order, title=category_title, axis=alt.Axis(labelAngle=0, labelLimit=180))
    y = alt.Y(f"{value}:Q", title=value_title)
    color = alt.Color(f"{category}:N", scale=scale, legend=None)
    base = alt.Chart(data).encode(x=x, y=y, color=color, tooltip=[
        alt.Tooltip(f"{category}:N", title=category_title),
        alt.Tooltip(f"{value}:Q", title=value_title, format=value_format),
    ])
    layers = [base.mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=54)]
    if error and error in data.columns:
        data["_lo"] = data[value] - data[error]
        data["_hi"] = data[value] + data[error]
        whisker = alt.Chart(data).encode(
            x=alt.X(f"{category}:N", sort=order),
            y=alt.Y("_lo:Q", title=value_title),
            y2="_hi:Q",
        )
        layers.append(whisker.mark_rule(color=palette()["muted"], strokeWidth=1.4))
    labels = alt.Chart(data).mark_text(dy=-10, color=palette()["text"], fontSize=12, font=CHART_FONT, fontWeight=600).encode(
        x=alt.X(f"{category}:N", sort=order), y=f"{value}:Q",
        text=alt.Text(f"{value}:Q", format=value_format),
    )
    layers.append(labels)
    chart = alt.layer(*layers).properties(title=title, height=height)
    return _style(chart)


def grouped_hbar(frame, category, series, value, colours, title, category_title, value_title,
                 value_format=".2f"):
    """Horizontal bars: one group per category (a Q-table state), one bar per series (an action).

    Horizontal bars keep long labels readable on narrow screens, which a heatmap does not.
    """
    n_categories = frame[category].nunique()
    height = min(640, max(200, 30 * n_categories * max(1, frame[series].nunique()) // 2 + 60))
    order_c = list(dict.fromkeys(frame[category]))
    order_s = list(dict.fromkeys(frame[series]))
    scale = alt.Scale(domain=order_s, range=[colours.get(name, palette()["secondary"]) for name in order_s])
    base = alt.Chart(frame).encode(
        y=alt.Y(f"{category}:N", sort=order_c, title=category_title,
                axis=alt.Axis(labelLimit=260, labelAlign="right")),
        yOffset=alt.YOffset(f"{series}:N", sort=order_s),
        x=alt.X(f"{value}:Q", title=value_title),
        color=alt.Color(f"{series}:N", scale=scale, legend=alt.Legend(
            orient="bottom", columns=3, labelLimit=160, labelColor=palette()["muted"], titleColor=palette()["muted"],
            labelFont=CHART_FONT, title=None)),
        tooltip=[alt.Tooltip(f"{category}:N", title=category_title), alt.Tooltip(f"{series}:N"),
                 alt.Tooltip(f"{value}:Q", title=value_title, format=value_format)],
    )
    bars = base.mark_bar(cornerRadiusEnd=3, height=10)
    labels = alt.Chart(frame).mark_text(align="left", dx=5, font=CHART_FONT, fontWeight=600,
                                        color=palette()["text"], fontSize=11).encode(
        y=alt.Y(f"{category}:N", sort=order_c), yOffset=alt.YOffset(f"{series}:N", sort=order_s),
        x=alt.X(f"{value}:Q"), text=alt.Text(f"{value}:Q", format=value_format),
    )
    return _style(alt.layer(bars, labels).properties(title=title, height=height))


def line_chart(frame, x, y, series, colours, title, x_title, y_title, height=280):
    """Lines in long format: one row per (x, series). Colours are fixed per series name."""
    order = list(dict.fromkeys(frame[series]))
    scale = alt.Scale(domain=order, range=[colours.get(name, palette()["secondary"]) for name in order])
    base = alt.Chart(frame).encode(
        x=alt.X(f"{x}:Q", title=x_title, axis=alt.Axis(tickMinStep=1)),
        y=alt.Y(f"{y}:Q", title=y_title, scale=alt.Scale(zero=False)),
        color=alt.Color(f"{series}:N", scale=scale, legend=alt.Legend(
            orient="bottom", columns=3, labelLimit=160, labelColor=palette()["muted"],
            titleColor=palette()["muted"], labelFont=CHART_FONT, title=None, symbolType="stroke")),
        tooltip=[alt.Tooltip(f"{series}:N"), alt.Tooltip(f"{x}:Q", title=x_title),
                 alt.Tooltip(f"{y}:Q", title=y_title, format=".3f")],
    )
    lines = base.mark_line(strokeWidth=2, interpolate="monotone")
    points = base.mark_circle(size=34, opacity=0.9)
    return _style(alt.layer(lines, points).properties(title=title, height=height))


def attack_activity_chart(frame, events, colours, title="Recorded attack activity"):
    """Cumulative movement/detection/block/Q lines with event-index annotations."""
    line_data = alt.Chart(frame).encode(
        x=alt.X("event_index:Q", title="Recorded event index",
                axis=alt.Axis(tickMinStep=1)),
        y=alt.Y("count:Q", title="Cumulative recorded events",
                scale=alt.Scale(zero=True)),
        color=alt.Color("series:N", scale=alt.Scale(
            domain=list(colours), range=list(colours.values()),
        ), legend=alt.Legend(orient="bottom", columns=2, title=None)),
        tooltip=[alt.Tooltip("series:N"),
                 alt.Tooltip("event_index:Q", title="Recorded event index"),
                 alt.Tooltip("count:Q", title="Cumulative events", format=",.0f")],
    )
    lines = line_data.mark_line(strokeWidth=2.2, interpolate="monotone")
    points = line_data.mark_circle(size=35, opacity=.9)

    markers = []
    for event in decision_events(events):
        index = event.get("event_index", event.get("sequence_number"))
        if index is None:
            continue
        if event.get("detected"):
            markers.append({"event_index": index, "marker": "Detection",
                            "attempt": event.get("attempt"),
                            "transition": f"{event.get('from_node', '?')} → {event.get('to_node', '?')}",
                            "detail": "Detected response; movement may still be allowed"})
        if event.get("outcome") == "BLOCKED":
            markers.append({"event_index": index, "marker": "Block",
                            "attempt": event.get("attempt"),
                            "transition": f"{event.get('from_node', '?')} → {event.get('to_node', '?')}",
                            "detail": "Blocked; attacker stayed at the source"})
    for event in events:
        if event.get("event_type") == "attempt_end" and event.get("reached_database"):
            markers.append({
                "event_index": event.get("event_index", event.get("sequence_number")),
                "marker": "Database reached", "attempt": event.get("attempt"),
                "transition": "Database", "detail": "Recorded terminal success",
            })
    chart = alt.layer(lines, points)
    if markers:
        marker_frame = pd.DataFrame(markers)
        marker_colors = {
            "Detection": palette()["warning"],
            "Block": palette()["error"],
            "Database reached": palette()["success"],
        }
        rule = alt.Chart(marker_frame).mark_rule(strokeWidth=1.4, opacity=.68).encode(
            x=alt.X("event_index:Q", title="Recorded event index"),
            color=alt.Color("marker:N", scale=alt.Scale(
                domain=list(marker_colors), range=list(marker_colors.values()),
            ), legend=alt.Legend(orient="bottom", title="Event markers")),
            tooltip=[alt.Tooltip("marker:N", title="Recorded event"),
                     alt.Tooltip("event_index:Q", title="Recorded event index"),
                     alt.Tooltip("attempt:Q", title="Attempt"),
                     alt.Tooltip("transition:N", title="Transition"),
                     alt.Tooltip("detail:N", title="Recorded outcome")],
        )
        chart = alt.layer(lines, points, rule)
    return _style(chart.properties(title=title, height=280).resolve_scale(color="independent"))


def grouped_bar(frame, group, series, value, colours, title, group_title, value_title,
                tooltip_extra=(), value_format=".2f", height=260):
    """Bars side by side per group (e.g. sensor), one bar per series (configured vs observed)."""
    order_g = list(dict.fromkeys(frame[group]))
    order_s = list(dict.fromkeys(frame[series]))
    scale = alt.Scale(domain=order_s, range=[colours.get(name, palette()["secondary"]) for name in order_s])
    tips = [alt.Tooltip(f"{group}:N", title=group_title), alt.Tooltip(f"{series}:N"),
            alt.Tooltip(f"{value}:Q", title=value_title, format=value_format)]
    tips += [alt.Tooltip(c) for c in tooltip_extra]
    base = alt.Chart(frame).encode(
        x=alt.X(f"{group}:N", sort=order_g, title=group_title, axis=alt.Axis(labelAngle=0)),
        xOffset=alt.XOffset(f"{series}:N", sort=order_s),
        y=alt.Y(f"{value}:Q", title=value_title, scale=alt.Scale(domain=[0, 1])),
        color=alt.Color(f"{series}:N", scale=scale, legend=alt.Legend(
            orient="bottom", labelColor=palette()["muted"], titleColor=palette()["muted"],
            labelFont=CHART_FONT, title=None)),
        tooltip=tips,
    )
    bars = base.mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3, width=26)
    labels = alt.Chart(frame).mark_text(dy=-8, font=CHART_FONT, fontWeight=600, color=palette()["text"]).encode(
        x=alt.X(f"{group}:N", sort=order_g), xOffset=alt.XOffset(f"{series}:N", sort=order_s),
        y=alt.Y(f"{value}:Q"), text=alt.Text(f"{value}:Q", format=value_format),
    )
    return _style(alt.layer(bars, labels).properties(title=title, height=height))


def q_dumbbell_chart(frame, title="Recorded Q values before and after updates"):
    """Paired before/after Q observations, one row per recorded update."""
    if frame.empty:
        return None
    data = frame.copy()
    data["update"] = data.apply(
        lambda row: f"Event #{row['event_index']} · {row.get('action_label', row.get('action', 'action'))}",
        axis=1,
    )
    order = list(data["update"])
    rule = alt.Chart(data).mark_rule(color=palette()["border_strong"], strokeWidth=2).encode(
        x=alt.X("q_before:Q", title="Q value"),
        x2="q_after:Q",
        y=alt.Y("update:N", sort=order, title="Recorded update",
                axis=alt.Axis(labelLimit=230)),
        tooltip=[alt.Tooltip("event_index:Q", title="Event index"),
                 alt.Tooltip("action:N", title="Original action ID"),
                 alt.Tooltip("outcome:N", title="Recorded outcome"),
                 alt.Tooltip("reward:Q", title="Recorded reward"),
                 alt.Tooltip("q_before:Q", title="Q before", format=".4f"),
                 alt.Tooltip("q_after:Q", title="Q after", format=".4f")],
    )
    long = data.melt(
        id_vars=["event_index", "update", "action", "outcome", "reward"],
        value_vars=["q_before", "q_after"], var_name="stage", value_name="q_value",
    )
    long["stage"] = long["stage"].map({"q_before": "Before", "q_after": "After"})
    colors = {"Before": palette()["muted"], "After": palette()["primary"]}
    points = alt.Chart(long).mark_circle(size=58, stroke=palette()["bg"], strokeWidth=1).encode(
        x=alt.X("q_value:Q", title="Q value"),
        y=alt.Y("update:N", sort=order, title="Recorded update",
                axis=alt.Axis(labelLimit=230)),
        color=alt.Color("stage:N", scale=alt.Scale(domain=list(colors), range=list(colors.values())),
                        legend=alt.Legend(orient="bottom", title=None)),
        tooltip=[alt.Tooltip("event_index:Q", title="Event index"),
                 alt.Tooltip("action:N", title="Original action ID"),
                 alt.Tooltip("outcome:N", title="Recorded outcome"),
                 alt.Tooltip("reward:Q", title="Recorded reward"),
                 alt.Tooltip("stage:N"),
                 alt.Tooltip("q_value:Q", title="Q value", format=".4f")],
    )
    height = min(480, max(150, 26 * len(data)))
    return _style(alt.layer(rule, points).properties(title=title, height=height))
