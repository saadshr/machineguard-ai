import logging
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from .config import RAW_FEATURES, DEFAULTS, RANGES, LABELS
from .artifacts import cached_artifacts
from .inference import predict
from . import analytics
from .ui_components import heading, figure, footer


def overview():
    heading('Operating intelligence / overview', 'Understand the signal. Inspect the evidence.',
            'A shared benchmark for machine failure detection. Explore the data, inspect independent model decisions, and understand their trade-offs.')
    st.info('Synthetic dataset · Academic demonstration · No connection to a live industrial machine', icon=':material/science:')
    try:
        data = analytics.dataset()
        counts = data['Machine failure'].value_counts()
        cols = st.columns(4)
        for col, label, value in zip(cols, ['Observations', 'Normal operation', 'Failure observations', 'Observed failure rate'],
                                     [f'{len(data):,}', f'{counts.get(0, 0):,}', f'{counts.get(1, 0):,}', f'{data["Machine failure"].mean():.2%}']):
            col.metric(label, value, border=True)
    except Exception:
        logging.exception('Dataset overview unavailable')
        st.error('Dataset overview unavailable. Restore data/raw/ai4i2020.csv.')
    st.space('small')
    left, right = st.columns([1.15, 1])
    with left:
        st.subheader('Rare failures. Meaningful trade-offs.')
        st.write('Only 3.39% of records are failures. Accuracy can hide missed failures; inspect recall, false negatives and Average Precision together.')
        try:
            values = analytics.metrics()
            st.plotly_chart(analytics.comparison_chart(values, ['pr_auc'], 'Historical test · Average Precision'), width='stretch', alt='Historical Average Precision: Random Forest 0.750, SVM 0.621, MLP 0.669.')
        except Exception:
            st.error('Historical comparison unavailable. Restore the validated results CSV files.')
        st.page_link('pages/2_Predict_Machine_Failure.py', label='Inspect a machine observation', icon=':material/arrow_forward:')
    with right:
        with st.container(border=True):
            st.subheader('One input. Three independent models.')
            for name, detail in [('Random Forest', '200 trees · nonlinear operating patterns'), ('Support Vector Machine', 'RBF kernel · scaled operating measurements'), ('MLP_V1', '32 → 16 → 1 · selected on validation AP')]:
                st.markdown(f'**{name}**')
                st.caption(detail)
            st.caption('Models can disagree. No ensemble decision is generated.')
    st.subheader('From measurements to a decision')
    st.html('<div class="mg-flow"><span>6 raw parameters</span>→<span>Saved preprocessing</span>→<span>8 model features</span>→<span>Independent scores + thresholds</span></div>')
    evidence = st.expander('Explore the original dataset evidence', on_change='rerun')
    if evidence.open:
        with evidence:
            figure('02_class_distribution.png', 'Original target distribution · 10,000 synthetic observations')
    footer()


def reset_form():
    for name, value in DEFAULTS.items():
        st.session_state['input_' + name] = value
    st.session_state.pop('prediction', None)


