"""Local-only MachineGuard application entrypoint."""
import streamlit as st
from app_src.config import ROOT

st.set_page_config(page_title='MachineGuard AI', page_icon=':material/precision_manufacturing:', layout='wide')
st.html('<style>' + (ROOT / 'assets/styles.css').read_text(encoding='utf-8') + '</style>')
with st.sidebar:
    st.markdown('## ⬡ MachineGuard AI')
    st.caption('Intelligent Industrial Predictive Maintenance')
    st.divider()
navigation = st.navigation([
    st.Page('pages/1_Overview.py', title='Overview', icon=':material/dashboard:', default=True),
    st.Page('pages/2_Predict_Machine_Failure.py', title='Predict Machine Failure', icon=':material/analytics:'),
    st.Page('pages/3_Model_Performance.py', title='Model Performance', icon=':material/compare_arrows:'),
    st.Page('pages/4_About_Project.py', title='About Project', icon=':material/info:'),
])
with st.sidebar:
    st.divider()
    st.caption('ACADEMIC DEMONSTRATION\n\nSynthetic AI4I 2020 data. Local inference; no machine monitoring connection.')
navigation.run()
