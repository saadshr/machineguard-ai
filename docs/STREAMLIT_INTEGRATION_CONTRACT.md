# Contrat d’intégration Streamlit — MachineGuard AI

Ce document décrit l’application à développer ; aucune application Streamlit n’est livrée par cet audit.
Tous les chemins ci-dessous sont relatifs à la racine du dépôt. Dans le futur `app.py`, utiliser
`ROOT = Path(__file__).resolve().parent`, charger les artefacts une fois et ne jamais entraîner dans l’interface.

## 1. Entrées brutes et validation

Une observation est un dictionnaire contenant exactement les six clés suivantes :

- `Type` : chaîne, exactement `L`, `M` ou `H` ; ne pas accepter une valeur inconnue malgré `handle_unknown="ignore"`.
- `Air temperature [K]` : nombre réel fini, booléens interdits ; plage observée dans le CSV : **295.3 à 304.5**.
- `Process temperature [K]` : nombre réel fini, booléens interdits ; plage observée dans le CSV : **305.7 à 313.8**.
- `Rotational speed [rpm]` : nombre réel fini, booléens interdits ; plage observée dans le CSV : **1168 à 2886**.
- `Torque [Nm]` : nombre réel fini, booléens interdits ; plage observée dans le CSV : **3.8 à 76.6**.
- `Tool wear [min]` : nombre réel fini, booléens interdits ; plage observée dans le CSV : **0 à 253**.

Ces plages observées servent de repères de saisie et d’avertissement d’extrapolation, **pas de limites
de sécurité industrielle** ni de motif pour supprimer des observations rares. Rejeter les températures
en kelvin, vitesses et couples non positifs, l’usure négative, NaN, infinis, champs manquants ou supplémentaires.
L’exemple ci-dessous accepte les valeurs finies physiquement plausibles hors plage ; l’UI doit les signaler.
Ne jamais accepter UDI, Product ID, Machine failure, TWF, HDF, PWF, OSF ou RNF comme entrées du modèle.

## 2. Préprocesseur et ordre exact

- Artefact : `models/preprocessor.joblib`.
- Entrée : DataFrame `(N, 6)` dont les colonnes sont ordonnées comme `original_input_features`
  dans `results/feature_names.json` ; unités conservées, aucun scaling manuel.
- Appeler `transform`, jamais `fit` ou `fit_transform`.
- Sortie : array dense, finie, `(N, 8)`, convertie avec `.astype(np.float32)`.
- Ordre exact des features transformées :

1. `numeric__Air temperature [K]`
2. `numeric__Process temperature [K]`
3. `numeric__Rotational speed [rpm]`
4. `numeric__Torque [Nm]`
5. `numeric__Tool wear [min]`
6. `type__Type_L`
7. `type__Type_M`
8. `type__Type_H`

Les cinq premières colonnes utilisent les moyennes/écarts-types du train ; les trois dernières sont
les indicatrices L/M/H. Ne pas retransformer les arrays de `data/processed/dataset_splits.npz`.

## 3. Inférence et seuils spécifiques

- **`random_forest`** : `models/random_forest.joblib`, entrée `(N, 8)` float32 ; scores via `model.predict_proba(X)[:, 1]` ; seuil actuel **0.125**.
- **`svm`** : `models/svm.joblib`, entrée `(N, 8)` float32 ; scores via `model.predict_proba(X)[:, 1]` ; seuil actuel **0.119896445084597**.
- **`mlp`** : `models/best_mlp_model.keras`, entrée `(N, 8)` float32 ; scores via `model(X, training=False).numpy().reshape(-1)` ; seuil actuel **0.6173216700553894**.

RF et SVM : charger avec joblib et vérifier `classes_ == [0, 1]`. SVM utilise déjà
`probability=True` avec calibration interne au train ; **ne pas substituer `decision_function`**
aux probabilités sans recalculer et versionner les seuils. MLP : charger avec
`tf.keras.models.load_model`, sortie `(N, 1)` sigmoid, puis aplatir en `(N,)`.
Lire les seuils depuis `metadata["models"][name]["threshold"]`, ne pas les coder en dur dans l’application.
La décision est `int(score >= threshold)`, pas `model.predict()` pour RF/SVM.

Les trois scores sont des probabilités internes/scores bornés entre 0 et 1, mais **aucune calibration
industrielle réelle n’est garantie**. Leur valeur et leurs seuils ne servent pas à comparer directement
la qualité des modèles. Le choix SVM dans `model_selection.best_baseline` concerne la validation ML,
pas une garantie de meilleur modèle sur tous les usages.

## 4. Sortie de l’application

Le schema suivant est un **nouveau contrat de sortie de l’UI**, pas des clés prétendument déjà présentes
dans les modèles : `model`, `raw_score`, `score_type`, `threshold`, `predicted_class`, `display_label`.
Noms stables : `random_forest`, `svm`, `mlp`. Classe 0 : `Normal Operation` ; classe 1 : `Machine Failure`.
`score_type` : `model_probability_not_industrially_calibrated` pour chaque famille.
Afficher la classe et le seuil, ainsi que les limites synthétiques ; aucune date de panne ni RUL n’est estimée.

## 5. Performances et sources

Source commune : `results/ml_vs_dl_comparison.csv`, `split="test"`, classe positive 1.
`results/ml_metrics.csv` conserve les résultats ML historiques identiques. `pr_auc` désigne Average Precision
(`average_precision_score`) ; ROC-AUC/AP sont calculées sur scores continus.

