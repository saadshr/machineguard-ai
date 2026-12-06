# Deep Learning – MachineGuard AI

## 1. Présentation

Cette partie du projet **MachineGuard AI** est consacrée au développement de modèles de Deep Learning pour la détection des pannes de machines industrielles.

L'objectif est de construire un réseau de neurones capable de classifier les machines en deux catégories :

- `0` : fonctionnement normal.
- `1` : panne détectée.

Le travail repose sur le dataset **AI4I 2020 Predictive Maintenance**, qui présente un déséquilibre important entre les classes normales et les classes de panne.

## 2. Objectifs

- Développer plusieurs architectures de réseaux de neurones de type MLP.
- Entraîner les modèles avec TensorFlow/Keras.
- Gérer le déséquilibre des classes avec `class_weight`.
- Évaluer les performances à l'aide de plusieurs métriques.
- Optimiser l'architecture et le seuil de classification.
- Comparer les résultats du meilleur modèle Deep Learning avec SVM et Random Forest.

## 3. Données utilisées

Les données sont chargées à partir du fichier `dataset_splits.npz`.

La répartition utilisée dans le notebook est :

| Ensemble | Nombre d'observations |
|---|---:|
| Training | 7 000 |
| Validation | 1 500 |
| Test | 1 500 |
| **Total** | **10 000** |

Le modèle utilise 8 variables d'entrée après le prétraitement.

## 4. Architectures Deep Learning

Trois architectures MLP ont été expérimentées.

### MLP Version 1 – Architecture de base

- Couche d'entrée : 8 caractéristiques.
- Dense : 32 neurones, ReLU.
- Dropout : 0.2.
- Dense : 16 neurones, ReLU.
- Couche de sortie : 1 neurone, Sigmoid.

Paramètres :
- Optimiseur : Adam.
- Fonction de perte : Binary Crossentropy.
- Batch size : 32.
- Maximum : 100 epochs.
- Early Stopping : patience de 10 epochs.

### MLP Version 2 – Architecture élargie

- Dense : 64 neurones, ReLU.
- Dropout : 0.3.
- Dense : 32 neurones, ReLU.
- Couche de sortie : Sigmoid.

Paramètres :
- Optimiseur : Adam.
- Batch size : 64.
- Maximum : 100 epochs.
- Early Stopping : patience de 10 epochs.

### MLP Version 3 – Architecture approfondie

- Dense : 32 neurones, ReLU.
- Dropout : 0.3.
- Dense : 16 neurones, ReLU.
- Dense : 8 neurones, ReLU.
- Couche de sortie : Sigmoid.

Paramètres :
- Optimiseur : Adam.
- Learning rate : 0.0005.
- Batch size : 16.
- Maximum : 50 epochs.
- Early Stopping : patience de 10 epochs.

## 5. Stratégie d'entraînement

Plusieurs techniques sont utilisées pour améliorer l'apprentissage :

- **Class Weights** : attribuer un poids plus important à la classe minoritaire.
- **Dropout** : limiter le surapprentissage.
- **Early Stopping** : arrêter l'entraînement lorsque la perte de validation ne s'améliore plus.
- **Validation Set** : suivre les performances pendant l'entraînement.

## 6. Évaluation des modèles

Les performances sont évaluées à l'aide des métriques suivantes :

| Métrique | Description |
|---|---|
| Accuracy | Proportion de prédictions correctes |
| Precision | Fiabilité des alertes de panne |
| Recall | Capacité à détecter les pannes |
| F1-score | Équilibre entre Precision et Recall |
| ROC-AUC | Capacité de discrimination entre les classes |
| PR-AUC | Performance de détection de la classe minoritaire |

Des visualisations sont également utilisées :

- Training Loss vs Validation Loss.
- Training Accuracy vs Validation Accuracy.
- Confusion Matrix.
- Classification Report.

## 7. Optimisation du modèle

Après l'expérimentation des trois architectures, une étape d'optimisation est réalisée.

Elle comprend :
- La sélection d'une architecture.
- La recherche d'un seuil de classification adapté à l'aide du Validation Set.
- La réévaluation du modèle avec le seuil sélectionné.

L'objectif est d'améliorer la détection des pannes tout en maîtrisant les fausses alertes.

## 8. Comparaison Machine Learning vs Deep Learning

Le meilleur modèle MLP est comparé à deux algorithmes de Machine Learning :

- Support Vector Machine (SVM).
- Random Forest.

La comparaison utilise les mêmes données de test et les mêmes métriques :

- Accuracy.
- Precision.
- Recall.
- F1-score.
- ROC-AUC.
- PR-AUC.

Cette étape permet d'étudier les performances du Deep Learning par rapport aux approches classiques de Machine Learning.

## 9. Technologies utilisées

- Python
- TensorFlow / Keras
- NumPy
- Pandas
- Scikit-learn
- Matplotlib
- Seaborn
- Joblib

## 10. Fichiers produits

À la fin de l'exécution du notebook, les principaux fichiers à conserver sont :

| Fichier | Description |
|---|---|
| `best_mlp_model.keras` | Modèle Deep Learning sélectionné |
| `ml_vs_dl_comparison.csv` | Tableau comparatif ML vs DL |

## 11. Exécution du notebook

1. Installer les dépendances Python.
2. Vérifier la disponibilité du fichier `dataset_splits.npz`.
3. Vérifier les chemins des modèles SVM et Random Forest.
4. Ouvrir `04_deep_learning.ipynb`.
5. Exécuter les cellules dans l'ordre.

**Notebook :** `04_deep_learning.ipynb`

**Projet :** MachineGuard AI – Predictive Maintenance
