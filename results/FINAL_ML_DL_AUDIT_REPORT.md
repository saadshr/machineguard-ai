# Audit global final ML/DL — MachineGuard AI

Date : 7 décembre 2026. Statut : **READY WITH DOCUMENTED LIMITATIONS**.
Cet audit technique prépare Streamlit ; il ne constitue ni le rapport académique final ni une présentation.

## 1. État initial et périmètre

Dépôt `saadshr/machineguard-ai`, branche initiale `main`, commit `a7d0e8c`, propre et
synchronisée avec `origin/main` après fetch. Branches inspectées : main, integration/deep-learning,
référence locale origin/pr-1 ; aucune branche Streamlit détectée. Branche créée depuis origin/main :
`chore/final-ml-dl-audit`. Aucun changement du dépôt ou de la branche originale de Hamid.

## 2. Architecture et contributions

CSV UCI → audit/EDA → sélection de six entrées → split stratifié 70/15/15 →
ColumnTransformer ajusté sur train → huit features partagées → RF/SVM et trois MLP →
sélection sur validation → seuil propre à chaque modèle → comparaison sur le test commun.

Personne 1 : notebooks 01–03, qualité des données, préprocesseur, splits, RF et SVM.
Personne 2 : notebook 04, MLP_V1/V2/V3, sélection et artefact Keras, comparaison ML/DL.
Personne 3 : application à développer selon le contrat, sans nouvel entraînement dans l’UI.
La logique reste dans quatre notebooks, les artefacts dans models/data/results et les tests dans tests/.

## 3. Données et preprocessing

Le CSV original est byte-identique à un téléchargement UCI effectué pour cet audit, dans un dossier ignoré.
10 000 lignes, 14 colonnes, aucune valeur manquante ni ligne complète dupliquée ;
9 661 normaux et 339 pannes (3,39 %). Aucun identifiant dupliqué. Les 27 désaccords cible/modes
restent documentés, sans réétiquetage. Les températures, vitesses, couples sont positifs, l’usure non négative.
Les dtypes et distributions sont affichés par la réexécution réelle de l’EDA.

Six entrées : Type, Air temperature [K], Process temperature [K], Rotational speed [rpm],
Torque [Nm], Tool wear [min]. UDI, Product ID, cible et TWF/HDF/PWF/OSF/RNF exclus.
Split stratifié seed 42 : train 7 000 (237 pannes), validation 1 500 (51), test 1 500 (51).
Les UDI ordonnés et labels sont reconstruits et vérifiés, sans chevauchement.
StandardScaler : fit sur train uniquement ; moyennes, variances et 7 000 échantillons vérifiés.
OneHotEncoder : catégories explicites L/M/H, handle_unknown=ignore, dense ; l’UI rejettera les catégories invalides.
Sortie float32 : cinq numériques, puis Type_L, Type_M, Type_H. Noms exacts dans le contrat et feature_names.json.
Aucun scaler refitté, aucun split ni artefact livré régénéré pendant cet audit.

## 4. Configurations, sélection et métriques

RF : 200 arbres, profondeur non limitée, min_samples_leaf=1, class_weight=balanced, seed 42.
SVM : SVC RBF, C=10, gamma=scale, class_weight=balanced, probability=True, seed 42.
Les paramètres sauvegardés correspondent aux candidats choisis dans metadata.
Trois configurations RF et trois SVM avaient été comparées sur AP de validation ; aucun entraînement ML refait ici.

MLP_V1 : 32/ReLU → Dropout .2 → 16/ReLU → sigmoid, Adam .001, batch32, maximum100 epochs.
MLP_V2 : 64/ReLU → Dropout .3 → 32/ReLU → sigmoid, Adam .001, batch64, maximum100 epochs.
MLP_V3 : 32/ReLU → Dropout .3 → 16/ReLU → 8/ReLU → sigmoid, Adam .0005, batch16, maximum50 epochs.
Tous : huit entrées, Binary Crossentropy, class weights train-only, EarlyStopping val_loss/patience10/restauration des meilleurs poids.
Les trois définitions sont conservées ; le modèle sauvegardé est MLP_V1, sélectionné par AP de validation.
Les seeds et les conditions CPU déterministes sont documentées ; l’audit exécute la sonde déterministe existante.

