from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_FEATURES = ['Type', 'Air temperature [K]', 'Process temperature [K]',
                'Rotational speed [rpm]', 'Torque [Nm]', 'Tool wear [min]']
TRANSFORMED_FEATURES = ['numeric__' + name for name in RAW_FEATURES[1:]] + ['type__Type_L', 'type__Type_M', 'type__Type_H']
RANGES = dict(zip(RAW_FEATURES[1:], [(295.3, 304.5), (305.7, 313.8), (1168, 2886), (3.8, 76.6), (0, 253)]))
DEFAULTS = dict(zip(RAW_FEATURES, ['M', 300.0, 310.0, 1500.0, 40.0, 100.0]))
LABELS = {'random_forest': 'Random Forest', 'svm': 'Support Vector Machine', 'mlp': 'MLP · V1'}
PATHS = {'preprocessor': 'models/preprocessor.joblib', 'random_forest': 'models/random_forest.joblib',
         'svm': 'models/svm.joblib', 'mlp': 'models/best_mlp_model.keras'}
