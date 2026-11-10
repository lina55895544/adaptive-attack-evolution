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
   "bg": "#F8F7F4",
"bg_2": "#F0F0ED",
"card": "#FFFFFF",
   "elevated": "#FAFAF8",
    "input": "#FFFFFF",
    "sidebar": "#F3F2EF",

    "border": "#DCE3EF",
    "border_strong": "#C5D2E6",

    "text": "#010D24",
    "muted": "#10006C",
    "subtle": "#71809A",
    "inactive": "#A5B2C8",

    "primary": "#456BD0",
    "primary_hover": "#3659BA",
    "primary_soft": "rgba(69, 107, 208, 0.10)",

    "secondary": "#2789A5",
    "secondary_soft": "rgba(39, 137, 165, 0.10)",

    "violet": "#8C83C9",
    "violet_soft": "rgba(140, 131, 201, 0.10)",

    "magenta": "#A66BAF",
    "magenta_soft": "rgba(166, 107, 175, 0.10)",

    "success": "#2F8F6F",
    "success_soft": "rgba(47, 143, 111, 0.10)",

    "warning": "#B0701F",
    "warning_soft": "rgba(176, 112, 31, 0.10)",

    "error": "#CC4A63",
    "error_soft": "rgba(204, 74, 99, 0.09)",

  "grid": "rgba(69, 107, 208, 0.10)",
    "hover": "#ECEFEB",
    "header_fade": "rgba(248, 247, 244, 0)",

    "shadow": (
        "0 1px 3px rgba(38, 54, 83, 0.06), "
        "0 12px 26px -16px rgba(38, 54, 83, 0.20)"
    ),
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