- `random_forest` : accuracy 0.950667, precision 0.394495, recall 0.843137, F1 0.537500, ROC-AUC 0.977970, AP 0.749902, TN/FP/FN/TP 1383/66/8/43.
- `svm` : accuracy 0.938667, precision 0.330579, recall 0.784314, F1 0.465116, ROC-AUC 0.967083, AP 0.620821, TN/FP/FN/TP 1368/81/11/40.
- `mlp` : accuracy 0.949333, precision 0.387387, recall 0.843137, F1 0.530864, ROC-AUC 0.972056, AP 0.669424, TN/FP/FN/TP 1381/68/8/43.

Mêmes 1 500 observations, dont 51 pannes. Figures réelles : `results/figures/01_*.png` à `16_*.png`.
Afficher les résultats du CSV et identifier leur split ; ne pas présenter ces métriques comme une
performance garantie en production.

## 6. Erreurs et chargement

- Modèle/préprocesseur manquant : message explicite nommant le chemin, désactiver le modèle concerné,
  ne pas télécharger ni réentraîner automatiquement. Sans préprocesseur, bloquer toute inférence brute.
- Entrées invalides : afficher les champs concernés et corriger la saisie, sans prédiction de substitution.
- Transformation différente de `(N, 8)`, non finie, ordre incorrect : erreur de contrat bloquante.
- Erreur TensorFlow ou de désérialisation : signaler une indisponibilité du MLP ; RF/SVM peuvent rester utilisables.
- Inférence échouée/scores invalides : afficher une erreur technique, journaliser localement sans données sensibles,
  ne jamais retourner une prédiction « normal » par défaut.
- Utiliser uniquement des artefacts de confiance ; contrôler les empreintes fournies par
  `metadata["deep_learning"]["input_artifact_sha256"]` et `metadata["models"]["mlp"]["model_sha256"]`.
- Environnement validé : Python 3.12.1, `requirements-dl.txt` (TensorFlow 2.22.0, Keras 3.16.0,
  scikit-learn 1.8.0 et dépendances communes). Ne pas mettre à jour scikit-learn pour charger les joblib.
  Streamlit sera ajouté dans un fichier propre à l’application incluant `-r requirements-dl.txt`.

## 7. Exemple exécutable depuis la racine

Mesures de démonstration inventées, pas une observation industrielle réelle. Le futur `app.py` adaptera
la résolution de ROOT comme indiqué plus haut. Les modèles sont chargés une seule fois hors de la fonction.

```python
from pathlib import Path
import json
import numbers
import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

ROOT = Path.cwd()
with (ROOT / "results/metadata.json").open(encoding="utf-8") as file:
    metadata = json.load(file)
columns = metadata["feature_names"]["original_input_features"]
preprocessor = joblib.load(ROOT / "models/preprocessor.joblib")
models = {
    "random_forest": joblib.load(ROOT / "models/random_forest.joblib"),
    "svm": joblib.load(ROOT / "models/svm.joblib"),
    "mlp": tf.keras.models.load_model(ROOT / "models/best_mlp_model.keras"),
}

def predict_machine(raw):
    if set(raw) != set(columns) or raw["Type"] not in ("L", "M", "H"):
        raise ValueError("Six champs exacts et Type L/M/H requis")
    for name in columns[1:]:
        value = raw[name]
        if isinstance(value, (bool, np.bool_)) or not isinstance(value, numbers.Real) or not np.isfinite(value):
            raise ValueError(f"Nombre reel fini requis : {name}")
        if value < 0 or (name != "Tool wear [min]" and value == 0):
            raise ValueError(f"Valeur physique invalide : {name}")
    X = preprocessor.transform(pd.DataFrame([raw], columns=columns)).astype(np.float32)
    if X.shape != (1, 8) or not np.isfinite(X).all():
        raise ValueError("Transformation incompatible")
    outputs = []
    for name, model in models.items():
        if name == "mlp":
            score = float(model(X, training=False).numpy().reshape(-1)[0])
        else:
            if model.classes_.tolist() != [0, 1]:
                raise ValueError("Ordre des classes incompatible")
            score = float(model.predict_proba(X)[0, 1])
        threshold = float(metadata["models"][name]["threshold"])
        if not np.isfinite(score) or not 0 <= score <= 1 or not 0 <= threshold <= 1:
            raise ValueError("Score ou seuil invalide")
        predicted = int(score >= threshold)
        outputs.append({"model": name, "raw_score": score,
            "score_type": "model_probability_not_industrially_calibrated",
            "threshold": threshold, "predicted_class": predicted,
            "display_label": "Machine Failure" if predicted else "Normal Operation"})
    return outputs

example = {"Type": "M", "Air temperature [K]": 300.0,
    "Process temperature [K]": 310.0, "Rotational speed [rpm]": 1500,
    "Torque [Nm]": 40.0, "Tool wear [min]": 100}
print(predict_machine(example))
```

## 8. Limites et suite pour la personne 3

Statut : **READY WITH DOCUMENTED LIMITATIONS**. Dataset synthétique, un seul split,
test historiquement consulté, 51 pannes, aucune donnée industrielle externe, aucune validation
de déploiement réel ni garantie de calibration. Ne pas présenter le test comme totalement inédit.

1. Après fusion de l’audit, partir de `main` à jour et créer `feat/streamlit-app` si elle n’existe pas.
2. Créer `requirements-app.txt` incluant les dépendances DL et la version Streamlit validée.
3. Construire la saisie des six champs, les avertissements d’extrapolation et les erreurs décrites ici.
4. Réutiliser les artefacts et les seuils ; afficher les trois résultats et le CSV de comparaison.
5. Tester le navigateur, les cas invalides, l’absence d’un artefact et l’absence de double scaling.
6. Ouvrir une PR avec tests réels ; ne pas modifier les splits ni entraîner sur le test.