def prediction():
    heading('Decision workspace / inference', 'Inspect a machine observation',
            'Enter six operating parameters. Each available model makes its own decision using its saved validation threshold.')
    bundle = cached_artifacts()
    for message in bundle.errors.values():
        st.error(message)
    if bundle.preprocessor is None:
        st.error('All raw-input predictions are blocked until shared preprocessing is restored.')
        if st.button('Reload validated artifacts', icon=':material/refresh:'):
            cached_artifacts.clear()
            st.rerun()
        return
    st.caption(f'{len(bundle.models)} of 3 models available · Scores are not guaranteed calibrated industrial probabilities.')
    for name, value in DEFAULTS.items():
        st.session_state.setdefault('input_' + name, value)
    with st.form('machine_parameters'):
        st.subheader('Operating parameters')
        type_col, context_col = st.columns([1, 2])
        with type_col:
            st.selectbox('Machine type', ['L', 'M', 'H'], key='input_Type', persist_state='session', help='AI4I product quality variant; L, M or H.')
        with context_col:
            st.caption('Use the measurement units shown below. Observed ranges describe the synthetic dataset, not industrial safety limits.')
        first, second = st.columns(2)
        for i, name in enumerate(RAW_FEATURES[1:]):
            low, high = RANGES[name]
            with (first if i % 2 == 0 else second):
                st.number_input(name, key='input_' + name, persist_state='session', step=1.0 if i in [2, 4] else .1,
                                help=f'Observed AI4I range: {low:g}–{high:g}. Values outside this range trigger an extrapolation warning.')
        submitted = st.form_submit_button('Run independent predictions', type='primary', disabled=not bundle.models, icon=':material/analytics:')
    st.button('Reset observation', on_click=reset_form, icon=':material/restart_alt:')
    if bundle.errors and st.button('Reload validated artifacts', icon=':material/refresh:'):
        cached_artifacts.clear()
        st.rerun()
    if submitted:
        raw = {name: st.session_state['input_' + name] for name in RAW_FEATURES}
        try:
            with st.spinner('Applying saved preprocessing and model thresholds…'):
                results, warnings, errors = predict(raw, bundle)
            st.session_state.prediction = dict(results=results, warnings=warnings, errors=errors, raw=raw)
        except ValueError as exc:
            st.session_state.pop('prediction', None)
            st.error(str(exc))
    saved = st.session_state.get('prediction')
    if not saved:
        st.info('Ready when you are. Submit an observation to inspect independent model results.')
    else:
        for warning in saved['warnings']:
            st.warning(warning)
        for error in saved['errors'].values():
            st.error(error)
        results = saved['results']
        if results:
            st.subheader('Independent model results')
            if len({r['predicted_class'] for r in results}) > 1:
                st.warning('Models disagree on this observation. Review each result independently; no combined decision is generated.')
            else:
                st.success('Available models agree on the class of the submitted observation.')
            for col, row in zip(st.columns(len(results)), results):
                with col, st.container(border=True):
                    st.markdown('### ' + LABELS[row['model']])
                    if row['predicted_class']:
                        st.error('Machine Failure · potential failure detected', icon=':material/warning:')
                    else:
                        st.success('Normal Operation', icon=':material/check_circle:')
                    st.metric('Model score', f"{row['raw_score']:.4f}")
                    st.caption(f"Validation threshold {row['threshold']:.6f} · class {row['predicted_class']}")
            st.caption('The predictions are generated independently by three trained models. Their results may differ because they use different learning algorithms and model-specific thresholds.')
            st.dataframe(pd.DataFrame(results), hide_index=True, width='stretch')
            with st.expander('Last submitted observation · results belong to these values'):
                st.dataframe(pd.DataFrame([saved['raw']]), hide_index=True, width='stretch')
        else:
            st.error('No model produced a valid result. No normal-operation fallback has been generated.')
    st.caption('This demonstration does not replace professional maintenance decisions or physical inspection. No failure date, RUL or maintenance schedule is estimated.')
    footer()


