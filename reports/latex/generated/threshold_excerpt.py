cutoff = threshold(bundle.metadata, name)
if not np.isfinite(score) or not 0 <= score <= 1:
    raise ValueError('Invalid model score')
decision = int(score >= cutoff)
results.append(dict(model=name, raw_score=score, score_type='model_probability_not_industrially_calibrated',
    threshold=cutoff, predicted_class=decision, display_label='Machine Failure' if decision else 'Normal Operation'))
