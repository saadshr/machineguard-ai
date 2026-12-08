"""Read-only analytical transforms and Plotly figures for the shared benchmark."""
import json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sklearn.metrics import (roc_curve, precision_recall_curve, average_precision_score,
                             roc_auc_score, confusion_matrix)
from .config import ROOT, LABELS, RAW_FEATURES
from .artifacts import load_metrics, check_hash, cached_artifacts, threshold

COLORS = ['#176B87', '#80539B', '#AB5815']
MODEL_COLORS = dict(zip(LABELS, COLORS))
SHORT = {'random_forest': 'Random Forest', 'svm': 'SVM', 'mlp': 'MLP V1'}
NORMAL, FAILURE = '#526D82', '#B34835'


def style(fig, title, height=330):
    fig.update_layout(title=dict(text=title, font=dict(size=15), x=0), height=height,
        font=dict(family='Arial, sans-serif', size=12, color='#172B40'),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=12, r=18, t=54, b=45),
        legend=dict(orientation='h', y=-.25, yanchor='top', x=0, title_text=''),
        hoverlabel=dict(bgcolor='#FFFFFF', font_color='#172B40'),
        dragmode=False)
    fig.update_xaxes(showline=False, gridcolor='#DFE6EC', zeroline=False, automargin=True)
    fig.update_yaxes(showline=False, gridcolor='#DFE6EC', zeroline=False, automargin=True)
    return fig


@st.cache_data
def dataset():
    metadata = json.loads((ROOT / 'results/metadata.json').read_text(encoding='utf-8'))
    check_hash(ROOT / 'data/raw/ai4i2020.csv', metadata['dataset']['sha256'])
    return pd.read_csv(ROOT / 'data/raw/ai4i2020.csv')


@st.cache_data
def metrics():
    return load_metrics(ROOT)


def class_summary(data):
    return pd.DataFrame({'Class': ['Normal operation', 'Machine failure'],
        'Observations': [(data['Machine failure'] == 0).sum(), (data['Machine failure'] == 1).sum()]})


def class_chart(data):
    summary = class_summary(data)
    normal, failures = summary.Observations.tolist()
    fig = go.Figure()
    for row, color in zip(summary.itertuples(), [NORMAL, FAILURE]):
        fig.add_bar(x=[row.Observations], y=['AI4I 2020'], name=row.Class,
                    orientation='h', marker_color=color,
                    text=[f'Normal · {normal:,}' if row.Class == 'Normal operation' else ''],
                    textposition='inside', insidetextanchor='middle', textfont_color='white',
                    hovertemplate=f'{row.Class}<br>%{{x:,}} observations<extra></extra>')
    style(fig, f'{failures:,} failures among {len(data):,} observations', 190)
    fig.update_layout(barmode='stack', showlegend=False, margin_b=45, margin_t=45)
    fig.add_annotation(x=normal + failures / 2, y='AI4I 2020', text=f'Failure · {failures:,}', ax=-45, ay=-66,
                       arrowhead=2, arrowcolor=FAILURE, font_color=FAILURE)
    fig.update_xaxes(range=[0, len(data)], title='Observations', tickformat=',d')
    fig.update_yaxes(visible=False)
    return fig


def type_summary(data):
    values = data.groupby('Type', observed=True)['Machine failure'].agg(['count', 'sum']).reindex(['L', 'M', 'H'])
    values.columns = ['Observations', 'Failures']
    values['Failure rate'] = values.Failures / values.Observations
    return values.reset_index()


def type_chart(data):
    values = type_summary(data)
    fig = go.Figure(go.Bar(x=values.Type, y=values['Failure rate'], marker_color='#176B87',
        text=values['Failure rate'], texttemplate='%{text:.2%}', textposition='outside',
        customdata=values[['Failures', 'Observations']],
        hovertemplate='Type %{x}<br>%{customdata[0]} failures / %{customdata[1]} records<br>Rate %{y:.2%}<extra></extra>'))
    style(fig, 'Failure prevalence by product type', 300)
    fig.update_xaxes(title='Product quality variant')
    fig.update_yaxes(title='Failure rate', tickformat='.0%', range=[0, values['Failure rate'].max()*1.35])
    return fig


