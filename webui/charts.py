"""Styled bar charts for recorded experiment results (Altair, already a Streamlit dependency).

Colours come from ``webui.tokens``. Every chart states its title, axis titles and the
source of its numbers in the caption that the page writes next to it.
"""

import altair as alt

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
