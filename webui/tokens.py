"""Design tokens: the single source of colour, shape and motion values.

Every page, component and the network map read their colours from here, so the
palette is defined once. Changing a value here changes the whole interface.
Two palettes, ``DARK`` (default) and ``LIGHT``, share the same keys. The session's
choice lives in ``st.session_state[THEME_STATE_KEY]``; ``palette()`` returns the
active one. ``.streamlit/config.toml`` repeats the dark values for the first paint.

Semantic roles (the meaning is the same on every page):

* primary (electric blue) - primary actions, selected navigation, focus, active path
* secondary (cyan)        - current node, selected event, live signal
* violet                  - analytical overlays and secondary route information
* magenta                 - reserved accent for the landing title and hero highlights
* success (green)         - verified defense outcome or verified goal (destination reached)
* warning (amber)         - learning: Q-value updates, reward changes, strategy changes
* error (coral)           - blocked transitions, blocked targets, critical outcomes
* muted                   - inactive structure and secondary text

A colour must never imply a result that the simulation did not produce.
"""

DARK = {
    "bg": "#070A12",
    "bg_2": "#0B1020",
    "card": "#111827",
    "elevated": "#161E2D",
    "input": "#0D1420",
    "sidebar": "#0B1020",
    "border": "#263247",
    "border_strong": "#34415A",
    "text": "#F3F4F6",
    "muted": "#9CA3AF",
    "subtle": "#6B7280",
    "inactive": "#4B5563",
    "primary": "#60A5FA",
    "primary_hover": "#93C5FD",
    "primary_soft": "rgba(96, 165, 250, 0.14)",
    "secondary": "#22D3EE",
    "secondary_soft": "rgba(34, 211, 238, 0.12)",
    "violet": "#8B5CF6",
    "violet_soft": "rgba(139, 92, 246, 0.14)",
    "magenta": "#D946EF",
    "magenta_soft": "rgba(217, 70, 239, 0.12)",
    "success": "#34D399",
    "success_soft": "rgba(52, 211, 153, 0.12)",
    "warning": "#FBBF24",
    "warning_soft": "rgba(251, 191, 36, 0.12)",
    "error": "#FB7185",
    "error_soft": "rgba(251, 113, 133, 0.12)",
    "grid": "rgba(148, 163, 184, 0.06)",
    "hover": "#222B3D",
    "header_fade": "rgba(7, 10, 18, 0)",
    "shadow": "0 1px 2px rgba(0, 0, 0, 0.4), 0 10px 24px -14px rgba(0, 0, 0, 0.6)",
}
LIGHT = {
    "bg": "#F5F7FB",
    "bg_2": "#EDF1F7",
    "card": "#FFFFFF",
    "elevated": "#F8FAFD",
    "input": "#FFFFFF",
    "sidebar": "#F0F3F8",
    "border": "#D9E1EC",
    "border_strong": "#B9C7D9",
    "text": "#17243A",
    "muted": "#43536B",
    "subtle": "#63748C",
    "inactive": "#8998AB",
    "primary": "#355FC4",
    "primary_hover": "#294FA9",
    "primary_soft": "rgba(53, 95, 196, 0.11)",
    "secondary": "#087E98",
    "secondary_soft": "rgba(8, 126, 152, 0.11)",
    "violet": "#6953B8",
    "violet_soft": "rgba(105, 83, 184, 0.11)",
    "magenta": "#A64C91",
    "magenta_soft": "rgba(166, 76, 145, 0.10)",
    "success": "#16734F",
    "success_soft": "rgba(22, 115, 79, 0.10)",
    "warning": "#925700",
    "warning_soft": "rgba(146, 87, 0, 0.11)",
    "error": "#B9364C",
    "error_soft": "rgba(185, 54, 76, 0.10)",
    "grid": "rgba(72, 97, 133, 0.08)",
    "hover": "#E8EDF5",
    "header_fade": "rgba(245, 247, 251, 0)",
    "shadow": "0 1px 3px rgba(29, 48, 77, 0.06), 0 12px 26px -16px rgba(29, 48, 77, 0.18)",
}




PALETTES = {"dark": DARK, "light": LIGHT}
DEFAULT_MODE = "dark"
THEME_STATE_KEY = "ui_theme"

# The dark palette under its historical name, for code that needs a fixed palette.
PALETTE = DARK


def current_mode():
    """'dark' or 'light' for the current Streamlit session (dark outside a session)."""
    try:
        import streamlit as st
        from streamlit import runtime

        mode = (st.session_state.get(THEME_STATE_KEY, DEFAULT_MODE)
                if runtime.exists() else DEFAULT_MODE)
    except Exception:  # pragma: no cover - no Streamlit runtime
        mode = DEFAULT_MODE
    return mode if mode in PALETTES else DEFAULT_MODE


def palette(mode=None):
    """Palette of the given mode, or of the current session."""
    return PALETTES[mode or current_mode()]


def chart_colors(mode=None):
    p = palette(mode)
    return [p["primary"], p["secondary"], p["violet"], p["success"], p["warning"], p["error"]]


# Series colours for charts, in order (dark palette). Use chart_colors() for the
# current theme.
CHART_COLORS = chart_colors("dark")

RADIUS = {"control": "8px", "card": "12px", "pill": "999px"}
SHADOW = DARK["shadow"]
MOTION = "150ms ease"
