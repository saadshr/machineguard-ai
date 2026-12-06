# Rapport d’intégration Deep Learning — MachineGuard AI

## État initial et traçabilité

Audit du 6 décembre 2026. Dépôt : `saadshr/machineguard-ai`.
`main` initial : `ea5ea7db298d748463016fb692ea508b63f9c266` ; arbre de travail propre.
PR originale [#1](https://github.com/saadshr/machineguard-ai/pull/1), ouverte,
source `hamid-123314:feat/deep-learning`, tête `7042121e0f7b0cca5b6ef681388d9ee12583fd02`.
Les commits originaux `e023949` et `7042121` sont conservés par le merge explicite `51e8666`
dans `integration/deep-learning`, créée depuis `origin/main`. Aucun conflit de fusion.
La branche et le dépôt de Hamid ne sont pas modifiés.

## Diagnostic avant correction

- Notebook 04 : chemins absolus `C:\Projects\machineguard-ai` incompatibles avec un autre clone.
- Une cellule de chargement ML ne possède pas de numéro d’exécution ; les sorties ne prouvent
  pas une exécution complète et ordonnée depuis un kernel neuf.
- Les trois architectures sont évaluées sur test avant la fin de la sélection ; ces résultats
  ne constituent pas une comparaison confirmatoire indépendante.
- `best_model = model` dépend d’une variable réaffectée dans une boucle : la sélection n’est pas explicite.
- Un quatrième réseau est réinitialisé et entraîné après le calcul du seuil ; le seuil ne correspond
  donc plus au réseau final. Les architectures MLP_V1/V2/V3 originales doivent être conservées.
- RF et SVM utilisent `predict()` dans la comparaison, sans les seuils choisis sur validation
  dans le notebook 03. Le CSV original ne contient ni seuils ni confusion counts.
- Aucune seed TensorFlow explicite, dépendance TensorFlow non fixée, seuil MLP absent de metadata.
- Keras `AUC(curve="PR")` est une approximation d’intégrale PR, différente de l’Average Precision
  utilisée pour la comparaison scikit-learn : la définition finale doit être unifiée.
- Notebook 02 : six entrées autorisées, cinq numériques puis trois indicatrices Type_L/M/H,
  8 sorties denses float32. Fit du scaler sur 7 000 lignes train uniquement ; les deux autres
  splits sont transformés. Aucun refit ni deuxième scaling n’est nécessaire dans 04.

## Corrections réalisées

1. Résolution de la racine avec pathlib depuis la racine ou `notebooks/`, dossiers créés si nécessaire.
2. Contrôles du schéma, de l’ordre des huit features, des labels et UDI de chaque split, de la disjonction,
   des transformations et du fit train-only du scaler. Aucun nouveau scaling ni changement de données.
3. Conservation des trois architectures MLP_V1/V2/V3 et de leurs hyperparamètres originaux.
4. Seed 42, exécution CPU déterministe, oneDNN désactivé, pools d’un thread et shuffle déterministe.
5. Class weights calculés sur `y_train` uniquement ; EarlyStopping val_loss, patience 10, meilleurs poids restaurés.
6. Architecture sélectionnée explicitement sur AP de validation ; égalités départagées par F1 à 0.5,
   recall à 0.5 puis ordre V1/V2/V3. Suppression du quatrième fit après sélection qui invalidait le seuil.
7. Seuils MLP/RF/SVM recalculés sur validation : F1 maximal avec recall ≥ 0.80 ;
   égalités : recall, precision, seuil supérieur. Aucun fit après ce choix.
8. SVC `probability=True` et sa calibration interne au train préservés ; pas de changement d’échelle de score.
   Chaque seuil est spécifique à son modèle. Les seuils RF/SVM correspondent à ceux du notebook 03.
9. Évaluation finale du seul MLP retenu et des deux modèles ML sur les mêmes 1 500 lignes/labels de test.
   AUC sur scores continus ; `pr_auc` défini comme Average Precision pour les trois familles.
10. Sauvegarde/rechargement du modèle Keras, metadata de provenance et de seuil,
    CSV au schéma commun, classification reports et quatre figures PNG à 180 DPI.
11. TensorFlow 2.22.0 / Keras 3.16.0 fixés ; `.keras` explicitement binaire dans `.gitattributes`.

## Fichiers concernés

- `notebooks/04_deep_learning.ipynb` : protocole corrigé et sorties de l’exécution complète.
- `models/best_mlp_model.keras` : réseau choisi sur validation, remplaçant le modèle exploratoire original.
- `requirements-dl.txt`, `.gitattributes` : environnement et intégrité des fichiers Keras.
- `results/metadata.json` : entrée MLP, sélection, seuils, versions, rapports et empreintes.
- `results/ml_vs_dl_comparison.csv` : comparaison recalculée, sans écraser `ml_metrics.csv`.
- `results/figures/13_dl_training_curves.png`, `14_dl_confusion_matrix.png`,
  `15_ml_dl_curves.png`, `16_ml_dl_comparison.png` : nouvelles preuves visuelles.
- `tests/test_deep_learning.py` : 11 tests d’intégration ; fichier supplémentaire justifié par la vérification du contrat partagé.
- `README.md`, `README_DL.md` : installation, statut réel, résultats et transmission Streamlit.
- Ce rapport : diagnostic et preuves de validation de l’intégration.

Les données originales, le NPZ, le préprocesseur, RF, SVM, les notebooks 01–03,
`feature_names.json`, `ml_metrics.csv` et les douze figures précédentes ne sont pas modifiés.
Le modèle et CSV originaux de Hamid restent accessibles au commit `7042121` ; ils ne sont pas effacés de l’historique.

## Tests exécutés et preuves

- Installation effective de `requirements-dl.txt` dans un nouvel environnement virtuel isolé,
  Python 3.12.1 / Windows CPU. Le Python global n’est pas modifié.
- `python -m pip check` : aucun conflit ; résolution du fichier désormais fixé vérifiée.
- Notebook 04 exécuté intégralement par nbclient, avec le Python de l’environnement neuf,
  depuis `notebooks/` : toutes les cellules code exécutées, aucune sortie d’erreur.
- Validité JSON des quatre notebooks ; compilation syntaxique de leurs cellules et du fichier de tests.
- `python -m unittest discover -s tests -v` : **11 tests réussis**.
- Reconstruction indépendante des splits stratifiés ; vérification des labels, dtypes, matrices et feature order.
- Recalcul exhaustif des cutoffs uniques de validation, indépendant du calcul vectorisé du notebook.
- Recalcul de toutes les métriques depuis les trois artefacts sauvegardés ; égalité avec le CSV.
- Rechargement Keras et joblib ; inférence depuis une observation brute ; empreintes des artefacts.
- Test de reproductibilité local : deux entraînements courts, initialisés avec la même seed,
  produisent exactement les mêmes scores. Les trois expériences complètes ne sont pas réentraînées par la suite de tests.
- Deux exécutions complètes du notebook dans deux kernels neufs : métriques AP/F1/recall de validation,
  nombre d’epochs, seuils sélectionnés et toutes les métriques finales strictement identiques.
  Seuls les temps de fit et la date interne de sauvegarde Keras varient.
- Quatre nouveaux PNG valides à au moins 150 DPI ; contrôle des liens d’images dans les documents.

Un ancien helper local non versionné échouait en interprétant les URL des badges du README
comme des chemins de fichiers ; ce contrôle a été corrigé. Cela ne concernait ni les données ni les modèles.
Le premier lancement de la suite a aussi détecté un faux positif du contrôle de chemins,
qui reconnaissait la fin de `https://` comme une lettre de lecteur Windows. Le regex a été corrigé
sans désactiver le contrôle des vrais chemins absolus. Le shuffle du Dataset a été rendu explicite
à l’appel Keras pour supprimer un avertissement avec chemin local, sans changer l’entraînement.
Aucun test du produit ne reste en échec à ce stade.

## Résultats réellement obtenus

- MLP_V1 : AP validation 0.659169, 57 epochs, meilleur epoch val_loss 47.
- MLP_V2 : AP validation 0.651235, 44 epochs, meilleur epoch val_loss 34.
- MLP_V3 : AP validation 0.617917, 50 epochs, meilleur epoch val_loss 46.

Architecture retenue : **MLP_V1** ; seuil MLP **0.6173216701**.

- **random_forest** : seuil 0.1250000000, accuracy 0.950667, precision 0.394495, recall 0.843137, F1 0.537500, ROC-AUC 0.977970, AP 0.749902, TN/FP/FN/TP = 1383/66/8/43.
- **svm** : seuil 0.1198964451, accuracy 0.938667, precision 0.330579, recall 0.784314, F1 0.465116, ROC-AUC 0.967083, AP 0.620821, TN/FP/FN/TP = 1368/81/11/40.
- **mlp** : seuil 0.6173216701, accuracy 0.949333, precision 0.387387, recall 0.843137, F1 0.530864, ROC-AUC 0.972056, AP 0.669424, TN/FP/FN/TP = 1381/68/8/43.

![Comparaison finale issue des calculs](figures/16_ml_dl_comparison.png)

Les métriques RF/SVM sont identiques aux résultats validés de la contribution initiale,
après application des seuils de validation, contrairement au CSV original qui utilisait `predict()`.
Le classement du test ne sert pas à choisir l’architecture ni à changer les seuils.

## Limites et tests non exécutés

- Le test partagé était déjà visible dans la PR originale et la partie ML. Le nouveau protocole
  évite une nouvelle sélection sur test, mais ne constitue pas une étude confirmatoire sur test inédit.
- Données synthétiques, un seul split avec 51 pannes de test ; aucune validation externe,
  temporelle ou sur de nouvelles machines réelles, ni intervalles de confiance.
- Les scores ne sont pas des probabilités de panne future calibrées industriellement.
- Environnement testé : Windows CPU / Python 3.12.1 uniquement. Aucun test GPU, Linux ou macOS.
- Le test déterministe court ne prouve pas l’identité des résultats entre versions ou matériels différents.
- L’application Streamlit reste hors de cette intégration ; aucun test d’interface n’est revendiqué.

## État de validation et publication

- [PR d’intégration #2](https://github.com/saadshr/machineguard-ai/pull/2),
  branche `saadshr:integration/deep-learning` vers `saadshr:main`, **fusionnée normalement** le 6 décembre 2026.
- Commit de fusion : `eba44b84718e5467ed7cf365db13ea7b8c01b375`
  (`feat(deep-learning): merge validated MLP integration`). Aucun squash, rebase ni force push.
- Commits d’intégration : `51e8666` (merge de la contribution originale), `488d016` (corrections),
  `4993b02` (tests), `4e3c19a` (documentation).
- PR vérifiée avant fusion : `MERGEABLE`, état `CLEAN`, tête correspondant au commit local audité,
  aucun conflit, aucun fichier supprimé et commits originaux présents dans l’ascendance.
- Aucun check CI n’est configuré ; `statusCheckRollup` est vide et `main` n’était pas protégée.
  Aucun contrôle obligatoire ni mécanisme de protection n’a été contourné.
- Le clone distinct a réussi les **11 tests** ; les cellules réelles de configuration et d’audit
  du notebook ont été exécutées depuis son dossier `notebooks/`, avec les artefacts clonés.
- Après fusion, `main` a été récupérée en fast-forward et son arbre est identique à la branche testée.
  Les commits de Hamid restent des ancêtres de `main`, et tous les artefacts DL sont présents.
- La suite a été réexécutée sur `main` après fusion : **11 tests réussis**, aucun échec.
- GitHub a également marqué la [PR originale #1](https://github.com/saadshr/machineguard-ai/pull/1)
  comme `MERGED` lorsque ses commits sont devenus accessibles depuis `main` ; aucune fermeture manuelle ni suppression.
- La branche originale `hamid-123314:feat/deep-learning` existe toujours et pointe sur
  `7042121e0f7b0cca5b6ef681388d9ee12583fd02`. La branche d’intégration est aussi conservée.

### Reprendre le travail de la personne 1

La préparation des données et les modèles RF/SVM sont déjà livrés et validés : ne pas les refaire inutilement.
Depuis un `main` à jour et après avoir préservé ses éventuels changements locaux, créer une nouvelle branche :

```powershell
git switch main
git pull --ff-only origin main
git switch -c feat/ml-improvements
```

Réutiliser les splits et le contrat de huit features ; réserver toute modification d’hyperparamètres
ou de seuils à la validation et documenter les nouvelles expériences. Streamlit reste la partie de la personne 3.
