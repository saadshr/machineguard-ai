<div align="center">

# MachineGuard AI

[Présentation finale (PDF)](presentation/MachineGuard_AI_Presentation_finale_Saad_Sahraoui_Hassan_Hamid.pdf) · [Source PowerPoint finale](presentation/MachineGuard_AI_Presentation_finale_Saad_Sahraoui_Hassan_Hamid.pptx.pptx) · [Rapport technique (PDF)](reports/latex/output/MachineGuard_AI_Rapport_Final.pdf)


### Industrial Predictive Maintenance

**Des mesures machine aux décisions de maintenance : une base commune pour Data Science, Machine Learning et Deep Learning.**

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![scikit-learn 1.8.0](https://img.shields.io/badge/scikit--learn-1.8.0-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.22.0-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebooks-F37626?style=for-the-badge&logo=jupyter&logoColor=white)](https://jupyter.org/)

[![NumPy](https://img.shields.io/badge/NumPy-2.4.3-013243?style=flat-square&logo=numpy&logoColor=white)](https://numpy.org/)
[![pandas](https://img.shields.io/badge/pandas-3.1.1-150458?style=flat-square&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-3.10.8-11557C?style=flat-square)](https://matplotlib.org/)
[![Seaborn](https://img.shields.io/badge/Seaborn-0.13.2-4C72B0?style=flat-square)](https://seaborn.pydata.org/)
[![Git](https://img.shields.io/badge/Git-Collaboration-F05032?style=flat-square&logo=git&logoColor=white)](https://git-scm.com/)

**Étudiant 1 : terminé et vérifié · Étudiant 2 : Deep Learning intégré · Étudiant 3 : application Streamlit livrée**

[Galerie 4K](#galerie-streamlit-4k) · [Démarrer](#demarrer) · [Étudiant 2 — MLP](#etudiant-2) · [Étudiant 3 — Streamlit](#etudiant-3) · [Contribuer](#contribuer) · [Résultats](#resultats)

</div>

**Contrats techniques de l’application :** consulter le [contrat d’intégration](docs/STREAMLIT_INTEGRATION_CONTRACT.md)
et le [rapport d’audit global ML/DL](results/FINAL_ML_DL_AUDIT_REPORT.md).

---

> [!IMPORTANT]
> **Pour les deux camarades : les données préparées et les modèles ML sont déjà livrés.**
> Cloner le dépôt, installer l’environnement et vérifier les artefacts suffit pour commencer.
> Il n’est pas nécessaire de relancer les notebooks 01 à 03 ni de réentraîner Random Forest ou SVM.

Le projet détecte la **panne courante** à partir de six attributs du dataset synthétique AI4I 2020.
Il s’agit d’un projet académique Industry 4.0, sans estimation de date de panne ni de Remaining Useful Life.
La contribution livrée couvre l’EDA, le preprocessing, les splits partagés, Random Forest, SVM, trois architectures MLP et leur comparaison.
Les trois MLP TensorFlow/Keras de Hamid sont intégrés et évalués ; **l’application Streamlit est livrée**.

<a id="demarrer"></a>
## 1. Démarrer — procédure commune aux deux camarades

### Étape 1 — Préparer l’accès et les outils

Installer **Git** et **Python 3.12**, puis ouvrir PowerShell ou le terminal de VS Code.
Le projet a été exécuté sous Windows avec Python 3.12.1. Python 3.11 est compatible avec
les versions déclarées mais n’a pas été testé ici. Un compte GitHub est nécessaire pour proposer ses changements.

```powershell
git --version
python --version
```

Le dépôt étant public, **aucune invitation n’est nécessaire pour le cloner**.
Pour pousser une branche dans `saadshr/machineguard-ai`, il faut un accès en écriture :
le propriétaire ajoute chaque camarade dans **Settings → Collaborators**, puis le camarade accepte l’invitation.
Sans cet accès, utiliser le parcours Fork ci-dessous avant le premier push.

### Étape 2 — Cloner le dépôt sur sa machine

Depuis le dossier où vous rangez vos projets :

```powershell
git clone https://github.com/saadshr/machineguard-ai.git
cd machineguard-ai
git remote -v
git status
```

Résultat attendu : branche `main`, répertoire de travail propre et remote `origin`
pointant vers `https://github.com/saadshr/machineguard-ai.git`.
Garder le terminal à la **racine `machineguard-ai/`** pour les commandes et exemples suivants.

<details>
<summary><strong>Pas d’accès en écriture ? Utiliser un Fork</strong></summary>

1. Ouvrir [le dépôt GitHub](https://github.com/saadshr/machineguard-ai), cliquer **Fork**, puis **Create fork** sous son propre compte.
2. Après le clonage ci-dessus, remplacer `VOTRE_LOGIN` par son identifiant GitHub dans ces commandes :

```powershell
git remote rename origin upstream
git remote add origin https://github.com/VOTRE_LOGIN/machineguard-ai.git
git remote -v
```

`origin` désigne alors votre Fork ; `upstream` désigne le projet commun.
Les commandes de push vers `origin` des sections suivantes restent les mêmes.
La Pull Request devra cibler `saadshr/machineguard-ai`, branche `main`.

</details>

### Étape 3 — Créer et installer l’environnement

**Windows PowerShell :**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

**Linux / macOS :**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

Résultat attendu de `pip check` : `No broken requirements found.`
L’environnement Windows a été validé ; Linux et macOS ne l’ont pas été dans cette contribution.

> [!TIP]
> Si PowerShell bloque l’activation, utiliser directement `.venv\Scripts\python.exe` à la place de `python`
> dans les commandes suivantes. Cela évite de modifier la politique de sécurité de la machine.
> Pour ouvrir Jupyter sans activation : `.venv\Scripts\jupyter.exe notebook`.

### Étape 4 — Vérifier que les livrables sont utilisables

Ouvrir l’interpréteur avec `python`, coller ce bloc, puis utiliser `exit()` pour revenir au terminal.
Ce contrôle charge les artefacts existants ; il n’entraîne aucun modèle.

```python
from pathlib import Path
import hashlib
import json
import joblib
import numpy as np

with open("results/metadata.json", encoding="utf-8") as file:
    metadata = json.load(file)
data = np.load("data/processed/dataset_splits.npz", allow_pickle=False)
assert data["X_train"].shape == (7000, 8)
assert data["X_val"].shape == data["X_test"].shape == (1500, 8)
assert data["X_train"].dtype == np.float32
assert hashlib.sha256(Path("data/raw/ai4i2020.csv").read_bytes()).hexdigest() == metadata["dataset"]["sha256"]
preprocessor = joblib.load("models/preprocessor.joblib")
for name in ("random_forest", "svm"):
    model = joblib.load(f"models/{name}.joblib")
    assert model.predict_proba(data["X_test"][:1]).shape == (1, 2)
    assert 0 <= metadata["models"][name]["threshold"] <= 1
print("OK : splits, empreinte UCI, preprocessor, modeles et seuils disponibles.")
```

Si le message `OK` apparaît, passer directement à **sa section de travail** ci-dessous.
Les dépendances communes sont fixées dans `requirements.txt` ; les fichiers joblib nécessitent
notamment **scikit-learn 1.8.0**. Charger uniquement des artefacts provenant d’une source de confiance.

<a id="etudiant-2"></a>
## 2. Étudiant 2 — module Deep Learning intégré

Le travail de **Hamid** est disponible : trois architectures MLP_V1/V2/V3, sélection sur validation,
modèle Keras et comparaison cohérente avec RF/SVM. Les commits originaux de la PR #1 sont conservés.
Les couches et paramètres des trois architectures restent ceux de la contribution originale.

**Pour utiliser le module, après le clonage et l’environnement commun de la section 1 :**

```powershell
python -m pip install -r requirements-dl.txt
python -m pip check
python -m unittest discover -s tests -p test_deep_learning.py -v
jupyter notebook
```

Choisir le kernel de `.venv`. Pour reproduire l’expérience, exécuter intégralement
`notebooks/04_deep_learning.ipynb` depuis un kernel neuf. Il charge les splits existants,
entraîne les trois MLP, sélectionne l’architecture et les seuils sur validation, puis évalue le test commun.
Ne pas relancer 01–03 ni refaire les splits pour utiliser le modèle livré.

**Livrables disponibles :**

- `models/best_mlp_model.keras` ; seuil dans `metadata["models"]["mlp"]["threshold"]`.
- `results/ml_vs_dl_comparison.csv` ; trois modèles sur les mêmes 1 500 observations de test.
- `results/figures/13_*.png` à `16_*.png` ; entraînement, confusion matrix et comparaison.
- [README_DL.md](README_DL.md) ; architectures, installation, résultats et exemple d’inférence.
- [Rapport d’intégration](results/DEEP_LEARNING_INTEGRATION_REPORT.md) ; audit et validation.

Pour poursuivre les expériences : partir du `main` mis à jour et créer une branche dédiée,
par exemple `git switch -c feat/deep-learning-improvements`. Garder les huit entrées et les splits
communs ; sélectionner architecture et seuil uniquement sur validation. Le test historique a déjà été
consulté : une nouvelle preuve confirmatoire nécessite un jeu externe indépendant.

<a id="etudiant-3"></a>
## 3. Application Streamlit — Personne 3 : Saad

L’application est livrée : **Overview**, **Predict Machine Failure**, **Model Performance** et **About Project**.
Elle charge les trois modèles validés, applique le préprocesseur une fois et conserve les seuils propres
à chaque modèle. Les erreurs et désaccords sont explicites ; aucun ensemble, RUL ou calendrier de panne n’est inventé.

### Installer et lancer après clonage

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-app.txt
python -m pip check
python -m streamlit run app.py
```

Depuis un dossier vide, cloner d’abord le dépôt avec la commande de la section 1.
Ouvrir l’URL locale indiquée, généralement http://127.0.0.1:8501. Si l’activation PowerShell est bloquée,
utiliser `.venv\Scripts\python.exe` dans les deux commandes Python après la création de l’environnement.
Linux/macOS : `source .venv/bin/activate` ; plateformes non testées ici.

Environnement validé : **Python 3.12.1, Streamlit 1.68.0, Plotly 7.2.0**, dépendances ML/DL inchangées.
L’application reste limitée à la machine locale ; aucun hébergement public n’est déployé.

### Fonctionnalités

- Six paramètres bruts, unités, aides et validation ; valeurs hors plage observée acceptées avec avertissement.
- RF, SVM et MLP_V1 indépendants, scores et seuils visibles, aucun résultat normal de substitution après erreur.
- Ressources en cache, contrôles d’empreintes et de schema, fonctionnement partiel si un modèle manque.
- Métriques historiques exactes, matrice de confusion sélectionnable et téléchargement du CSV.
- Navigation native, formulaire responsive, reset, persistance des saisies et textes alternatifs des graphiques.
- Exploration des 10 000 observations, prévalence par Type, courbes ROC/PR interactives réconciliées
  avec les métriques livrées et importance du Random Forest sauvegardé, avec limites explicites.

La finition visuelle « Industrial Intelligence » associe une palette marine/menthe, un monogramme MG,
une sidebar rétractable, des panneaux analytiques et des états de focus/mouvement cohérents.
Les captures et contrôles actuels sont décrits dans le **[rapport visuel](docs/premium/README.md)**.
Le [rapport de refonte précédent](docs/redesign/REDESIGN_REPORT.md) conserve les décisions analytiques.

<a id="galerie-streamlit-4k"></a>
### L’application en images — captures 4K et mockups

Quatre vues réelles de l’application, présentées dans des **mockups de navigateur**.
Les captures originales mesurent **3840 × 2160 px** (DPR 2) ; les compositions mesurent
**4480 × 2520 px** et conservent le contenu à son échelle native, sans agrandissement.
Cliquer sur chaque image pour ouvrir la capture 4K originale.

**Overview — contexte des machines et exploration des données**

[![Mockup navigateur : vue Overview de MachineGuard AI](docs/showcase/streamlit-4k/mockups/overview-browser.png)](reports/latex/figures/streamlit/overview_4k.png)

**Prediction — décisions indépendantes de Random Forest, SVM et MLP**

[![Mockup navigateur : résultats des trois modèles et seuils de décision](docs/showcase/streamlit-4k/mockups/prediction-browser.png)](reports/latex/figures/streamlit/prediction_results_4k.png)

**Model Performance — métriques historiques et analyse des erreurs**

[![Mockup navigateur : performances historiques, erreurs et courbes des modèles](docs/showcase/streamlit-4k/mockups/performance-browser.png)](reports/latex/figures/streamlit/performance_4k.png)

**About Project — méthodologie, données et limites**

[![Mockup navigateur : méthodologie et provenance du projet MachineGuard AI](docs/showcase/streamlit-4k/mockups/about-browser.png)](reports/latex/figures/streamlit/about_4k.png)

[Originaux et reproduction des mockups](docs/showcase/streamlit-4k/README.md).
Les vues montrent un viewport de bureau ; ouvrir les originaux pour lire les détails.

<details>
<summary>Voir aussi le formulaire et la vue mobile</summary>

[![Formulaire de prédiction — capture originale 4K](reports/latex/figures/streamlit/prediction_filled_4k.png)](reports/latex/figures/streamlit/prediction_filled_4k.png)

![Vue mobile réelle](docs/premium/overview-mobile.png)

</details>

### Architecture et vérification

`app.py` → `pages/` → présentation `app_src/views.py` ; logique séparée dans `artifacts.py`,
`validation.py`, `inference.py` et `analytics.py`. Thème natif dans `.streamlit/config.toml`, styles propres
dans `assets/styles.css`. `requirements-app.txt` inclut `requirements-dl.txt` et fixe les deux dépendances UI.

```powershell
python -m unittest discover -s tests -v
```

**31 tests Python/AppTest réussis**, dont les 14 tests historiques conservés.
Playwright a vérifié les quatre pages aux formats 1440×1000, 768×1024, 390×844 et 320×800,
ainsi que saisies, erreurs, reset, extrapolation, désaccord réel, persistance, courbes, exports et matrice au clavier.
Les captures avant/après sont réelles et inspectées. Les 32 fichiers scientifiques recensés sont inchangés.

Voir le **[guide complet de l’application](docs/STREAMLIT_APPLICATION_GUIDE.md)** pour l’architecture,
les états d’erreur, AppTest, le scénario Playwright et les limites, notamment les sondages de bootstrap
Streamlit lors d’ouvertures directes de liens profonds. Les scores restent ceux d’un benchmark synthétique,
sans validation industrielle, calibration réelle garantie ou estimation de panne future.

<a id="contribuer"></a>
## 4. Contribuer — partager son travail avec l’équipe

### Avant chaque commit

```powershell
git status
git diff
```

Exécuter les contrôles de sa partie et sélectionner les fichiers explicitement.
Ne jamais committer `.venv/`, `.env`, des tokens, caches ou captures temporaires.
Les exemples ci-dessous s’utilisent **après avoir créé et vérifié les fichiers indiqués** :

**Étudiant 2 — pour de futures modifications validées des fichiers existants :**

```powershell
git add -- notebooks/04_deep_learning.ipynb models/best_mlp_model.keras results/ml_vs_dl_comparison.csv results/metadata.json requirements-dl.txt
git diff --cached
git commit -m "feat(dl): train and evaluate MLP on shared splits"
git push -u origin feat/deep-learning-improvements
```

**Étudiant 3 :**

```powershell
git add -- app.py requirements-app.txt
git diff --cached
git commit -m "feat(app): implement Streamlit prediction interface"
git push -u origin feat/streamlit-app
```

Ajouter séparément les nouvelles figures et la documentation avec leurs chemins exacts,
en plusieurs commits cohérents si nécessaire. Éviter de réécrire le README en entier : compléter
sa section et conserver les informations de l’autre étudiant.

### Ouvrir une Pull Request

1. Sur GitHub, ouvrir **Pull requests → New pull request**.
2. Choisir **base : `main`** et **compare : sa branche**.
3. Pour un Fork, cliquer **compare across forks**, puis choisir son Fork comme source
   et `saadshr/machineguard-ai` comme dépôt de destination.
4. Décrire les changements, les résultats réels, les tests exécutés et les limites restantes.
5. Faire relire la Pull Request par un autre membre avant la fusion.

Cloner donne une copie locale ; **commit** enregistre localement ; **push** envoie la branche ;
la **Pull Request** permet sa revue avant intégration à `main`.

### Récupérer les changements de l’équipe

Avec un accès direct, une fois ses changements locaux commités :

```powershell
git switch main
git pull --ff-only origin main
git switch feat/streamlit-app
git merge main
```

Remplacer `feat/streamlit-app` par `feat/deep-learning-improvements` pour l’étudiant 2.
Avec un Fork, remplacer `git pull --ff-only origin main` par :

```powershell
git fetch upstream
git merge --ff-only upstream/main
```

Exécuter ces deux commandes en étant sur `main`, puis revenir sur sa branche et faire `git merge main`.
Si une fusion signale un conflit, le résoudre avec l’équipe avant de continuer ; ne pas utiliser de force push.

---

<a id="resultats"></a>
## 5. Résultats livrés — Machine Learning et Deep Learning

Les AUC utilisent `predict_proba(... )[:, 1]`, jamais les classes binaires.
**PR-AUC désigne ici `average_precision_score` (Average Precision/AP)**, et non une intégrale
trapézoïdale. Seules les décisions binaires appliquent les seuils issus de validation.
Le temps mesuré concerne uniquement le fit du candidat retenu, hors autres essais et preprocessing.

- **random_forest** : AP = 0.7499, ROC-AUC = 0.9780, precision = 0.3945, recall = 0.8431, F1 = 0.5375, accuracy = 0.9507. Seuil = 0.12500000. TN/FP/FN/TP = 1383/66/8/43. Entraînement du candidat retenu : 2.37 s.
- **svm** : AP = 0.6208, ROC-AUC = 0.9671, precision = 0.3306, recall = 0.7843, F1 = 0.4651, accuracy = 0.9387. Seuil = 0.11989645. TN/FP/FN/TP = 1368/81/11/40. Entraînement du candidat retenu : 3.85 s.

`random_forest` détecte 43 des 51 pannes du test et produit 66 fausses alertes. `svm` détecte 40 des 51 pannes du test et produit 81 fausses alertes. Le meilleur recall revient à `random_forest`. Les AP dépassent largement la prévalence du test ; cela reste compatible avec un benchmark synthétique structuré, sans preuve de performance terrain.

![Comparaisondes métriques de test : table générée](results/figures/11_ml_comparison.png)

<details>
<summary><strong>Voir les matrices de confusion et les courbes ROC / Precision–Recall</strong></summary>

![Matrice de confusion Random Forest](results/figures/07_rf_confusion_matrix.png)
![Matrice de confusion SVM](results/figures/08_svm_confusion_matrix.png)
![Courbes ROC sur test](results/figures/09_roc_comparison.png)
![Courbes Precision–Recall sur test](results/figures/10_pr_comparison.png)

</details>

Ces **12 PNG à 180 DPI** sont issus des exécutions réelles. Les tables sont des figures générées, pas des captures d’écran de Jupyter.

### Deep Learning intégré

Architecture sélectionnée sur validation : **MLP_V1**, AP validation **0.6592**.

- **random_forest** — seuil 0.12500000 ; accuracy 0.9507 ; precision 0.3945 ; recall 0.8431 ; F1 0.5375 ; ROC-AUC 0.9780 ; AP 0.7499 ; TN/FP/FN/TP : 1383/66/8/43.
- **svm** — seuil 0.11989645 ; accuracy 0.9387 ; precision 0.3306 ; recall 0.7843 ; F1 0.4651 ; ROC-AUC 0.9671 ; AP 0.6208 ; TN/FP/FN/TP : 1368/81/11/40.
- **mlp** — seuil 0.61732167 ; accuracy 0.9493 ; precision 0.3874 ; recall 0.8431 ; F1 0.5309 ; ROC-AUC 0.9721 ; AP 0.6694 ; TN/FP/FN/TP : 1381/68/8/43.

![Comparaison commune RF, SVM et MLP](results/figures/16_ml_dl_comparison.png)

Les seuils RF/SVM sont recalculés sur validation et identiques à ceux du notebook 03.
Leurs modèles et résultats historiques restent inchangés. Le MLP est évalué après sélection,
sans réentraînement ultérieur. Voir [README_DL.md](README_DL.md) pour les détails et limites.

## 6. Données et attribution

[AI4I 2020 Predictive Maintenance Dataset — UCI](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset),
2020, [DOI 10.24432/C5HS5C](https://doi.org/10.24432/C5HS5C).
Le dataset est distribué sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Cette licence concerne les données ; elle ne vaut pas licence générale du code du dépôt.
L'article introductif de S. Matzka (2020), *Explainable Artificial Intelligence for Predictive Maintenance Applications*,
est référencé sur la fiche UCI. Le CSV original, non modifié, est inclus dans le dépôt.

Téléchargement officiel :
https://archive.ics.uci.edu/ml/machine-learning-databases/00601/ai4i2020.csv

- 10 000 observations et 14 colonnes originales.
- Entrées, dans cet ordre : `Type`, `Air temperature [K]`, `Process temperature [K]`,
  `Rotational speed [rpm]`, `Torque [Nm]`, `Tool wear [min]`.
- `Type` désigne une variante de qualité L, M ou H. Températures en kelvin,
  vitesse en rpm, couple en Nm, usure en minutes.
- Cible `Machine failure` : 0 = état normal, 1 = panne courante.
- `UDI` et `Product ID` sont des identifiants exclus des prédicteurs.
- `TWF`, `HDF`, `PWF`, `OSF`, `RNF` décrivent des modes de panne : exclus pour éviter la fuite de cible.

Les données sont **synthétiques**, sans preuve de performance sur un parc industriel réel.
Le découpage aléatoire par ligne ne démontre pas la généralisation temporelle ou à de nouvelles machines.
L'EDA globale est descriptive ; les scores du test n'interviennent dans aucun réglage.
Cette étude n'est pas une expérience confirmatoire entièrement aveugle.

## 7. Exploration et qualité des données

Le dataset contient **339 pannes (3,39 %) et 9 661 états normaux (96,61 %)**.
Prédire toujours « normal » atteint 96,61 % d'accuracy mais un recall de panne nul.
L'accuracy seule est donc insuffisante. Les graphiques de corrélation utilisent uniquement
les cinq prédicteurs numériques, sans identifiant ni indicateur de panne.

Corrélation air/process : **0.876** ; vitesse/couple : **-0.875**. Le couple médian vaut 39.9 Nm en état normal contre 53.7 Nm en panne ; l'usure médiane vaut respectivement 107.0 et 165.0 min. Ces associations descriptives ne prouvent pas de causalité. Les classes se recouvrent.

Aucune cellule manquante, aucun doublon de ligne complète, aucun UDI ni Product ID dupliqué.
Les catégories et types numériques sont contrôlés ; les valeurs numériques sont finies,
les températures, vitesses et couples sont positifs, et l'usure est non négative.
Ces contrôles ne constituent pas des limites physiques certifiées de capteurs.
**27 lignes présentent un désaccord entre `Machine failure` et le OR des cinq modes.**
La cible originale reste la référence ; ces lignes sont montrées dans les notebooks et conservées.
Aucune suppression d'outlier, panne ou observation rare ; aucune imputation ni correction silencieuse.

<details>
<summary><strong>Voir les 6 figures d’exploration</strong></summary>

![Premières lignes: figure de table générée](results/figures/01_dataset_overview.png)
![Déséquilibre de classe](results/figures/02_class_distribution.png)
![Distributions numériques avec unités](results/figures/03_numeric_distributions.png)
![Corrélations des prédicteurs](results/figures/04_correlation_heatmap.png)
![Distributions selon la cible](results/figures/05_failure_comparison.png)
![Répartition et taux de panne par Type](results/figures/12_type_distribution.png)

</details>

## 8. Méthodologie et architecture

```mermaid
flowchart LR
    A[CSV original UCI] --> B[Audit et EDA]
    B --> C[Six prédicteurs et cible]
    C --> D[Split stratifié 70 / 15 / 15]
    D --> E[Fit preprocessing sur train uniquement]
    E --> F[Arrays communs à 8 colonnes]
    F --> G[Train RF et SVM]
    F --> L[Train trois MLP]
    L --> M[Validation AP et seuil MLP]
    M --> I
    G --> H[Validation : candidats et seuils]
    H --> I[Test : évaluation finale]
    E --> J[Preprocessor sauvegardé]
    H --> K[Modèles et metadata]
    classDef source fill:#e8f1fb,stroke:#2563eb,color:#102a43
    classDef process fill:#e8f7f5,stroke:#0f766e,color:#123b36
    classDef evaluation fill:#fff3df,stroke:#b45309,color:#62350c
    class A,B,C source
    class D,E,F,J process
    class G,H,I,K evaluation
```

Le choix minimal est de conserver la logique dans trois notebooks pédagogiques,
avec des artefacts séparés pour permettre l'inférence et le travail d'équipe sans réentraînement.

### Split et preprocessing

Deux appels à `train_test_split`, chacun stratifié et avec `random_state=42` :
70 % train / 30 % restant, puis partage égal du restant en validation et test.
Les UDI sont sauvegardés **dans l'ordre des arrays** dans `metadata.json` ; les ensembles
sont disjoints, couvrent les 10 000 lignes et sont reproductibles.

- **train** : 7000 lignes, 6763 normales et 237 pannes.
- **val** : 1500 lignes, 1449 normales et 51 pannes.
- **test** : 1500 lignes, 1449 normales et 51 pannes.

Le `ColumnTransformer` ajuste un `StandardScaler` sur les cinq colonnes numériques du train
uniquement : soustraction de la moyenne et division par l'écart-type du train.
Le `OneHotEncoder` encode Type en trois indicatrices, dans l'ordre explicite **L, M, H**.
`handle_unknown="ignore"` produit trois zéros pour une catégorie inconnue ; l'application doit
néanmoins valider L/M/H pour détecter une faute de saisie.
L'ordre final est **cinq numériques standardisées, Type_L, Type_M, Type_H**, soit **8 features**.
Les noms exacts sont disponibles dans `feature_names.json`.

`fit_transform(X_train)` est suivi uniquement de `transform(X_val)` et `transform(X_test)`.
Les matrices denses sont en `float32`, les labels binaires en `int64`.
Moyennes, variances et nombre d'observations du scaler sont comparés au train.
Les arrays exportés sont comparés aux transformations du préprocesseur rechargé.

![Résumé du split et du preprocessing](results/figures/06_preprocessing_summary.png)

### Modèles, déséquilibre et sélection

Random Forest agrège des arbres de décision pour capturer des relations non linéaires.
SVC utilise un kernel RBF sensible aux distances : la standardisation est indispensable.
Les deux familles utilisent `class_weight="balanced"`, calculé à partir des labels du train.
Aucun SMOTE : la pondération réduit les dépendances et facilite la reproduction sur ce projet court.
La validation et le test conservent leur prévalence d'origine.

Trois candidats RF (200 arbres ; profondeur/feuille : None/1, 12/2, None/4) et
trois SVC (`C` = 0.5, 2, 10 ; `gamma="scale"`, `probability=True`) sont testés.
`random_state=42` est fixé pour chaque modèle. Les sorties et metadata conservent les six essais.
Critère principal : **Average Precision sur validation**. À égalité : recall à 0.5,
puis F1 à 0.5, puis moins de FN, puis premier candidat.

Pour chaque candidat gagnant, le seuil maximise le F1 de validation sous contrainte
de recall ≥ 0.80, objectif académique illustratif. À égalité : recall supérieur, precision
supérieure, puis seuil supérieur. Si la contrainte est impossible, repli sur le meilleur F1
sans contrainte ; ce repli est enregistré. Aucun repli n'a été nécessaire dans cette exécution.
Le modèle reste ajusté sur le train ; aucun refit sur validation ni réglage sur test.

- **random_forest** : `{"n_estimators": 200, "max_depth": null, "min_samples_leaf": 1}`, AP validation = 0.6729, seuil = 0.12500000, recall validation = 0.8039, F1 validation = 0.5942.
- **svm** : `{"C": 10.0, "gamma": "scale"}`, AP validation = 0.6798, seuil = 0.11989645, recall validation = 0.8235, F1 validation = 0.5490.

**Baseline retenue selon l'AP de validation : `svm`.**
Un éventuel classement différent sur test ne change pas cette sélection.
`probability=True` utilise une calibration interne au train de SVC ; aucune calibration
externe ni pertinence industrielle de ces probabilités n'est démontrée.

## 9. Structure et contrat des artefacts

```text
machineguard-ai/
├── app.py
├── app_src/                       # Artefacts, validation, inférence, analytics et UI
├── pages/                         # Quatre pages Streamlit
├── assets/styles.css
├── .streamlit/config.toml
├── docs/STREAMLIT_APPLICATION_GUIDE.md
├── docs/screenshots/              # Six captures réelles
├── data/
│   ├── raw/ai4i2020.csv
│   └── processed/dataset_splits.npz
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_preprocessing.ipynb
│   ├── 03_machine_learning.ipynb
│   └── 04_deep_learning.ipynb
├── models/
│   ├── preprocessor.joblib
│   ├── random_forest.joblib
│   ├── svm.joblib
│   └── best_mlp_model.keras
├── results/
│   ├── ml_metrics.csv
│   ├── feature_names.json
│   ├── metadata.json
│   ├── ml_vs_dl_comparison.csv
│   ├── DEEP_LEARNING_INTEGRATION_REPORT.md
│   └── figures/                  # 12 figures ML + 4 figures DL
├── README.md
├── README_DL.md
├── requirements-dl.txt
├── requirements-app.txt
├── tests/test_deep_learning.py
├── requirements.txt
├── .gitattributes
└── .gitignore
```

- `ai4i2020.csv` : source originale ; empreinte SHA-256 dans metadata.
- `dataset_splits.npz` : exactement `X_train`, `X_val`, `X_test`, `y_train`, `y_val`, `y_test`.
- `preprocessor.joblib` : transformer de six entrées brutes vers huit features.
- `random_forest.joblib`, `svm.joblib` : modèles ajustés acceptant les **arrays déjà transformés**.
- `feature_names.json` : schéma d'entrée, unités via metadata, catégories et ordre de sortie.
- `metadata.json` : provenance, contrôles, versions, UDI ordonnés, essais, choix et seuils.
- `ml_metrics.csv` : baselines historiques inchangées ; `ml_vs_dl_comparison.csv` : RF/SVM/MLP avec le même schema.
- `best_mlp_model.keras` : architecture retenue, huit entrées déjà transformées ; seuil dans `models.mlp` des metadata.
- `figures/` : EDA, preprocessing, matrices de confusion, ROC, PR et comparaison finale.

Le fichier supplémentaire `.gitattributes` est nécessaire pour préserver exactement les octets
du CSV UCI et son SHA-256 sur Windows, Linux et macOS, indépendamment de `core.autocrlf`.
Les autres fichiers texte utilisent des fins de ligne LF ; les modèles, arrays et PNG sont binaires.

```text
model,split,threshold,accuracy,precision,recall,f1,roc_auc,pr_auc,tn,fp,fn,tp,training_seconds
```

Les noms stables sont `random_forest` et `svm`, avec `split="test"`. L'inférence se fait
sans réexécuter les notebooks. Charger uniquement des fichiers joblib de confiance et conserver
la version scikit-learn 1.8.0 : la compatibilité des fichiers pickle entre versions n'est pas garantie.

## 10. Reproduire la contribution de l’étudiant 1

Cette section concerne la reproduction des expériences ; elle est **facultative pour démarrer les parties 2 et 3**.
Après l’installation commune, ouvrir `jupyter notebook`, sélectionner le kernel de `.venv`, puis exécuter
**Restart Kernel and Run All**, dans cet ordre :

1. `notebooks/01_eda.ipynb` — exploration et figures.
2. `notebooks/02_preprocessing.ipynb` — preprocessing et splits.
3. `notebooks/03_machine_learning.ipynb` — modèles, seuils et évaluation.

Si le kernel n’apparaît pas :

```powershell
python -m ipykernel install --user --name machineguard-ai --display-name "Python (MachineGuard AI)"
```

Les notebooks résolvent les chemins depuis la racine ou `notebooks/`. Le CSV officiel est déjà inclus.
Relancer 02 régénère les metadata ; relancer 03 immédiatement après pour remettre les résultats en cohérence.
Une fois le MLP intégré, préserver ses metadata avant toute régénération et coordonner celle-ci avec l’étudiant 2.
Les temps de fit peuvent varier selon le matériel. `requirements.txt` fixe les dépendances directes,
sans verrouiller toutes les dépendances transitives.

Les trois notebooks ont été exécutés dans un environnement virtuel neuf sous Python 3.12.
Les assertions vérifient les dimensions/labels, l'exclusion des colonnes interdites, la disjonction
des lignes, le fit du scaler sur 7 000 lignes, les dtypes, l'ordre des features et le reload joblib.
Un contrôle indépendant a reconstruit les splits, recalculé les seuils sur validation, recalculé
toutes les métriques depuis les modèles/arrays sauvegardés et testé l'inférence depuis une ligne brute.
Les PNG et liens d'images ont aussi été contrôlés. Le dataset et les modèles sont versionnés,
contrairement aux environnements, caches, secrets et outils temporaires.

## 11. Dépannage

- `ModuleNotFoundError` : vérifier l'environnement actif et le kernel, réinstaller requirements.
- `sparse_output` inconnu ou avertissement de version joblib : utiliser les versions fixées.
- CSV introuvable : exécuter depuis la racine ou `notebooks/` et restaurer le fichier officiel.
- Modèle, metadata ou arrays absents/incohérents : exécuter 02 puis 03 dans l'ordre.
- Mauvais nombre de features : fournir six colonnes brutes au préprocesseur, huit transformées au modèle.
- PowerShell bloque `Activate.ps1` : utiliser directement `.venv\Scripts\python.exe -m pip install -r requirements.txt`
  puis `.venv\Scripts\jupyter.exe notebook`, sans modifier la politique de sécurité de la machine.
- Légères variations de temps ou d'arrondis : normales entre matériels ; conserver seed et versions.
- `Permission denied` au push : accepter l’invitation de collaboration ou utiliser le parcours Fork.
  Un dépôt public permet le clonage, mais n’accorde pas automatiquement le droit de pousser.
- `Author identity unknown` au commit : configurer `git config user.name "Votre nom"` et
  `git config user.email "votre-adresse-verifiee@example.com"` avec ses propres informations.
- `requirements-app.txt` ou `app.py` introuvable : ces fichiers sont des **livrables futurs** de l’étudiant 3 ;
  les créer dans sa branche avant d’exécuter leurs commandes. `requirements-dl.txt` est déjà livré.

## 12. Limites et prochaines étapes

La taille réduite des classes positives rend les métriques sensibles au split. Les résultats
décrivent un seul découpage, sans intervalle de confiance ni validation externe. Le seuil choisi
sur validation ne garantit pas le même recall en test ou en production. Les mécanismes du générateur
peuvent rendre le benchmark plus facile que des données terrain ; les incohérences de labels sont conservées.
Une future étude devra évaluer des données réelles, des splits temporels/groupés, la calibration,
les coûts des faux négatifs et faux positifs, et la stabilité des résultats.
Le MLP, la comparaison Deep Learning et l’application Streamlit sont livrés ; voir le guide applicatif pour les limites de démonstration.
Le protocole corrigé évite de sélectionner sur test, mais le test partagé a déjà été inspecté historiquement ;
un jeu externe serait nécessaire pour une nouvelle évaluation confirmatoire.

---

**Point d’entrée de l’équipe :** installer → vérifier les artefacts → travailler sur sa branche → tester → ouvrir une Pull Request.
