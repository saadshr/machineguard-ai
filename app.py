"""Local-only MachineGuard application entrypoint."""
import streamlit as st
from app_src.config import ROOT

st.set_page_config(page_icon=':material/precision_manufacturing:', layout='wide', initial_sidebar_state=252)
st.html('<style>' + (ROOT / 'assets/styles.css').read_text(encoding='utf-8') + '</style>')
st.logo(str(ROOT / 'assets/machineguard-wordmark.svg'), size=40,
        icon_image=str(ROOT / 'assets/machineguard-mark.svg'), icon_size=30)
pages = [
    st.Page('pages/1_Overview.py', title='Overview', icon=':material/dashboard:', default=True),
    st.Page('pages/2_Predict_Machine_Failure.py', title='Predict Machine Failure', icon=':material/analytics:'),
    st.Page('pages/3_Model_Performance.py', title='Model Performance', icon=':material/compare_arrows:'),
    st.Page('pages/4_About_Project.py', title='About Project', icon=':material/info:'),
]
navigation = st.navigation(pages, position='hidden')
with st.sidebar:
    with st.container(key='mg_navigation'):
        st.html('<div class="mg-nav-label">WORKSPACE</div>')
        for index, page in enumerate(pages):
            key = 'mg_nav_active' if page.title == navigation.title else f'mg_nav_{index}'
            with st.container(key=key):
                st.page_link(page, label=page.title, icon=page.icon, width='stretch')
    with st.container(key='mg_sidebar_context'):
        st.html('<div class="mg-nav-label">RESEARCH ENVIRONMENT</div>')
        st.markdown('**AI4I 2020** · Synthetic benchmark')
        st.caption('Three independent models.\n\nLocal inference. No live machine connection.')
        st.badge('Academic demonstration', icon=':material/science:', color='green')
with st.container(key='mg_workspace'):
    navigation.run()
