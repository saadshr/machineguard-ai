# Deep Learning — MachineGuard AI

Pour l’application : [contrat d’inférence et validation des entrées](docs/STREAMLIT_INTEGRATION_CONTRACT.md).
La vérification globale est détaillée dans [l’audit final ML/DL](results/FINAL_ML_DL_AUDIT_REPORT.md).

Intégration du travail de **Hamid** : [PR originale #1](https://github.com/saadshr/machineguard-ai/pull/1),
commit `7042121e0f7b0cca5b6ef681388d9ee12583fd02`. Les trois architectures d’origine sont conservées.
Le notebook corrigé a été exécuté intégralement dans un kernel neuf sous Python 3.12,
TensorFlow 2.22.0 et Keras 3.16.0, sur CPU Windows.

## Rôle et contrat des données

Détecter le label courant `Machine failure` : 0 = normal, 1 = panne.
Le dataset AI4I 2020 est synthétique. Le module charge les splits existants, sans relancer
le preprocessing ni réentraîner Random Forest/SVM :

- Train : 7 000 lignes, dont 237 pannes ; seuls ces labels déterminent les class weights.
- Validation : 1 500 lignes, dont 51 pannes ; early stopping, architecture et seuils.
- Test : 1 500 lignes, dont 51 pannes ; comparaison finale sur les mêmes lignes pour les trois modèles.

Entrées brutes : Type, température air [K], température process [K], vitesse [rpm], couple [Nm], usure [min].
Le `ColumnTransformer` du notebook 02 produit exactement huit colonnes float32 :
cinq numériques standardisées, puis Type_L, Type_M, Type_H.
Son scaler a été ajusté sur le train uniquement. Le notebook 04 vérifie les moyennes,
variances, UDI ordonnés, labels, transformations et empreintes des artefacts.
UDI, Product ID, cible, TWF, HDF, PWF, OSF et RNF sont exclus des prédicteurs.
Aucune imputation, suppression de panne ou nouvelle normalisation n’est introduite.

## Trois architectures préservées

- **MLP_V1** : entrée 8 → Dense 32 ReLU → Dropout 0.2 → Dense 16 ReLU → Dense 1 sigmoid.
  Adam 0.001 ; batch size 32 ; maximum 100 epochs.
- **MLP_V2** : entrée 8 → Dense 64 ReLU → Dropout 0.3 → Dense 32 ReLU → Dense 1 sigmoid.
  Adam 0.001 ; batch size 64 ; maximum 100 epochs.
- **MLP_V3** : entrée 8 → Dense 32 ReLU → Dropout 0.3 → Dense 16 ReLU → Dense 8 ReLU → Dense 1 sigmoid.
  Adam 0.0005 ; batch size 16 ; maximum 50 epochs.

Tous utilisent Binary Crossentropy, les class weights du train et
`EarlyStopping(monitor="val_loss", patience=10, restore_best_weights=True)`.
Les métriques Keras originales sont conservées comme suivi d’entraînement.
Le `pr_auc` Keras est une approximation d’intégrale PR ; **les métriques finales emploient
Average Precision de scikit-learn**, commune à RF, SVM et MLP.

## Sélection et seuils

La meilleure architecture maximise l’**AP de validation** ; à égalité : F1 à 0.5,
recall à 0.5, puis première architecture dans l’ordre V1/V2/V3.
Aucun score du test n’intervient dans cette décision.

- **MLP_V1** : AP validation **0.6592**, 57 epochs exécutées, meilleur `val_loss` à l’epoch 47, fit mesuré 46.18 s.
- **MLP_V2** : AP validation **0.6512**, 44 epochs exécutées, meilleur `val_loss` à l’epoch 34, fit mesuré 19.49 s.
- **MLP_V3** : AP validation **0.6179**, 50 epochs exécutées, meilleur `val_loss` à l’epoch 46, fit mesuré 69.75 s.

Architecture retenue : **MLP_V1**. Les meilleurs poids issus de l’early stopping sont
utilisés directement, sans un quatrième réentraînement après sélection.
Cela corrige le problème original de seuil associé à un modèle devenu différent.

Pour chaque modèle, choisir sur validation le seuil qui maximise le F1 avec recall ≥ 0.80,
objectif académique illustratif. À égalité : recall, precision, puis seuil supérieur.
Un repli sur le F1 sans contrainte est prévu et enregistré ; les informations effectives sont dans metadata.
RF utilise `predict_proba`, SVM ses probabilités déjà calibrées en interne sur le train (`probability=True`),
MLP la sortie sigmoid. Les seuils appartiennent à leurs modèles : leur valeur numérique
ne mesure pas la qualité relative des modèles. Aucun fit n’a lieu après le choix des seuils.
Les seuils RF/SVM recalculés correspondent à ceux du notebook 03 ; leurs artefacts restent inchangés.

## Résultats finaux réellement exécutés

- **random_forest** — seuil 0.12500000 ; accuracy 0.9507 ; precision 0.3945 ; recall 0.8431 ; F1 0.5375 ; ROC-AUC 0.9780 ; AP 0.7499 ; TN/FP/FN/TP : 1383/66/8/43.
- **svm** — seuil 0.11989645 ; accuracy 0.9387 ; precision 0.3306 ; recall 0.7843 ; F1 0.4651 ; ROC-AUC 0.9671 ; AP 0.6208 ; TN/FP/FN/TP : 1368/81/11/40.
- **mlp** — seuil 0.61732167 ; accuracy 0.9493 ; precision 0.3874 ; recall 0.8431 ; F1 0.5309 ; ROC-AUC 0.9721 ; AP 0.6694 ; TN/FP/FN/TP : 1381/68/8/43.

Les AUC utilisent les scores continus ; les autres métriques utilisent le seuil de validation propre
à chaque modèle. `pr_auc` signifie `sklearn.metrics.average_precision_score`.
Le temps CSV concerne le fit du candidat retenu, hors recherche, preprocessing et évaluation.
Les classification reports complets sont dans les sorties du notebook et dans
`metadata["deep_learning"]["classification_reports"]`.

![Comparaison finale sur les mêmes observations](results/figures/16_ml_dl_comparison.png)

<details>
<summary>Courbes d’apprentissage, matrice de confusion et courbes ROC / PR</summary>

![Loss et accuracy des trois architectures](results/figures/13_dl_training_curves.png)
![Matrice de confusion du MLP retenu](results/figures/14_dl_confusion_matrix.png)
![Courbes ROC et PR des trois modèles](results/figures/15_ml_dl_curves.png)

</details>

Comparer AP, recall, precision, faux négatifs et fausses alertes conjointement.
Aucune conclusion générale « Deep Learning supérieur au Machine Learning » ne découle de ce seul benchmark.

## Installation et exécution après clonage

Depuis la racine du dépôt, dans PowerShell :

```powershell
git clone https://github.com/saadshr/machineguard-ai.git
cd machineguard-ai
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dl.txt
python -m pip check
jupyter notebook
```

Si le dépôt est déjà cloné, ne pas le cloner une seconde fois : mettre `main` à jour avec
`git pull --ff-only origin main` après avoir préservé ses changements locaux.
Linux/macOS : `python3 -m venv .venv`, puis `source .venv/bin/activate` ; ces plateformes ne sont pas testées ici.
Sans activation PowerShell, utiliser `.venv\Scripts\python.exe` et `.venv\Scripts\jupyter.exe`.
Choisir le kernel de cet environnement et faire **Restart Kernel and Run All** sur
`notebooks/04_deep_learning.ipynb`. Les notebooks 01–03 ne sont pas à relancer pour utiliser les artefacts livrés.
04 fonctionne depuis la racine ou `notebooks/` et crée ses dossiers de sortie si nécessaire.

Reproduction : seed 42, CPU, opérations déterministes, oneDNN désactivé et un thread par pool.
Le kernel doit être neuf, car TensorFlow doit être configuré avant son initialisation.
La reproductibilité entre d’autres versions, systèmes ou matériels n’est pas garantie.
Les dépendances directes sont fixées ; toutes les dépendances transitives ne sont pas verrouillées.

## Artefacts et intégration Streamlit

- `models/best_mlp_model.keras` : réseau sélectionné, chargeable sans classes personnalisées.
- `results/ml_vs_dl_comparison.csv` : trois lignes `random_forest`, `svm`, `mlp`, schema identique à `ml_metrics.csv`.
- `results/metadata.json` : entrée `models.mlp`, chemin `artifacts.mlp`, seuils, sélection,
  versions, classification reports et empreintes reliant modèles, données et résultats.
- `results/figures/13_*.png` à `16_*.png` : quatre figures générées à 180 DPI.
- `tests/test_deep_learning.py` : tests d’intégration reproductibles.
- `results/DEEP_LEARNING_INTEGRATION_REPORT.md` : audit, corrections, preuves et limites.

Depuis la racine, exemple de chargement d’un array **déjà prétraité** :

```python
import json
import numpy as np
import tensorflow as tf

with open("results/metadata.json", encoding="utf-8") as file:
    metadata = json.load(file)
data = np.load("data/processed/dataset_splits.npz", allow_pickle=False)
model = tf.keras.models.load_model("models/best_mlp_model.keras")
scores = model(data["X_test"][:1], training=False).numpy().ravel()
threshold = metadata["models"]["mlp"]["threshold"]
prediction = int(scores[0] >= threshold)
print({"score": float(scores[0]), "threshold": threshold, "prediction": prediction})
```

Avec une observation brute : appliquer `models/preprocessor.joblib` **une seule fois**,
convertir le résultat en float32, puis appeler le MLP. Ne pas appliquer le préprocesseur aux arrays du NPZ.
L’étudiant 3 peut utiliser le modèle directement sans réentraînement.

## Tests et limites

La suite globale inclut désormais l’application : installer ses dépendances pour exécuter les 27 tests.
Pour vérifier uniquement les 11 tests DL historiques avec requirements-dl.txt, utiliser
`python -m unittest discover -s tests -p test_deep_learning.py -v`.

```powershell
python -m pip install -r requirements-app.txt
python -m unittest discover -s tests -v
```

La suite vérifie notebooks, syntaxe, preprocessing, membership, empreintes, architecture,
seuils optimaux sur validation, métriques recalculées, maintien des résultats ML, inférence brute,
figures et un entraînement court répété avec la même seed. Elle ne réentraîne pas les trois expériences.
Le test court valide le comportement déterministe local, pas une reproductibilité universelle.

Le test partagé a **déjà été inspecté** dans la contribution originale et dans la partie ML.
La correction supprime toute sélection sur test dans le nouveau code, sans rendre ce test historiquement inédit.
Un nouveau jeu externe indépendant serait nécessaire pour une évaluation confirmatoire.
Les 27 désaccords cible/modes sont conservés ; le split aléatoire ne valide pas la généralisation temporelle.
Les scores ne sont pas des probabilités de panne future calibrées sur une usine réelle.
L’interface Streamlit est livrée ; consulter le [guide applicatif](docs/STREAMLIT_APPLICATION_GUIDE.md) pour l’installation et les tests.

Références techniques : [installation TensorFlow](https://www.tensorflow.org/install/pip),
[opérations déterministes](https://www.tensorflow.org/api_docs/python/tf/config/experimental/enable_op_determinism),
[EarlyStopping](https://www.tensorflow.org/api_docs/python/tf/keras/callbacks/EarlyStopping).
