import streamlit as st

st.set_page_config(page_title="Real Results", layout="wide")

st.title("Real Results")
st.caption(
    "This page will show real outputs read from the experiments folder. "
    "Under construction."
)

tab_path, tab_log, tab_defense, tab_q, tab_compare = st.tabs(
    ["Path", "Event Log", "Defense Outcomes", "Q-Values", "Agent vs Baselines"]
)

with tab_path:
    st.info("Under construction")
with tab_log:
    st.info("Under construction")
with tab_defense:
    st.info("Under construction")
with tab_q:
    st.info("Under construction")
with tab_compare:
    st.info("Under construction")