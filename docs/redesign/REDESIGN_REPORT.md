# MachineGuard AI — rapport de refonte Streamlit

Vérification du 8 décembre 2026, Windows CPU, Chrome 158. Base Git : `48db378a74181bf6b607f55127bf17f00e4fba6d`, branche `main`. Travail local ; aucune publication GitHub ni mise en production.

## Résultat

Les quatre pages disposent d'une présentation plus compacte, d'une hiérarchie orientée lecture des données et de graphiques interactifs alimentés par les sources du projet. Aucun entraînement, seuil, dataset, notebook ou résultat scientifique livré n'a été modifié. Aucune dépendance ajoutée.

L'application reste une démonstration sur AI4I synthétique : elle classe une observation, sans télémétrie industrielle, estimation de date de panne ni RUL.

## Diagnostic avant modification

- Quatre KPI de même poids répétaient les effectifs et leur ratio sans guider la lecture.
- Titres longs, grandes zones d'introduction et sidebar de 300 px réduisaient l'espace analytique.
- L'aperçu ne permettait pas d'inspecter les observations ou les différences entre types de produit.
- Le formulaire était utilisable mais mélangeait les mesures thermiques et mécaniques.
- Les comparaisons de métriques occupaient beaucoup d'espace ; les courbes étaient uniquement des images.
- Les grands effectifs normaux dominaient la couleur des matrices de confusion, au détriment de la lecture des 51 pannes.
- Les limites scientifiques et les états d'erreur existaient déjà : ils sont conservés.

Les captures du dossier [before](before/) ont été prises dans l'ancienne application avant les changements. `1.png` à `4.png` correspondent aux quatre pages à 1440 × 1000. `mobile.png` montre la navigation ouverte à 390 × 844 ; ce n'est pas une capture du contenu avec navigation fermée.

## Direction visuelle et architecture

Palette marine pour la navigation, bleu pétrole pour l'action principale, surfaces claires et accents distincts par modèle. La couleur des classes reste séparée de celle des algorithmes. Typographie système/embarquée, titres plus courts et échelle native cohérente. Pas de téléchargement de police ni de composant supplémentaire.

Le thème, les tailles, rayons, bordures et espacements principaux sont définis dans `.streamlit/config.toml`. La sidebar utilise l'API publique `initial_sidebar_state=240`, avec comportement automatique sur petits écrans. Le CSS se limite aux classes applicatives et à une classe générée depuis une clé explicite ; aucun sélecteur privé Streamlit ne sert à modifier l'interface.

Les responsabilités restent séparées : `artifacts.py`, `validation.py` et `inference.py` conservent le contrat métier existant ; `analytics.py` porte lectures, transformations analytiques et figures ; `ui_components.py` partage titres, contexte, pipeline et rendu des graphiques ; `views.py` compose les pages. Les quatre fichiers `pages/` restent minces et inchangés.

Les grilles natives adaptent les graphiques à la largeur disponible, y compris sur tablette. Les titres des figures sont rendus en texte natif pour permettre leur retour à la ligne. Les barres d'outils Plotly sont désactivées ; les informations essentielles existent en texte et en tables/CSV. Les états d'erreur, le reset et les résultats partiels sont conservés.

## Pages et sources des visualisations

### Overview

Un indicateur principal : **339 / 10 000 = 3,39 %** de pannes observées. Les 9 661 observations normales et le dénominateur sont visibles à proximité ; aucun delta temporel n'est inventé.

- Répartition des classes : effectifs exacts du CSV authentifié, barre empilée avec zéro et annotations directes.
- Couple / vitesse : les 10 000 observations, sans échantillonnage ni lissage ; cercle normal et croix panne, unités Nm et rpm. Scattergl limite le coût de rendu des points.
- Prévalence par Type : somme de la cible / nombre d'observations dans L, M et H ; les dénominateurs sont accessibles dans la table.
- AP historique : lecture des trois métriques livrées, accompagnée des faux positifs et faux négatifs. Aucune sélection de modèle sur cette page.
- Table et export des six inputs + cible ; identifiants et modes de panne exclus de cet export applicatif.

### Prédiction

Le formulaire distingue conditions thermiques et mécaniques. Les six entrées, leurs noms, unités, aides, valeurs initiales et règles de validation sont préservés. Le formulaire ne déclenche l'inférence qu'à la soumission.

Chaque modèle conserve sa carte, son score et son seuil indépendant. Une comparaison sur l'échelle 0–1 place le score face à son propre seuil ; elle ne suppose pas une calibration commune. La table expose les valeurs exactes et l'observation soumise reste consultable. Les résultats correspondent à la dernière soumission, jamais à un brouillon non soumis.

### Performance

