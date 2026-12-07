"""Shared presentation primitives, with native accessible Streamlit controls."""
import streamlit as st
from .config import ROOT


def heading(eyebrow, title, description):
    st.html(f'<div class="mg-eyebrow">{eyebrow}</div>')
    st.title(title)
    st.html(f'<p class="mg-lead">{description}</p>')


def figure(filename, caption):
    path = ROOT / 'results/figures' / filename
    if path.is_file():
        st.image(str(path), caption=caption, width='stretch', alt=caption)
    else:
        st.warning(f'Figure unavailable: {filename}. The historical data has not been replaced.')


def footer():
    st.html('<div class="mg-footer">MachineGuard AI · AI4I 2020 · Research demonstration, not an industrial safety system.</div>')
