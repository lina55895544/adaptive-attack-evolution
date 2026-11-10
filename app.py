"""Entry point for the Adaptive Attack Evolution platform.

Run from the project root:

    streamlit run app.py

The first screen is a landing page with a single button. The navigation and
sidebar appear after the button is pressed.
"""

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from webui.theme import inject_theme, logo_path, theme_selector  # noqa: E402

ENTERED_KEY = "platform_entered"
entered = st.session_state.get(ENTERED_KEY, False)

st.set_page_config(
    page_title="Adaptive Attack Evolution",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Network Map is intentionally omitted from platform navigation.
PAGES = [
    st.Page("pages/0_Overview.py", title="Overview", default=True, url_path="overview"),
    st.Page("pages/1_Simulation.py", title="Simulation", url_path="simulation"),
    st.Page("pages/3_Timeline_Analysis.py", title="Timeline & Analysis", url_path="timeline"),
    st.Page("pages/4_Real_Results.py", title="Real Results", url_path="results"),
    st.Page("pages/5_Method_Limitations.py", title="Method & Limitations", url_path="method"),
]

inject_theme()

if not entered:
    # Register navigation without showing it on the landing screen.
    st.navigation(PAGES, position="hidden")
    st.html(
        '<style>[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],'
        '[data-testid="stExpandSidebarButton"]{display:none !important;}</style>'
    )
    from webui.theme import landing_hero

    _, switch = st.columns([6, 1])
    theme_selector(switch)
    st.markdown(landing_hero(), unsafe_allow_html=True)
    left, _ = st.columns([1, 3])
    if left.button("Explore Platform", type="primary", width="stretch", key="enter_platform"):
        st.session_state[ENTERED_KEY] = True
        st.rerun()
    st.stop()

# Inside the platform the logo sits at the top of the sidebar.
st.logo(logo_path(), size="large")

navigation = st.navigation(PAGES, position="sidebar")
with st.sidebar:
    st.caption("Theme")
    theme_selector()

# Reopen the sidebar on desktop after leaving the hidden landing navigation.
st.html(
    """<script>
(function () {
  var tries = 0;
  var timer = setInterval(function () {
    var button = document.querySelector('[data-testid="stExpandSidebarButton"]');
    var sidebar = document.querySelector('[data-testid="stSidebar"]');
    if (sidebar) {
      var open = sidebar.getBoundingClientRect().width > 60;
      if (window.innerWidth > 760 && !open && button) { button.click(); }
      if (window.innerWidth <= 760 && open) {
        var close = document.querySelector('[data-testid="stSidebarCollapseButton"] button');
        if (close) { close.click(); }
      }
      clearInterval(timer);
    }
    if (++tries > 200) { clearInterval(timer); }
  }, 150);
})();
</script>""",
    unsafe_allow_javascript=True,
)
navigation.run()