Seuils : F1 maximal sous recall de validation ≥ .80 ; égalités : recall, precision, seuil supérieur.
La recherche exhaustive indépendante retrouve les trois seuils et les lie aux modèles sauvegardés.
RF/SVM utilisent leurs probabilités positives ; MLP sa sigmoid. Pas de décision SVM substituée à sa probabilité.
ROC-AUC et AP utilisent les scores continus ; AP n’est pas l’intégrale PR approximative de Keras.
Le protocole actuel ne sélectionne ni architecture ni seuil sur le test. Accuracy seule est insuffisante :
le prédicteur toujours normal aurait 96,61 % d’accuracy et aucun recall de panne.

Résultats recalculés depuis les artefacts, sans modification des CSV :

- **random_forest** : seuil 0.1250000000, accuracy 0.950667, precision 0.394495, recall 0.843137, F1 0.537500, ROC-AUC 0.977970, AP 0.749902, TN/FP/FN/TP 1383/66/8/43.
- **svm** : seuil 0.1198964451, accuracy 0.938667, precision 0.330579, recall 0.784314, F1 0.465116, ROC-AUC 0.967083, AP 0.620821, TN/FP/FN/TP 1368/81/11/40.
- **mlp** : seuil 0.6173216701, accuracy 0.949333, precision 0.387387, recall 0.843137, F1 0.530864, ROC-AUC 0.972056, AP 0.669424, TN/FP/FN/TP 1381/68/8/43.

Source : ml_vs_dl_comparison.csv, split=test ; ml_metrics.csv identique pour RF/SVM.
RF obtient la meilleure AP sur ce split ; RF et MLP trouvent 43/51 pannes, avec 66 et 68 fausses alertes.
Cela ne démontre aucune supériorité universelle. Les classification reports sont conservés dans metadata.

## 5. Constats et corrections

- **Critique : aucun problème non résolu détecté** dans les artefacts ou les métriques vérifiés.
- **Majeur : aucun défaut de compatibilité ou fuite nouvellement introduite détecté**. Le test historique n’est pas indépendant au sens confirmatoire.
- **Mineur corrigé :** contrat Streamlit consolidé absent ; création de docs/STREAMLIT_INTEGRATION_CONTRACT.md
  avec schema, plages observées, API, scores, seuils, erreurs et exemple exécutable.
- **Mineur corrigé :** absence de tests des entrées UI invalides et du schema de sortie documenté ;
  ajout de trois tests ciblés sans dupliquer les onze tests existants.
- **Mineur corrigé pendant l’ajout des tests :** l’inférence du nouvel exemple initialisait TensorFlow
  avant la configuration des threads attendue par l’ancienne suite ; configuration rendue explicite dans
  le setup du nouveau test, avant toute inférence. La suite complète passe sans changement des modèles.
- **Documentation :** liens vers contrat et rapport ajoutés aux deux README ; aucune refonte ni nouvelle dépendance.
- **Information :** relancer 02 reconstruit les metadata et peut retirer les entrées DL ; pour reproduire
  tout le pipeline, exécuter 02 puis 03 puis 04 et coordonner cette régénération. Inutile pour l’UI.

## 6. Tests exécutés et non exécutés

- Installation isolée existante Python 3.12.1 / Windows CPU ; pip check : aucun conflit.
- Les 11 tests existants réussissent avant modification ; suite complète après ajout : **14 tests réussis**.
- Vérifications : quatre JSON notebooks, compilation des cellules, chargement joblib/Keras, dimensions,
  ordre de colonnes, membership/labels, statistiques train-only, class weights, configuration ML,
  architecture retenue, empreintes, seuils et toutes les métriques recalculées, inférence brute,
  invalid inputs, sorties de l’exemple, sonde de reproductibilité et liens d’images.