def observations_chart(data):
    fig = go.Figure()
    # All 10,000 observations, no sampling, smoothing or fitted relationship.
    for target, label, color, symbol in [(0, 'Normal', NORMAL, 'circle'), (1, 'Failure', FAILURE, 'x')]:
        frame = data[data['Machine failure'] == target]
        fig.add_trace(go.Scattergl(x=frame['Rotational speed [rpm]'], y=frame['Torque [Nm]'],
            mode='markers', name=label, marker=dict(color=color, size=5 if target == 0 else 8,
            opacity=.25 if target == 0 else .9, symbol=symbol),
            customdata=frame[['Tool wear [min]', 'Type']],
            hovertemplate='Speed %{x:.0f} rpm<br>Torque %{y:.1f} Nm<br>Wear %{customdata[0]} min<br>Type %{customdata[1]}<extra>%{fullData.name}</extra>'))
    style(fig, 'Torque and speed across all observations', 360)
    fig.update_xaxes(title='Rotational speed (rpm)')
    fig.update_yaxes(title='Torque (Nm)', rangemode='tozero')
    fig.update_layout(margin_b=80, legend_y=-.23)
    return fig


def comparison_chart(frame, columns, title):
    fig = go.Figure()
    labels = {'pr_auc': 'Average Precision', 'roc_auc': 'ROC-AUC', 'precision': 'Precision',
              'recall': 'Recall', 'f1': 'F1', 'accuracy': 'Accuracy'}
    if len(columns) == 1:
        col = columns[0]
        fig.add_bar(x=frame[col], y=frame.model.map(SHORT), orientation='h',
            marker_color=[MODEL_COLORS[x] for x in frame.model], text=frame[col],
            texttemplate='%{text:.3f}', textposition='outside', cliponaxis=False,
            hovertemplate='%{y}<br>%{x:.4f}<extra></extra>')
        style(fig, title, 255)
        fig.update_layout(showlegend=False)
        fig.update_xaxes(range=[0, 1], title=labels[col])
        fig.update_yaxes(autorange='reversed')
    else:
        for row in frame.itertuples():
            fig.add_trace(go.Scatter(x=[getattr(row, x) for x in columns],
                y=[labels[x] for x in columns], mode='markers', name=SHORT[row.model],
                marker=dict(size=11, color=MODEL_COLORS[row.model],
                            symbol={'random_forest':'circle','svm':'diamond','mlp':'square'}[row.model]),
                hovertemplate='%{y}: %{x:.4f}<extra>%{fullData.name}</extra>'))
        style(fig, title, 390)
        fig.update_xaxes(range=[0, 1.02], title='Score · 0 to 1')
        fig.update_layout(margin_b=145, legend_y=-.40)
    return fig


@st.cache_data(show_spinner='Replaying saved-model scores; no training…')
def evaluation():
    """Recreate curves only if their source scores reproduce the delivered metrics."""
    bundle = cached_artifacts()
    if bundle.errors or len(bundle.models) != 3:
        raise ValueError('All three validated models are required for comparative curves.')
    path = ROOT / 'data/processed/dataset_splits.npz'
    check_hash(path, bundle.metadata['deep_learning']['input_artifact_sha256']['data/processed/dataset_splits.npz'])
    expected = metrics().set_index('model')
    with np.load(path, allow_pickle=False) as split:
        X, y = split['X_test'], split['y_test']
    if X.shape != (1500, 8) or y.shape != (1500,) or int(y.sum()) != 51:
        raise ValueError('Historical split shape or class counts differ.')
    records = []
    for name, model in bundle.models.items():
        scores = (model(X, training=False).numpy().ravel() if name == 'mlp'
                  else model.predict_proba(X)[:, 1])
        if scores.shape != y.shape or not np.isfinite(scores).all() or ((scores < 0) | (scores > 1)).any():
            raise ValueError('Invalid historical model scores.')
        ap, auc = average_precision_score(y, scores), roc_auc_score(y, scores)
        np.testing.assert_allclose([ap, auc], expected.loc[name, ['pr_auc','roc_auc']].to_numpy(float), atol=1e-10, rtol=0)
        counts = confusion_matrix(y, scores >= threshold(bundle.metadata, name), labels=[0,1]).ravel()
        np.testing.assert_array_equal(counts, expected.loc[name, ['tn','fp','fn','tp']].to_numpy(int))
        records.append(pd.DataFrame({'model': name, 'test_row': np.arange(len(y)), 'actual': y, 'score': scores}))
    return pd.concat(records, ignore_index=True)


