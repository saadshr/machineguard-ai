"""Local-only MachineGuard application entrypoint."""
import streamlit as st
from app_src.config import ROOT

st.set_page_config(page_icon=':material/precision_manufacturing:', layout='wide', initial_sidebar_state=240)
st.html('<style>' + (ROOT / 'assets/styles.css').read_text(encoding='utf-8') + '</style>')
with st.sidebar:
    st.markdown('**⬡ MachineGuard AI**')
    st.caption('INDUSTRIAL ANALYTICS')
navigation = st.navigation([
    st.Page('pages/1_Overview.py', title='Overview', icon=':material/dashboard:', default=True),
    st.Page('pages/2_Predict_Machine_Failure.py', title='Predict Machine Failure', icon=':material/analytics:'),
    st.Page('pages/3_Model_Performance.py', title='Model Performance', icon=':material/compare_arrows:'),
    st.Page('pages/4_About_Project.py', title='About Project', icon=':material/info:'),
])
with st.sidebar:
    st.badge('Research workspace', icon=':material/science:', color='blue')
    st.caption('AI4I 2020 · Synthetic benchmark\n\nLocal inference. No live machine connection.')
navigation.run()