- AP et ROC-AUC : qualité du classement sur scores continus, séparée de precision / recall / F1 / accuracy dépendant du seuil. Marques et formes différentes par modèle.
- Matrice de confusion : effectifs TN/FP/FN/TP intacts, couleurs normalisées par ligne. Les pourcentages se rapportent à 1 449 observations normales ou 51 pannes, pas à l'ensemble du test.
- Analyse des erreurs : effectifs des pannes manquées et fausses alertes, précision, rappel et seuil enregistré.
- Courbes ROC et PR : scores rejoués depuis les modèles sauvegardés sur `X_test`, sans fit. Le NPZ est contrôlé par SHA-256 ; AP et ROC-AUC doivent retrouver les CSV à `1e-10`, et les quatre effectifs de confusion doivent correspondre exactement, avant de retourner les scores mis en cache.
- PR : segments en escalier, AP sklearn sans intégration trapézoïdale ; référence de prévalence 51 / 1 500 = 3,4 %. ROC : diagonale du classement aléatoire. Pas de lissage ni d'intervalle de confiance inventé.
- Importance du Random Forest sauvegardé : moyenne des diminutions d'impureté, avec somme des trois indicatrices Type. Valeurs non causales, potentiellement biaisées par les variables continues/corrélées. Aucune importance fictive SVM/MLP.
- Export métriques : trois lignes. Export des sources des courbes : 4 500 lignes, une par modèle et position dans le tableau de test. `test_row` est une position du split, pas un identifiant machine.

En cas de modèle ou split indisponible/incohérent, les nouvelles courbes sont remplacées par un avertissement ; les métriques historiques disponibles restent lisibles. Les figures originales restent accessibles dans un expander.

### À propos

Pipeline en quatre étapes, provenance UCI et licence, six variables, prétraitement train-only, répartition train/validation/test, sélection MLP/seuils, contributions et liens techniques. Les 27 désaccords entre cible et modes de panne restent documentés et conservés.

## Vérifications exécutées

Environnement : Python 3.12.1, Streamlit 1.68.0, Plotly 7.2.0, scikit-learn 1.8.0, TensorFlow 2.22.0 et Keras 3.16.0. Aucun package global ni environnement supplémentaire installé.

```powershell
python -m unittest discover -s tests
python -m pip check
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8503
```

**31 tests Python réussis en 43,303 secondes** : 14 historiques, 8 d'inférence, 5 AppTest et 4 nouveaux tests analytiques. Les tests négatifs génèrent intentionnellement des exceptions journalisées. La petite sonde temporaire de reproductibilité appartient aux tests historiques ; elle ne réentraîne aucun modèle livré. `pip check` : aucune dépendance cassée. Compilation des sources Python réussie.

Le scénario reproductible est [tests/browser_verification.js](../../tests/browser_verification.js), à exécuter avec le Playwright MCP. La campagne finale a été exécutée séparément par largeur, avec le même scénario. [browser-results.json](browser-results.json) conserve les mesures de **16 états de page** : les quatre pages à **1440 × 1000, 768 × 1024, 390 × 844 et 320 × 800**.

Contrôles réussis : navigation, cinq mesures et Type, trois inférences réelles, saisie zéro rejetée avec suppression des résultats périmés, reset, extrapolation, observation réelle produisant un désaccord, conservation d'une observation soumise entre pages, matrice sélectionnée au clavier, bascule ROC/PR, ouverture de l'importance et téléchargements. Les CSV réellement téléchargés ont été relus : trois lignes de métriques et 4 500 scores, AP/ROC-AUC/confusions réconciliés avec les sources.

L'export d'observations a également été téléchargé et relu : **10 000 lignes, sept colonnes, 339 pannes**, égalité avec les colonnes correspondantes du CSV original. Après la dernière retouche de l'annotation de classes, Overview a été revérifié aux quatre largeurs : annotation correcte et absence de débordement. Les labels de cette figure sont calculés depuis ses données, avec un test sur un sous-ensemble pour empêcher des annotations constantes incorrectes.

Aucun débordement horizontal de page ou graphique, aucune exception applicative affichée, aucune erreur console ni requête échouée pertinente dans ces campagnes finales. Des essais intermédiaires ont échoué sur les attentes du rendu asynchrone et de fermeture de sidebar ; ils ne sont pas comptés comme des passes. Les attentes utilisent ensuite la visibilité réelle de la sidebar et des éléments rendus. Le défilement des captures utilise un positionnement instantané pour éviter de photographier une animation inachevée.

Les captures [after](after/) sont des PNG originaux du navigateur, à la taille du viewport : les pages défilent, ce ne sont pas des assemblages de page complète. Les vues ordinateur ont été inspectées individuellement ; les quatre vues tablette, mobile et 320 px ont aussi été inspectées, ainsi que PR et importance en mobile. Le cadrage de l'importance et la légende sur tablette ont été corrigés après inspection.

