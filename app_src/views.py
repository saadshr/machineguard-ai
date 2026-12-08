import logging
import pandas as pd
import streamlit as st
from .config import RAW_FEATURES, DEFAULTS, RANGES, LABELS
from .artifacts import cached_artifacts
from .inference import predict
from . import analytics
from .ui_components import heading, figure, footer, chart, context, pipeline, panel, note


def overview():
    heading('Workspace / benchmark overview', 'Machine health, in context',
            'Explore the operating envelope, understand rare failures, and inspect the evidence behind three independent models.')
    context('AI4I 2020 · Synthetic research benchmark · Static observations, no live telemetry or future failure forecast')
    try:
        data = analytics.dataset()
    except Exception:
        logging.exception('Dataset overview unavailable')
        st.error('Dataset overview unavailable. Restore data/raw/ai4i2020.csv.')
        return
    failures = int(data['Machine failure'].sum())
    left, right = st.columns([1, 2], gap='medium')
    with left, st.container(key='summary'):
        st.metric('Observed failure rate', f'{failures / len(data):.2%}',
                  help='Machine failure = 1 divided by all 10,000 synthetic observations. This is dataset prevalence, not forecast risk.')
        st.markdown(f'**{failures:,} failures** / {len(data):,} observations')
        note(f'{len(data)-failures:,} normal records. Rare failures make accuracy alone a weak guide to detection quality.')
        st.page_link('pages/2_Predict_Machine_Failure.py', label='Inspect an observation', icon=':material/arrow_forward:')
    with right, panel('class_distribution'):
        chart(analytics.class_chart(data), '339 failures and 9,661 normal records in the full 10,000-row synthetic dataset.', 'classes')
        note('Full dataset · one row is one synthetic operating observation. No time axis is implied.')
    st.header('Explore the operating envelope')
    plots = st.grid(2, min_column_width=400, gap='medium')
    with plots.cell(), panel('operating_envelope'):
        chart(analytics.observations_chart(data), 'All 10,000 observations by rotational speed and torque; crosses identify the 339 failure labels.', 'observations')
        note('All records shown. Cross = failure; circle = normal. Association does not establish a cause.')
    with plots.cell(), panel('product_types'):
        chart(analytics.type_chart(data), 'Failure prevalence for each product quality variant; exact numerators and denominators appear in the table.', 'types')
        note('L / M / H are product quality variants, not machine identifiers.')
    with st.expander('Underlying dataset values and source evidence', key='mg_detail_dataset', on_change='rerun') as evidence:
        if evidence.open:
            st.dataframe(analytics.type_summary(data), hide_index=True, width='stretch', alt='Observation counts, failures and prevalence by product type.')
            st.dataframe(data[RAW_FEATURES + ['Machine failure']], hide_index=True, height=270, alt='Full original operating inputs and target; no identifiers or failure modes are supplied to the models.')
            st.download_button('Download displayed observations', data[RAW_FEATURES + ['Machine failure']].to_csv(index=False), 'machineguard_observations.csv', 'text/csv')
            figure('02_class_distribution.png', 'Original target distribution · full synthetic dataset')
    st.header('Detection quality, beyond accuracy')
    try:
        values = analytics.metrics()
        first, second = st.columns([1.1, 1], gap='medium')
        with first, panel('average_precision'):
            chart(analytics.comparison_chart(values, ['pr_auc'], 'Historical test · Average Precision'),
                  'Random Forest AP 0.750, SVM 0.621, MLP V1 0.669. Higher is better; no model selection is performed on this page.', 'overview_ap')
        with second, panel('operational_context', 'note'):
            st.markdown('**Read the misses alongside the alerts**')
            rf = values.set_index('model').loc['random_forest']
            st.write(f'At its saved threshold, Random Forest detects {int(rf.tp)} of 51 failures, misses {int(rf.fn)}, and flags {int(rf.fp)} normal observations.')
            note('MLP V1 also detects 43 failures, with 68 false positives. Model scores and thresholds are independent; no ensemble decision is created.')
            st.page_link('pages/3_Model_Performance.py', label='Compare all model evidence', icon=':material/arrow_forward:')
    except Exception:
        st.error('Historical comparison unavailable. Restore the validated results CSV files.')
    st.header('One pipeline, independent decisions')
    pipeline()
    note('Random Forest · 200 trees | SVM · RBF kernel | MLP V1 · 32 → 16 → 1. Historical test previously consulted; no external industrial validation.')
    footer()


