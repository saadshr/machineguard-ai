"""One shared transform, separate scores and thresholds; never fit or ensemble."""
import logging
import numpy as np
import pandas as pd
from .config import RAW_FEATURES, TRANSFORMED_FEATURES
from .artifacts import threshold
from .validation import validate_input


def predict(raw, bundle):
    warnings = validate_input(raw)
    if bundle.preprocessor is None:
        raise ValueError('Predictions are blocked because shared preprocessing is unavailable.')
    if list(bundle.preprocessor.get_feature_names_out()) != TRANSFORMED_FEATURES:
        raise ValueError('Preprocessor feature order mismatch.')
    X = np.asarray(bundle.preprocessor.transform(pd.DataFrame([raw], columns=RAW_FEATURES)), dtype=np.float32)
    if X.shape != (1, 8) or not np.isfinite(X).all():
        raise ValueError('Preprocessing must return eight finite model features.')
    results, errors = [], dict(bundle.errors)
    for name, model in bundle.models.items():
        try:
            if name == 'mlp':
                scores = np.asarray(model(X, training=False).numpy())
                if scores.shape != (1, 1):
                    raise ValueError('Invalid MLP output dimensions')
                score = float(scores[0, 0])
            else:
                if model.classes_.tolist() != [0, 1]:
                    raise ValueError('Invalid class order')
                scores = np.asarray(model.predict_proba(X))
                if scores.shape != (1, 2) or not np.isfinite(scores).all() or not ((scores >= 0) & (scores <= 1)).all() or not np.isclose(scores.sum(), 1.0):
                    raise ValueError('Invalid ML output dimensions')
                score = float(scores[0, 1])
            cutoff = threshold(bundle.metadata, name)
            if not np.isfinite(score) or not 0 <= score <= 1:
                raise ValueError('Invalid model score')
            decision = int(score >= cutoff)
            results.append(dict(model=name, raw_score=score, score_type='model_probability_not_industrially_calibrated',
                threshold=cutoff, predicted_class=decision, display_label='Machine Failure' if decision else 'Normal Operation'))
        except Exception:
            logging.getLogger(__name__).exception('Inference failed: %s', name)
            errors[name] = f'{name}: inference unavailable. No fallback prediction has been substituted.'
    return results, warnings, errors
