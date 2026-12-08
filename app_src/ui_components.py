"""Shared presentation primitives, with native accessible Streamlit controls."""
import streamlit as st
from html import escape
from .config import ROOT


def heading(eyebrow, title, description):
    st.html(f'<div class="mg-eyebrow">{escape(eyebrow)}</div>')
    st.title(title)
    st.html(f'<p class="mg-lead">{escape(description)}</p>')


def context(text):
    st.html(f'<div class="mg-context">{escape(text)}</div>')


def chart(value, alt, key):
    # Native text wraps on narrow screens; Plotly's SVG titles do not.
    if value.layout.title.text:
        st.markdown('**' + value.layout.title.text + '**')
        value.update_layout(title=None, margin_t=20)
    st.plotly_chart(value, width='stretch', theme=None, key=key, alt=alt,
                    config={'displayModeBar': False, 'scrollZoom': False, 'responsive': True})


def pipeline():
    stages = [('01 / INPUT', '6 raw measurements'), ('02 / TRANSFORM', 'Saved scaler + L/M/H'),
              ('03 / INFERENCE', '8 features · RF / SVM / MLP'), ('04 / DECISION', 'Independent thresholds')]
    st.html('<div class="mg-flow">' + ''.join(f'<span><b>{a}</b>{b}</span>' for a, b in stages) + '</div>')


def figure(filename, caption):
    path = ROOT / 'results/figures' / filename
    if path.is_file():
        st.image(str(path), caption=caption, width='stretch', alt=caption)
    else:
        st.warning(f'Figure unavailable: {filename}. The historical data has not been replaced.')


def footer():
    st.html('<div class="mg-footer">MachineGuard AI · AI4I 2020 · Research demonstration, not an industrial safety system.</div>')