- Les 16 figures livrées sont des PNG valides à au moins 150 DPI. L’EDA a été réexécutée
  intégralement dans une copie isolée ; ses figures n’écrasent pas celles du dépôt.
- `01_eda` : PASS full EDA replay.
- `02_preprocessing` : PASS setup/data-validation cells; training deliberately not rerun.
- `03_machine_learning` : PASS setup/data-validation cells; training deliberately not rerun.
- `04_deep_learning` : PASS setup/data-validation cells; training deliberately not rerun.

**NON EXÉCUTÉ dans cet audit :** entraînement complet des notebooks 02–04, afin de respecter
l’interdiction de refit et de régénération inutile ; GPU, Linux/macOS, validation industrielle externe,
tests navigateur Streamlit (application non créée), calibration industrielle et validation temporelle.
Les sorties historiques des quatre notebooks sont inspectées ; elles ne sont pas revendiquées
comme de nouveaux entraînements de cet audit. Les deux exécutions DL complètes de l’intégration
précédente restent des preuves historiques, distinctes des vérifications actuelles.

## 7. Limites scientifiques obligatoires

AI4I est synthétique ; un seul split commun est évalué, avec 51 pannes de test.
Le test a déjà été consulté pendant les développements historiques. Aucun jeu industriel externe,
aucun déploiement industriel réel ni garantie de calibration des scores ne sont validés.
Le label est une panne courante, sans horizon futur ni RUL. La stratification aléatoire ne valide
pas une généralisation temporelle ou à des machines inédites. Toute nouvelle étude confirmatoire
nécessiterait un jeu externe indépendant. Ces limites sont visibles dans les deux guides et le contrat.

## 8. Inventaire complet des fichiers livrés

L’inventaire ci-dessous couvre chaque fichier versionné et les nouveaux livrables de l’audit.
Les environnements, caches et outils d’audit sous .work sont ignorés et non livrés.
Chaque entrée existe réellement ; les dépendances sont celles requises pour son utilisation.