def curve_chart(scores, kind):
    fig = go.Figure()
    for index, (name, group) in enumerate(scores.groupby('model', sort=False)):
        if kind == 'roc':
            x, y, _ = roc_curve(group.actual, group.score)
            quality = roc_auc_score(group.actual, group.score)
            label = 'AUC'
        else:
            y, x, _ = precision_recall_curve(group.actual, group.score)
            quality = average_precision_score(group.actual, group.score)
            label = 'AP'
        fig.add_trace(go.Scatter(x=x, y=y, mode='lines', name=f'{SHORT[name]} · {label} {quality:.3f}',
            line=dict(color=MODEL_COLORS[name], width=2.5, dash=['solid','dash','dot'][index], shape='hv' if kind == 'pr' else 'linear'),
            hovertemplate='%{x:.3f}, %{y:.3f}<extra>%{fullData.name}</extra>'))
    if kind == 'roc':
        fig.add_shape(type='line', x0=0,y0=0,x1=1,y1=1,line=dict(color='#718096',dash='dash'))
        title, xlabel, ylabel = 'ROC · ranking normal and failure records', 'False positive rate', 'True positive rate (recall)'
    else:
        prevalence = scores[scores.model == scores.model.iloc[0]].actual.mean()
        fig.add_hline(y=prevalence, line_dash='dash', line_color='#718096')
        title, xlabel, ylabel = 'Precision–recall · detecting the rare class', 'Recall', 'Precision'
    style(fig, title, 470)
    fig.update_xaxes(range=[0,1],title=xlabel,tickformat='.0%')
    fig.update_yaxes(range=[0,1.02],title=ylabel,tickformat='.0%')
    fig.update_layout(margin_b=160,legend_y=-.30)
    return fig


def confusion_chart(row):
    # Row-normalized colors keep the 51 failures visible next to 1,449 normals.
    counts = np.array([[row.tn,row.fp],[row.fn,row.tp]],dtype=int)
    normalized = counts / counts.sum(axis=1, keepdims=True)
    text = [[f'{label}<br>{count:,}<br>{rate:.1%}' for label,count,rate in zip(labels,cs,rs)]
            for labels,cs,rs in zip([['TN','FP'],['FN','TP']],counts,normalized)]
    fig = go.Figure(go.Heatmap(z=normalized, x=['Normal','Failure'], y=['Normal','Failure'],
        customdata=counts, text=text, texttemplate='%{text}', textfont=dict(size=15),
        zmin=0,zmax=1,colorscale=[[0,'#EFF4F7'],[1,'#176B87']], showscale=False,
        hovertemplate='Actual %{y} → predicted %{x}<br>%{customdata:,} records<br>%{z:.1%} of actual class<extra></extra>'))
    style(fig, SHORT[row.model] + ' · confusion matrix', 340)
    fig.update_xaxes(title='Predicted class',side='bottom')
    fig.update_yaxes(title='Actual class',autorange='reversed')
    return fig


def prediction_chart(results):
    fig = go.Figure()
    for result in results:
        name, score, cutoff = result['model'], result['raw_score'], result['threshold']
        fig.add_trace(go.Scatter(x=[score],y=[SHORT[name]],mode='markers+text',
            text=[f'{score:.4f}'],textposition='top center',cliponaxis=False,
            marker=dict(color=MODEL_COLORS[name],size=13),showlegend=False,
            hovertemplate='Score %{x:.4f}<extra>'+SHORT[name]+'</extra>'))
        fig.add_trace(go.Scatter(x=[cutoff],y=[SHORT[name]],mode='markers',
            marker=dict(symbol='line-ns',color='#172B40',size=22,line_width=3),showlegend=False,
            hovertemplate='Validation threshold %{x:.6f}<extra>'+SHORT[name]+'</extra>'))
    style(fig,'Independent scores and their decision thresholds',300)
    fig.update_xaxes(range=[-.035,1.035],title='Model score (0–1)')
    fig.update_yaxes(autorange='reversed')
    return fig


def forest_importance(model):
    """Saved forest impurity importance; sum the three type indicators only."""
    values = np.asarray(model.feature_importances_,dtype=float)
    if values.shape != (8,) or not np.isfinite(values).all() or (values < 0).any():
        raise ValueError('Saved forest importance is unavailable.')
    result = pd.DataFrame({'Feature': RAW_FEATURES[1:]+['Type (L/M/H combined)'],
                           'Impurity importance': list(values[:5])+[values[5:].sum()]})
    return result.sort_values('Impurity importance',ascending=True)


def importance_chart(values):
    labels = dict(zip(RAW_FEATURES[1:] + ['Type (L/M/H combined)'],
                      ['Air temp.', 'Process temp.', 'Speed', 'Torque', 'Tool wear', 'Type L/M/H']))
    fig = go.Figure(go.Bar(x=values['Impurity importance'],y=values.Feature.map(labels),orientation='h',
        marker_color='#176B87',text=values['Impurity importance'],texttemplate='%{text:.1%}',
        textposition='outside',cliponaxis=False,hovertemplate='%{y}<br>%{x:.2%}<extra></extra>'))
    style(fig,'Random Forest · saved impurity importance',350)
    fig.update_xaxes(title='Share of total impurity decrease',range=[0,1],tickformat='.0%')
    return fig