def performance():
    heading('Evidence / model performance', 'Compare the trade-offs',
            'Historical test-set results — 1,500 observations, including 51 failures.')
    st.warning('The shared test was historically consulted during development. These are synthetic benchmark results, not external validation or production performance.')
    try:
        values = analytics.metrics()
    except Exception:
        logging.exception('Performance source unavailable')
        st.error('Validated comparison unavailable. Restore results/ml_vs_dl_comparison.csv and results/ml_metrics.csv.')
        return
    st.plotly_chart(analytics.comparison_chart(values, ['pr_auc', 'roc_auc'], 'Ranking quality · continuous scores'), width='stretch', alt='Historical test Average Precision and ROC-AUC by model; exact values are in the table below.')
    st.caption('Average Precision and ROC-AUC use continuous scores. AP is sklearn average_precision_score, not trapezoidal PR integration.')
    st.plotly_chart(analytics.comparison_chart(values, ['precision', 'recall', 'f1', 'accuracy'], 'Decision quality · model-specific validation thresholds'), width='stretch', alt='Threshold-dependent test metrics by model; Random Forest and MLP recall are both 0.843.')
    st.caption('Precision, recall, F1 and accuracy depend on the selected threshold. High accuracy alone does not establish useful failure detection.')
    st.subheader('Where do the errors occur?')
    chosen = st.selectbox('Confusion matrix model', list(LABELS), format_func=LABELS.get)
    row = values.set_index('model').loc[chosen]
    chart = go.Figure(go.Heatmap(z=[[row.tn, row.fp], [row.fn, row.tp]], x=['Predicted normal', 'Predicted failure'],
        y=['Actual normal', 'Actual failure'], text=[[f'TN {int(row.tn)}', f'FP {int(row.fp)}'], [f'FN {int(row.fn)}', f'TP {int(row.tp)}']],
        texttemplate='%{text}', colorscale='Blues', showscale=False, hovertemplate='%{y}<br>%{x}<br>Records: %{z}<extra></extra>'))
    chart.update_layout(height=330, margin=dict(l=0,r=0,t=15,b=0), yaxis=dict(autorange='reversed'), paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(chart, width='stretch', alt=f'{LABELS[chosen]} confusion matrix: TN {int(row.tn)}, FP {int(row.fp)}, FN {int(row.fn)}, TP {int(row.tp)}.')
    st.subheader('Thresholds and exact source values')
    st.dataframe(values, hide_index=True, width='stretch')
    st.caption('Thresholds belong to their fitted models and are not a model-quality ranking. Positive class = 1. Source: results/ml_vs_dl_comparison.csv; RF/SVM reconcile with ml_metrics.csv.')
    st.download_button('Download historical test metrics', values.to_csv(index=False), 'machineguard_test_metrics.csv', 'text/csv')
    curves = st.expander('Original ROC and Precision–Recall curves', on_change='rerun')
    if curves.open:
        with curves:
            figure('15_ml_dl_curves.png', 'Real test scores from the three saved models · historical comparison')
    footer()


def about():
    heading('Methodology / project dossier', 'Built on a shared scientific foundation',
            'Three engineering contributions, one reproducible benchmark. AI4I models classify a current machine-failure label; they do not forecast a future failure date.')
    st.subheader('Data → shared preprocessing → model-specific decisions')
    st.write('AI4I 2020 provides 10,000 synthetic observations and 14 original columns. Six raw features enter the saved ColumnTransformer: Type, air temperature, process temperature, rotational speed, torque and tool wear.')
    st.write('Five numerical measurements use StandardScaler fitted only on the 7,000 training rows. Type becomes L/M/H indicators. Eight float32 features are shared by RF, SVM and MLP. Identifiers and the five failure-mode indicators are excluded.')
    with st.container(border=True):
        st.markdown('**Training** · 7,000 rows / 237 failures — fit parameters, preprocessing and class weights.')
        st.markdown('**Validation** · 1,500 rows / 51 failures — select configurations, architectures and thresholds.')
        st.markdown('**Historical test** · 1,500 rows / 51 failures — shared final comparison, with prior exposure disclosed.')
    st.subheader('Models and selection')
    st.write('Random Forest aggregates 200 trees. SVM uses an RBF kernel and training-internal probability calibration. Both use balanced class weights. MLP_V1 (32–16), MLP_V2 (64–32) and MLP_V3 (32–16–8) use ReLU, dropout, Adam, binary crossentropy and validation-loss early stopping. MLP_V1 was selected using validation Average Precision.')
    st.write('Each fitted model has its own validation threshold: maximize F1 subject to recall ≥ 0.80, with documented deterministic tie-breaking. This is an illustrative academic objective, not an industrial service-level guarantee.')
    st.subheader('The team')
    st.markdown('**Saad · Person 1** — Data Science, preprocessing, Random Forest and SVM.\n\n**Hamid · Person 2** — three MLP architectures, Deep Learning and evaluation.\n\n**Saad · Person 3** — application integration, interface and testing.')
    st.subheader('Scientific limitations')
    st.info('Synthetic dataset; one shared random split; historically consulted test; only 51 test failures; no external industrial dataset; no real-world deployment validation; no guaranteed probability calibration; no RUL prediction. A separate external dataset is needed for confirmatory evaluation.')
    st.link_button('View source repository', 'https://github.com/saadshr/machineguard-ai')
    st.link_button('AI4I 2020 · source and CC BY 4.0 attribution', 'https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset')
    footer()
