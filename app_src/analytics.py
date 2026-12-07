"""Source-backed dashboard reads and charts; no model evaluation or training."""
import pandas as pd
import plotly.express as px
import streamlit as st
from .config import ROOT, LABELS
from .artifacts import load_metrics, check_hash
import json

COLORS = ['#245AE8', '#8B55C6', '#0A8273']


@st.cache_data
def dataset():
    metadata = json.loads((ROOT / 'results/metadata.json').read_text(encoding='utf-8'))
    check_hash(ROOT / 'data/raw/ai4i2020.csv', metadata['dataset']['sha256'])
    return pd.read_csv(ROOT / 'data/raw/ai4i2020.csv')


@st.cache_data
def metrics():
    return load_metrics(ROOT)


def comparison_chart(frame, columns, title):
    data = frame.copy()
    data['Model'] = data.model.map({'random_forest': 'Random Forest', 'svm': 'SVM', 'mlp': 'MLP_V1'})
    if len(columns) == 1:
        fig = px.bar(data, x=columns[0], y='Model', color='Model', orientation='h',
                     color_discrete_sequence=COLORS, text=columns[0], title=title)
        fig.update_traces(texttemplate='%{x:.3f}', textposition='auto')
        fig.update_layout(showlegend=False, height=300, xaxis=dict(range=[0, 1], title='Average Precision'),
                          yaxis_title=None, margin=dict(l=0,r=10,t=55,b=45), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        return fig
    data = data.melt(id_vars='Model', value_vars=columns, var_name='Metric', value_name='Score')
    data['Metric'] = data.Metric.replace({'pr_auc': 'Average Precision', 'roc_auc': 'ROC-AUC', 'f1': 'F1',
                                        'precision': 'Precision', 'recall': 'Recall', 'accuracy': 'Accuracy'})
    fig = px.bar(data, x='Score', y='Metric', color='Model', barmode='group', orientation='h',
                 color_discrete_sequence=COLORS, text='Score', title=title)
    fig.update_traces(texttemplate='%{x:.3f}', textposition='auto', hovertemplate='%{y}: %{x:.4f}<extra>%{fullData.name}</extra>')
    fig.update_layout(height=max(360, len(columns)*140+70), xaxis=dict(range=[0, 1.06], title=None),
                      yaxis_title=None, legend=dict(orientation='h', y=-.22, yanchor='top', title_text=''), margin=dict(l=0, r=12, t=65, b=90),
                      paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='#14243A'))
    return fig