Les **32 fichiers scientifiques** recensés avant modification ont tous conservé leur SHA-256 : [protected-artifacts.json](protected-artifacts.json). Cela couvre données, modèles, métriques, metadata, figures et notebooks.

## Accessibilité et limites de vérification

Les inputs gardent leurs labels natifs, les mesures sont manipulables au clavier, la matrice est sélectionnable au clavier et les graphiques combinent couleur avec forme, tiret, annotation ou texte. Les textes alternatifs et données équivalentes sont conservés/ajoutés. La préférence reduced-motion a été émulée et aucun effet de mouvement applicatif n'est ajouté.

[contrast-samples.json](contrast-samples.json) contient huit contrôles de couleurs opaques : texte principal 13,31:1, introduction 6,01:1, texte blanc du bouton principal 6,02:1 ; les trois couleurs de modèle dépassent 4,6:1 sur le fond choisi. Ces échantillons ne contrôlent pas toutes les opacités, interactions ou cellules de heatmap.

La navigation Tab et l'incrément d'un champ par flèche ont été vérifiés. `:focus-visible` est actif sur l'input ; les styles natifs observés ne fournissent pas tous un contour/une ombre forte. La lisibilité de l'indication de focus reste une limite du contrôle natif, sans correctif CSS visant ses structures privées. Les grilles et Plotly gardent leurs limites d'accès clavier/lecteur d'écran ; leurs tables et CSV sont des compléments, pas une certification WCAG.

Pas de certification d'accessibilité, test de lecteur d'écran, zoom navigateur 200 %, Safari/Firefox, appareil tactile réel, Linux/macOS ou essai de charge multi-utilisateur. Le reflow à 320 CSS px a été réellement testé. Les erreurs Windows de déconnexion de websocket/pipe observées lors de certains rechargements ne sont pas assimilées à une erreur console applicative.

La limite de bootstrap Streamlit précédemment documentée pour les liens profonds reste applicable : démarrer depuis la racine. Aucune validation industrielle externe, calibration de risque réelle ou démonstration de maintenance opérationnelle n'est revendiquée.

## Fichiers concernés

- Interface : `app.py`, `.streamlit/config.toml`, `assets/styles.css`, `app_src/ui_components.py`, `app_src/views.py`.
- Données de présentation et figures : `app_src/analytics.py`.
- Vérification : `tests/test_application.py`, `tests/test_dashboard_analytics.py`, `tests/browser_verification.js`.
- Documentation : `README.md`, `docs/STREAMLIT_APPLICATION_GUIDE.md` et ce dossier de preuves.

## État Git

Commit applicatif local : `3f10583` — `feat(streamlit): redesign industrial analytics workspace`. La documentation et les preuves sont regroupées dans un second commit local. Branche actuelle conservée : `main`. Aucun push, PR, branche supplémentaire ou déploiement public.

## Références effectivement utilisées

- `developing-with-streamlit` : routeur local et références officielles embarquées **1.68**, notamment thème, design, layouts, dashboards, charts, data-display, performance et accessibilité. Le resolver explicite a sélectionné l'interpréteur existant `.work/dl-venv`.
- `streamlit-dashboard-quality` : qualité des figures/exports et gates de données, responsive, état et vérification.
- `frontend-design-intelligence` : principes de hiérarchie, responsive et accessibilité. Requête **UX** `dashboard chart hierarchy responsive forms keyboard` via wrapper, source gelée `9b553f6f9ae69c4fa6d9cbeccc97f96d4c229d87` ; recommandations de hiérarchie typographique, labels et clavier. Aucun exemple React/Tailwind repris.
- `build-dashboard` : brief de lecture, définitions des indicateurs et spécification Streamlit ; aucune autre surface de livraison.
- `data-visualization` : comparaisons/distributions/statistiques, lecture mobile, encodages redondants et source visible ; Plotly conservé conformément à la demande.
- `scientific-visualization` : intégrité des sources, origine zéro, normalisation explicite, échelles communes, contraste et limites des importances.
- Context7 : `/streamlit/docs`, documentation courante **faute d'index exact 1.68** ; les API ont été recoupées avec les références/docstrings installées. `/plotly/plotly.py` a fourni les exemples officiels **7.2.0** pour courbes, heatmaps, annotations et tooltips.
- [Documentation officielle Streamlit](https://docs.streamlit.io/develop/api-reference) et [courbes ROC/PR Plotly](https://plotly.com/python/roc-and-pr-curves/).
- Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. [arXiv:2609.00065](https://doi.org/10.48550/arXiv.2609.00065). Notice vérifiée le 8 décembre 2026, version courante v2 ; citation sans suffixe de version.