- `.gitattributes` : présent, 104 octets ; règles Git de fichiers ignorés ou de préservation des octets ; Git.
- `.gitignore` : présent, 155 octets ; règles Git de fichiers ignorés ou de préservation des octets ; Git.
- `README.md` : présent, 33910 octets ; documentation technique ou historique ; Markdown ; liens vers les artefacts existants.
- `README_DL.md` : présent, 10129 octets ; documentation technique ou historique ; Markdown ; liens vers les artefacts existants.
- `data/processed/dataset_splits.npz` : présent, 115553 octets ; six arrays partagés train/val/test ; NumPy ; consommés par ML et MLP.
- `data/raw/ai4i2020.csv` : présent, 522048 octets ; CSV original UCI en entrée de 01/02.
- `docs/STREAMLIT_INTEGRATION_CONTRACT.md` : présent, 10457 octets ; documentation technique ou historique ; Markdown ; liens vers les artefacts existants.
- `models/best_mlp_model.keras` : présent, 38705 octets ; MLP_V1 retenu ; TensorFlow/Keras fixés ; consomme les huit features et son seuil metadata.
- `models/preprocessor.joblib` : présent, 1310 octets ; préprocesseur brut→8 features ; joblib/scikit-learn 1.8.0.
- `models/random_forest.joblib` : présent, 1880006 octets ; classifieur ML sur huit features ; joblib/scikit-learn 1.8.0.
- `models/svm.joblib` : présent, 23958 octets ; classifieur ML sur huit features ; joblib/scikit-learn 1.8.0.
- `notebooks/01_eda.ipynb` : présent, 377601 octets ; étape 01_eda du pipeline ; requirements.txt ; consomme data/models/results selon les cellules auditées.
- `notebooks/02_preprocessing.ipynb` : présent, 55468 octets ; étape 02_preprocessing du pipeline ; requirements.txt ; consomme data/models/results selon les cellules auditées.
- `notebooks/03_machine_learning.ipynb` : présent, 203917 octets ; étape 03_machine_learning du pipeline ; requirements.txt ; consomme data/models/results selon les cellules auditées.
- `notebooks/04_deep_learning.ipynb` : présent, 452626 octets ; étape 04_deep_learning du pipeline ; requirements.txt et requirements-dl.txt ; consomme data/models/results selon les cellules auditées.
- `requirements-dl.txt` : présent, 139 octets ; versions directes de l’environnement ; pip ; DL inclut requirements.txt.
- `requirements.txt` : présent, 267 octets ; versions directes de l’environnement ; pip ; DL inclut requirements.txt.
- `results/DEEP_LEARNING_INTEGRATION_REPORT.md` : présent, 12005 octets ; documentation technique ou historique ; Markdown ; liens vers les artefacts existants.
- `results/FINAL_ML_DL_AUDIT_REPORT.md` : présent à l’issue de cette génération ; bilan et gate global ; Markdown.
- `results/feature_names.json` : présent, 811 octets ; schema/provenance/seuils ; JSON, consommé par notebooks, tests et future UI.
- `results/figures/01_dataset_overview.png` : présent, 56699 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/02_class_distribution.png` : présent, 43523 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/03_numeric_distributions.png` : présent, 128027 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/04_correlation_heatmap.png` : présent, 115032 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/05_failure_comparison.png` : présent, 139335 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/06_preprocessing_summary.png` : présent, 38798 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/07_rf_confusion_matrix.png` : présent, 35957 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/08_svm_confusion_matrix.png` : présent, 33129 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/09_roc_comparison.png` : présent, 75265 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/10_pr_comparison.png` : présent, 65522 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/11_ml_comparison.png` : présent, 45947 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/12_type_distribution.png` : présent, 54265 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/13_dl_training_curves.png` : présent, 352070 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/14_dl_confusion_matrix.png` : présent, 33725 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/15_ml_dl_curves.png` : présent, 129759 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/figures/16_ml_dl_comparison.png` : présent, 57890 octets ; figure réelle, consommée par la documentation/ future UI ; lecteur PNG.
- `results/metadata.json` : présent, 134651 octets ; schema/provenance/seuils ; JSON, consommé par notebooks, tests et future UI.
- `results/ml_metrics.csv` : présent, 430 octets ; métriques calculées, consommées par documentation/ future UI ; pandas.
- `results/ml_vs_dl_comparison.csv` : présent, 601 octets ; métriques calculées, consommées par documentation/ future UI ; pandas.
- `tests/test_application_contract.py` : présent, 3129 octets ; tests exécutables ; unittest et environnement DL ; vérifie le contrat partagé.
- `tests/test_deep_learning.py` : présent, 12373 octets ; tests exécutables ; unittest et environnement DL ; vérifie le contrat partagé.

## 9. Gate final et publication

A/B artefacts Personnes 1/2 : PASS. C huit features : PASS. D splits communs : PASS.
E aucun nouveau preprocessing : PASS. F aucune nouvelle sélection sur test : PASS.
G modèles/seuils liés : PASS. H tests disponibles : PASS (14).
I inférence indépendante : PASS. J contrat complet : PASS. K documentation cohérente : PASS.

**READY WITH DOCUMENTED LIMITATIONS** : base prête pour le développement d’une démonstration Streamlit,
pas pour un déploiement industriel validé. Aucune application, aucun rapport académique final ni PowerPoint créé.
Les modèles, données, splits, notebooks et résultats historiques restent inchangés.

Branche d’audit : `chore/final-ml-dl-audit`, créée depuis `a7d0e8c`.
Les commits et l’état de fusion sont traçables dans l’historique Git et la PR d’audit correspondante.
Le contrôle final après fusion sera communiqué séparément pour ne pas confondre validation locale et publication.
