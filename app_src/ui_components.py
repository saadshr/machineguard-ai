"""Shared presentation primitives, with native accessible Streamlit controls."""
import streamlit as st
from html import escape
from .config import ROOT


def heading(eyebrow, title, description):
    with st.container(key='mg_page_header'):
        st.html(f'<div class="mg-eyebrow"><span class="mg-brand-chip">MG</span>{escape(eyebrow)}<span class="mg-series">RESEARCH SERIES / AI4I 2020</span></div>')
        st.title(title)
        st.html(f'<p class="mg-lead">{escape(description)}</p>')


def panel(key, tone='default'):
    """Native panel with an explicit, app-owned styling hook."""
    return st.container(key=f'mg_panel_{tone}_{key}', border=False)


def note(text):
    """Readable author notes without the native caption's inherited opacity."""
    st.html('<p class="mg-note">' + escape(str(text)).replace('\n', '<br>') + '</p>')


def context(text):
    st.html(f'<div class="mg-context">{escape(text)}</div>')


def chart(value, alt, key):
    # Native text wraps on narrow screens; Plotly's SVG titles do not.
    if value.layout.title.text:
        st.markdown('**' + value.layout.title.text + '**')
        value.update_layout(title=None, margin_t=20)
    value.update_layout(font=dict(family='Arial, sans-serif', color='#193B40'),
                        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    value.update_xaxes(gridcolor='#E3ECE8')
    value.update_yaxes(gridcolor='#E3ECE8')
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
