if list(bundle.preprocessor.get_feature_names_out()) != TRANSFORMED_FEATURES:
    raise ValueError('Preprocessor feature order mismatch.')
X = np.asarray(bundle.preprocessor.transform(pd.DataFrame([raw], columns=RAW_FEATURES)), dtype=np.float32)
if X.shape != (1, 8) or not np.isfinite(X).all():
    raise ValueError('Preprocessing must return eight finite model features.')