def reset_form():
    for name, value in DEFAULTS.items():
        st.session_state['input_' + name] = value
    st.session_state.pop('prediction', None)


def prediction():
    heading('Workspace / independent inference', 'Inspect a machine observation',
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
    note(f'{len(bundle.models)} of 3 models available · Scores are not guaranteed calibrated industrial probabilities.')
    for name, value in DEFAULTS.items():
        st.session_state.setdefault('input_' + name, value)
    with panel('observation_form', 'form'):
        with st.form('machine_parameters', border=False):
            st.header('Operating parameters')
            type_col, context_col = st.columns([1, 2])
            with type_col:
                st.selectbox('Machine type', ['L', 'M', 'H'], key='input_Type', persist_state='session', help='AI4I product quality variant; L, M or H.')
            with context_col:
                note('Use the measurement units shown below. Observed ranges describe the synthetic dataset, not industrial safety limits.')
            thermal, mechanical = st.columns(2)
            groups = [(thermal, 'Thermal conditions', RAW_FEATURES[1:3]),
                      (mechanical, 'Mechanical conditions', RAW_FEATURES[3:])]
            for column, label, names in groups:
                with column:
                    st.markdown('**' + label + '**')
                    for name in names:
                        low, high = RANGES[name]
                        st.number_input(name, key='input_' + name, persist_state='session',
                            step=1.0 if name in ['Rotational speed [rpm]', 'Tool wear [min]'] else .1,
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
            st.header('Independent model results')
            if len({r['predicted_class'] for r in results}) > 1:
                st.warning('Models disagree on this observation. Review each result independently; no combined decision is generated.')
            else:
                st.success('Available models agree on the class of the submitted observation.')
            for col, row in zip(st.columns(len(results)), results):
                with col, panel(row['model'], 'failure' if row['predicted_class'] else 'normal'):
                    st.markdown('### ' + LABELS[row['model']])
                    if row['predicted_class']:
                        st.error('Machine Failure · potential failure detected', icon=':material/warning:')
                    else:
                        st.success('Normal Operation', icon=':material/check_circle:')
                    st.metric('Model score', f"{row['raw_score']:.4f}")
                    note(f"Validation threshold {row['threshold']:.6f} · class {row['predicted_class']}")
            with panel('prediction_scores', 'chart'):
                chart(analytics.prediction_chart(results), 'Each model score is shown as a circle against its own vertical threshold marker. Scores above the threshold classify failure.', 'prediction_scores')
                note('Circle = submitted score; vertical tick = saved validation threshold. Score ≥ threshold means class 1. Scores across algorithms are not calibrated to a common risk scale.')
            note('The predictions are generated independently by three trained models. Their results may differ because they use different learning algorithms and model-specific thresholds.')
            st.dataframe(pd.DataFrame(results), hide_index=True, width='stretch', alt='Exact independent model scores, thresholds and predicted classes for the last submitted observation.')
            with st.expander('Last submitted observation · results belong to these values', key='mg_detail_observation'):
                st.dataframe(pd.DataFrame([saved['raw']]), hide_index=True, width='stretch', alt='The six raw values associated with the displayed prediction results.')
        else:
            st.error('No model produced a valid result. No normal-operation fallback has been generated.')
    note('This demonstration does not replace professional maintenance decisions or physical inspection. No failure date, RUL or maintenance schedule is estimated.')
    footer()


def performance():
    heading('Evidence / historical test', 'Model performance',
            'Compare ranking quality, missed failures and false alarms on the same 1,500 observations — including 51 failures.')
    context('Historical test previously consulted during development · Synthetic benchmark, not external validation or industrial performance')
    try:
        values = analytics.metrics()
    except Exception:
        logging.exception('Performance source unavailable')
        st.error('Validated comparison unavailable. Restore results/ml_vs_dl_comparison.csv and results/ml_metrics.csv.')
        return
    st.header('Ranking quality and detection trade-offs')
    comparisons = st.grid(2, min_column_width=400, gap='medium')
    with comparisons.cell(), panel('ranking'):
        chart(analytics.comparison_chart(values, ['pr_auc', 'roc_auc'], 'Ranking · continuous model scores'),
              'AP and ROC-AUC by model. Average Precision emphasizes the rare positive class; exact values are available below.', 'ranking')
        note('AP = sklearn average_precision_score, not trapezoidal PR area. No threshold is used for these metrics.')
    with comparisons.cell(), panel('detection'):
        chart(analytics.comparison_chart(values, ['precision', 'recall', 'f1', 'accuracy'], 'Detection · saved validation thresholds'),
              'Precision, recall, F1 and accuracy by model at their existing thresholds. RF and MLP each detect 43 of 51 failures.', 'detection')
        note('Each model uses a different validation threshold. High accuracy can coexist with missed failures.')
    st.header('Where do errors occur?')
    chosen = st.selectbox('Confusion matrix model', list(LABELS), format_func=LABELS.get)
    row = values.set_index('model', drop=False).loc[chosen]
    first, second = st.columns([1.2, 1], gap='medium')
    with first, panel('confusion'):
        chart(analytics.confusion_chart(row), f'{LABELS[chosen]}: TN {int(row.tn)}, FP {int(row.fp)}, FN {int(row.fn)}, TP {int(row.tp)}. Colors are normalized separately within each actual class.', 'confusion')
        note('Cells show count + percentage of the actual class. Color uses row-normalized rates, not raw counts.')
    with second, panel('detection_cost', 'note'):
        st.subheader('Detection cost, in records')
        st.metric('Missed failures · false negatives', f'{int(row.fn)} / 51')
        st.metric('False alarms · false positives', f'{int(row.fp)} / 1,449')
        st.write(f'**{int(row.tp)} detected failures** among {int(row.tp + row.fp)} positive predictions. Precision {row.precision:.1%}; recall {row.recall:.1%}.')
        note(f'Saved validation threshold: {row.threshold:.6f}. Chosen to maximize validation F1 subject to recall ≥ 80%; this does not guarantee 80% test recall.')
    st.header('ROC and precision–recall curves')
    note('Replayed from the saved models and integrity-checked test split. AP, ROC-AUC and confusion counts must match the delivered results before curves are displayed.')
    try:
        scores = analytics.evaluation()
        # Full width keeps curves and three direct model labels usable on tablets.
        with panel('evaluation_curves', 'chart'):
            kind = st.segmented_control('Curve view', ['Precision–recall', 'ROC'], default='Precision–recall', required=True)
            chart(analytics.curve_chart(scores, 'pr' if kind == 'Precision–recall' else 'roc'),
                  'Historical saved-model score curves for all three models. Dashed reference is prevalence for PR and chance ranking for ROC.', 'curves')
            note('PR dashed reference = 51 / 1,500 = 3.4% prevalence. ROC diagonal = chance ranking. PR uses step segments; no smoothing or uncertainty interval is added.')
        with st.expander('Curve data and reproducible source scores', key='mg_detail_scores', on_change='rerun') as raw_curves:
            if raw_curves.open:
                st.dataframe(scores, hide_index=True, height=260, alt='All three models continuous scores and actual labels on the same historical test rows.')
                st.download_button('Download test curve source scores', scores.to_csv(index=False), 'machineguard_curve_scores.csv', 'text/csv')
    except Exception:
        logging.exception('Interactive curves unavailable')
        st.warning('Interactive curves unavailable or source reconciliation failed. Existing historical metrics remain visible; restore the validated models and test split.')
    with st.expander('Original ROC and Precision–Recall curves', key='mg_detail_original_curves', on_change='rerun') as curves:
        if curves.open:
            figure('15_ml_dl_curves.png', 'Original historical comparison from the three saved models')
    with st.expander('Random Forest feature importance', key='mg_detail_importance', on_change='rerun') as importance:
        if importance.open:
            try:
                bundle = cached_artifacts()
                importance_values = analytics.forest_importance(bundle.models['random_forest'])
                chart(analytics.importance_chart(importance_values), 'Saved forest impurity decrease shares; three type indicator importances are summed into one feature.', 'importance')
                note('Training-derived mean decrease in impurity, not causal influence or per-observation explanation. Continuous and correlated predictors can bias this measure. Type sums L/M/H indicators. No corresponding SVM or MLP importance is claimed.')
                st.dataframe(importance_values, hide_index=True, alt='Exact aggregated impurity importance values from the saved Random Forest.')
            except Exception:
                st.warning('Saved Random Forest importance is unavailable. No replacement values are generated.')
    st.header('Thresholds and exact source values')
    display = values.copy()
    display['model'] = display.model.map(LABELS)
    st.dataframe(display, hide_index=True, width='stretch',
        column_config={name: st.column_config.NumberColumn(format='%.4f') for name in ['threshold','precision','recall','f1','accuracy','roc_auc','pr_auc']},
        alt='Exact historical test metrics for RF, SVM and MLP V1, including thresholds and four confusion counts.')
    note('Positive class = 1. Thresholds are model-specific, not a ranking. Sources: ml_vs_dl_comparison.csv; RF/SVM reconcile with ml_metrics.csv.')
    st.download_button('Download historical test metrics', values.to_csv(index=False), 'machineguard_test_metrics.csv', 'text/csv')
    footer()


def about():
    heading('Methodology / engineering dossier', 'A reproducible research pipeline',
            'One shared preprocessing contract. Three learning algorithms. Explicit limits on what the benchmark can establish.')
    pipeline()
    first, second = st.columns([1.2, 1], gap='medium')
    with first, panel('provenance'):
        st.header('Data and provenance')
        st.write('AI4I 2020 provides 10,000 synthetic observations and 14 original columns. The original UCI CSV is preserved and checked by SHA-256 before it is displayed.')
        st.write('Six model inputs: product quality Type, air and process temperature (K), rotational speed (rpm), torque (Nm), and tool wear (min). Identifiers, target and five failure-mode flags are excluded from predictors.')
        note('27 target / failure-mode disagreements are retained and documented. No cleaning rule is invented for the interface.')
        st.link_button('UCI dataset · CC BY 4.0', 'https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset')
    with second, panel('preprocessing'):
        st.header('Shared preprocessing')
        st.write('StandardScaler is fitted only on the five numerical training features. Type becomes L/M/H indicators. The saved ColumnTransformer produces eight float32 features in a fixed order.')
        note('The app applies this transformation once per observation. It loads the saved models with artifact fingerprints; no training, refitting or threshold selection occurs here.')
    st.header('Training, selection and evaluation')
    st.table(pd.DataFrame({'Partition':['Training','Validation','Historical test'], 'Rows':[7000,1500,1500],
        'Failures':[237,51,51], 'Purpose':['Fit preprocessing, parameters and class weights','Select configurations and decision thresholds','Shared comparison; prior exposure disclosed']}),
        hide_index=True, alt='Stratified seed 42 split: 7,000 training, 1,500 validation and 1,500 test rows.')
    st.write('Random Forest uses 200 trees; SVM uses an RBF kernel and training-internal probability calibration. Both use balanced class weights. Three MLP architectures use ReLU, dropout, Adam, binary crossentropy and validation-loss early stopping.')
    st.write('MLP V1 (32–16) was selected by validation Average Precision over V2 (64–32) and V3 (32–16–8). Each fitted model uses a validation threshold that maximizes F1 with recall ≥ 0.80 and deterministic tie-breaking. No ensemble is generated.')
    st.header('Limits that matter')
    st.warning('Synthetic data; one random split; previously consulted test; only 51 test failures; no external industrial validation; no guaranteed probability calibration. These models classify a current failure label, not a future failure date, remaining useful life, or maintenance schedule.')
    note('Confirmatory evaluation requires an independent external dataset and a decision objective reflecting actual operational costs.')
    st.header('Engineering contributions')
    st.markdown('**Saad · Person 1** — data science, preprocessing, RF and SVM.  \n'
                '**Hamid · Person 2** — three MLP architectures and deep learning evaluation.  \n'
                '**Saad · Person 3** — application integration, interface and verification.')
    st.header('Technical documentation')
    with st.container(horizontal=True):
        st.link_button('Source repository', 'https://github.com/saadshr/machineguard-ai')
        st.link_button('Application guide', 'https://github.com/saadshr/machineguard-ai/blob/main/docs/STREAMLIT_APPLICATION_GUIDE.md')
        st.link_button('Inference contract', 'https://github.com/saadshr/machineguard-ai/blob/main/docs/STREAMLIT_INTEGRATION_CONTRACT.md')
    footer()
