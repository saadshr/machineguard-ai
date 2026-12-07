"""Portable, integrity-checked artifact reads with independent model availability."""
from dataclasses import dataclass, field
import hashlib
import json
import logging
import math
import os
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import streamlit as st
from .config import ROOT, RAW_FEATURES, TRANSFORMED_FEATURES, PATHS

LOGGER = logging.getLogger(__name__)
os.environ.setdefault('TF_ENABLE_ONEDNN_OPTS', '0')
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')


@dataclass
class Artifacts:
    metadata: dict = field(default_factory=dict)
    preprocessor: object = None
    models: dict = field(default_factory=dict)
    errors: dict = field(default_factory=dict)


def check_hash(path, expected):
    if not isinstance(expected, str) or len(expected) != 64:
        raise ValueError('Missing artifact fingerprint')
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Artifact fingerprint mismatch')


def threshold(metadata, name):
    value = metadata['models'][name]['threshold']
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 1:
        raise ValueError('Invalid model threshold')
    return float(value)


def load_artifacts(root=ROOT):
    root = Path(root)
    bundle = Artifacts()
    try:
        bundle.metadata = json.loads((root / 'results/metadata.json').read_text(encoding='utf-8'))
        names = json.loads((root / 'results/feature_names.json').read_text(encoding='utf-8'))
        if bundle.metadata['target']['positive_label'] != 1 or names['positive_label'] != 1 or names['transformed_feature_count'] != 8:
            raise ValueError('Target or feature dimension mismatch')
        if names != bundle.metadata['feature_names'] or names['original_input_features'] != RAW_FEATURES or names['transformed_features'] != TRANSFORMED_FEATURES:
            raise ValueError('Feature metadata mismatch')
        hashes = bundle.metadata['deep_learning']['input_artifact_sha256']
        check_hash(root / PATHS['preprocessor'], hashes[PATHS['preprocessor']])
        bundle.preprocessor = joblib.load(root / PATHS['preprocessor'])
        if list(bundle.preprocessor.feature_names_in_) != RAW_FEATURES or list(bundle.preprocessor.get_feature_names_out()) != TRANSFORMED_FEATURES:
            raise ValueError('Preprocessor schema mismatch')
    except Exception:
        LOGGER.exception('Shared preprocessing unavailable')
        bundle.preprocessor = None
        bundle.errors['shared'] = 'Shared preprocessing is unavailable or incompatible. Restore the validated metadata and models/preprocessor.joblib.'
        return bundle
    for name in ['random_forest', 'svm', 'mlp']:
        try:
            threshold(bundle.metadata, name)
            expected = bundle.metadata['models']['mlp']['model_sha256'] if name == 'mlp' else hashes[PATHS[name]]
            check_hash(root / PATHS[name], expected)
            if name == 'mlp':
                import tensorflow as tf
                model = tf.keras.models.load_model(root / PATHS[name], compile=False)
                if model.input_shape != (None, 8) or model.output_shape != (None, 1):
                    raise ValueError('MLP dimensions mismatch')
            else:
                model = joblib.load(root / PATHS[name])
                if model.classes_.tolist() != [0, 1] or model.n_features_in_ != 8:
                    raise ValueError('ML dimensions or class order mismatch')
            bundle.models[name] = model
        except Exception:
            LOGGER.exception('Model unavailable: %s', name)
            bundle.errors[name] = f'{name}: validated model unavailable. Restore {PATHS[name]} and its compatible dependencies.'
    return bundle


def load_metrics(root=ROOT):
    comparison = pd.read_csv(root / 'results/ml_vs_dl_comparison.csv')
    baseline = pd.read_csv(root / 'results/ml_metrics.csv')
    metadata = json.loads((root / 'results/metadata.json').read_text(encoding='utf-8'))
    numeric = ['threshold', 'accuracy', 'precision', 'recall', 'f1', 'roc_auc', 'pr_auc', 'tn', 'fp', 'fn', 'tp']
    if set(comparison['model']) != {'random_forest', 'svm', 'mlp'} or len(comparison) != 3 or not comparison['split'].eq('test').all():
        raise ValueError('Historical comparison schema is inconsistent')
    values = comparison[numeric].to_numpy(float)
    if not np.isfinite(values).all() or not comparison[['accuracy','precision','recall','f1','roc_auc','pr_auc','threshold']].apply(lambda col: col.between(0, 1)).all().all():
        raise ValueError('Invalid historical metrics')
    if not ((comparison.tn + comparison.fp == 1449) & (comparison.fn + comparison.tp == 51)).all():
        raise ValueError('Historical test counts do not reconcile')
    counts = comparison[['tn', 'fp', 'fn', 'tp']].to_numpy(float)
    if not ((counts >= 0) & (counts == np.floor(counts))).all():
        raise ValueError('Confusion counts must be nonnegative integers')
    for row in comparison.itertuples():
        if not np.isclose(row.threshold, threshold(metadata, row.model), rtol=0, atol=1e-12):
            raise ValueError('Comparison threshold differs from metadata')
    np.testing.assert_allclose(comparison.set_index('model').loc[baseline.model, numeric], baseline[numeric], rtol=1e-12, atol=1e-12)
    return comparison


@st.cache_resource(show_spinner='Loading validated models…')
def cached_artifacts():
    return load_artifacts()
