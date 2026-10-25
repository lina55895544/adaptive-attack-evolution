"""Design tokens: the single source of colour, shape and motion values.

Every page, component and the network map read their colours from here, so the
palette is defined once. Changing a value here changes the whole interface.
``.streamlit/config.toml`` repeats the main values; keep them in step.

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

PALETTE = {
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
}

# Series colours for charts, in order. Categorical data uses these.
CHART_COLORS = [
    PALETTE["primary"],
    PALETTE["secondary"],
    PALETTE["violet"],
    PALETTE["success"],
    PALETTE["warning"],
    PALETTE["error"],
]

RADIUS = {"control": "8px", "card": "12px", "pill": "999px"}
SHADOW = "0 1px 2px rgba(0, 0, 0, 0.4), 0 10px 24px -14px rgba(0, 0, 0, 0.6)"
MOTION = "150ms ease"
