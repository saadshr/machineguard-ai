# MachineGuard AI — guide de l’application Streamlit

## Installation après clonage

Application locale de démonstration : quatre pages, inférence indépendante RF/SVM/MLP_V1,
contrôles d’entrées, comparaison des résultats historiques et gestion d’indisponibilité partielle.
Elle ne se connecte pas à une machine industrielle. Aucun service public n’a été déployé.

Environnement effectivement validé : Python 3.12.1, Streamlit 1.68.0, Plotly 7.2.0,
TensorFlow 2.22.0, Keras 3.16.0 et scikit-learn 1.8.0, Windows CPU.

```powershell
git clone https://github.com/saadshr/machineguard-ai.git
cd machineguard-ai
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-app.txt
python -m pip check
python -m streamlit run app.py
```

Ouvrir l’URL locale indiquée par Streamlit, généralement **http://127.0.0.1:8501**.
Pour un clone existant, préserver ses changements avant `git pull --ff-only origin main`.
Sans activation PowerShell : `.venv\Scripts\python.exe -m pip install -r requirements-app.txt`
puis `.venv\Scripts\python.exe -m streamlit run app.py`.
Linux/macOS : activation `source .venv/bin/activate` ; ces plateformes n’ont pas été testées.
Ne pas ouvrir un notebook ni réentraîner les modèles pour lancer l’application.

## Architecture et responsabilités

- `app.py` : configuration, logo SVG local et navigation native `st.Page` / `st.navigation(position='hidden')` ;
  liens `st.page_link` dans des conteneurs à clés propres pour personnaliser la sidebar.
- `.streamlit/config.toml` : thème natif, serveur limité à 127.0.0.1, télémétrie désactivée,
  exclusion des environnements d’audit et des captures du watcher.
- `pages/` : quatre scripts minces ; aucun entraînement ni chargement direct des modèles.
- `app_src/config.py` : racine portable, noms exacts, unités, plages observées et valeurs initiales.
- `app_src/artifacts.py` : chargement, empreintes, schema, seuils et cohérence des CSV ; cache de ressources.
- `app_src/validation.py` : validation stricte des six mesures brutes et avertissements d’extrapolation.
- `app_src/inference.py` : une transformation, trois inférences et erreurs indépendantes.
- `app_src/analytics.py` : données/CSV en cache et graphiques Plotly sur résultats réels.
- `app_src/ui_components.py`, `views.py`, `assets/styles.css` : présentation partagée ; CSS limitée aux classes propres.
- `tests/` : 14 tests historiques, 8 tests d’inférence, 5 AppTest, 4 tests analytiques et scénario Playwright.

Les fonctions métier restent testables hors interface. Les caches ne stockent pas les saisies utilisateur.
Les observations et résultats de formulaire restent seulement dans la session du navigateur, sans persistance serveur.

## Pages et parcours

**Overview** : prévalence principale contextualisée (339 / 10 000 = 3,39 %), distribution des classes,
nuage couple/vitesse des 10 000 observations, prévalence par Type et AP historique.
Les tables, export des observations et figure originale sont consultables à la demande.

**Predict Machine Failure** : Type L/M/H, cinq mesures numériques avec unités et aides,
bouton de prédiction, reset, résultats individuels, avertissement explicite en cas de désaccord,
tableau et graphique score/seuil, observation soumise consultable. Les valeurs soumises sont conservées entre pages.
Les résultats portent sur la dernière observation soumise, pas sur un brouillon modifié non soumis.

**Model Performance** : AP/ROC-AUC séparées des métriques dépendantes du seuil, matrice de confusion
interactive normalisée par classe, analyse des erreurs, seuils et CSV exact. Les courbes ROC/PR interactives
sont rejouées sans entraînement et réconciliées avec les résultats livrés. Les courbes originales,
scores téléchargeables et importance du Random Forest sont consultables à la demande.

**About Project** : données, features, split, algorithmes, sélection, contributions et limites scientifiques.

## Chargement et intégrité

Le cache `st.cache_resource` charge préprocesseur et modèles une fois par processus.
Les lectures déterministes dataset/metrics emploient `st.cache_data`.
Les noms bruts et transformés doivent correspondre à feature_names.json et metadata.
Les empreintes des modèles et du préprocesseur sont vérifiées contre les metadata ; la lecture du CSV brut
vérifie aussi son empreinte. Les lignes de métriques doivent concerner le test, totaliser les bonnes classes
et reprendre les seuils associés aux modèles. Les deux CSV ML se réconcilient.

Un modèle absent, corrompu ou non chargeable devient indisponible sans entraîner les autres dans son échec.
Sans préprocesseur valide, toutes les prédictions brutes sont bloquées. Les erreurs techniques complètes vont
dans les logs ; aucun résultat « normal » de substitution n’est produit.
Après restauration des artefacts, utiliser **Reload validated artifacts**, ou redémarrer le serveur.
Pour actualiser des sources de graphiques restaurées, vider le cache depuis le menu Streamlit ou redémarrer.

## Préprocessing, inférence et décisions

Respecter le [contrat d’intégration](STREAMLIT_INTEGRATION_CONTRACT.md).
Une saisie forme un DataFrame `(1, 6)` dans l’ordre des metadata. Le seul préprocesseur sauvegardé
émet `(1, 8)` dense float32, avec cinq numériques puis Type_L, Type_M, Type_H.
Aucun appel à fit/fit_transform, aucun scaler/encoder reconstitué et aucun double scaling.

RF et SVM : `predict_proba(X)[:, 1]`, classes obligatoirement `[0, 1]`, deux probabilités finies
et normalisées. SVM conserve sa calibration interne au train ; pas de substitution par decision_function.
MLP : `model(X, training=False).numpy()` de shape `(1, 1)`, sans entraînement.
Chaque résultat applique `score >= metadata["models"][name]["threshold"]`.
Les valeurs actuelles sont 0.125, 0.119896445084597 et 0.6173216700553894 ; le code lit les metadata.
La sortie reprend model, raw_score, score_type, threshold, predicted_class et display_label.
Le désaccord n’est pas masqué par un ensemble artificiel.

## Validation des entrées

Rejeter champs manquants/supplémentaires, Type inconnu, booléens numériques, chaînes,
valeurs manquantes, NaN/infini, températures/vitesse/couple non positifs et usure négative.
Les valeurs finies plausibles hors des plages observées sont acceptées avec avertissement.
Ces plages ne sont pas des limites de sécurité industrielle ; aucune consigne de maintenance n’est déduite.
Une transformation non finie ou de dimension incorrecte bloque l’inférence.

## Décisions de conception et skills appliqués

Brief : un utilisateur technique examine une observation et les compromis des modèles, sans connexion live.
Sources : CSV AI4I immuable, metadata validées, métriques historiques de 1 500 lignes/51 pannes.
Lecture : contexte et indicateurs → décision individuelle → détail des erreurs → méthodologie.
Palette : marine profond pour la navigation et les bandeaux, vert minéral pour les actions, accent menthe,
fond clair et panneaux blancs. Les couleurs scientifiques restent bleu RF, violet SVM et ocre MLP ;
statuts accompagnés de texte et d’icônes. Typographie native, unités visibles, tables comme alternative aux graphiques.
Sur mobile, les colonnes s’empilent et la navigation conserve son bouton natif.
Les composants `heading`, `panel`, `note` et `chart` partagent les tokens du thème et les styles applicatifs.
Les hover restent discrets ; `prefers-reduced-motion` désactive les animations et déplacements applicatifs.

- `developing-with-streamlit` : références officielles embarquées dans Streamlit 1.68, API de navigation,
  formulaires, cache, persistance des widgets, thème et affichages avec alt text.
  Le discovery initial sélectionnait l’ancien `.venv` sans Streamlit : le resolver explicite du skill qualité
  a localisé les références de `.work/dl-venv`, environnement effectif d’implémentation.
- `streamlit-dashboard-quality` : thème natif et composants accessibles, cohérence CSV/indicateurs,
  états partiels, reflow, AppTest + vrai navigateur ; pas de migration React/Tailwind ni CSS sur DOM interne.
- `frontend-design-intelligence` : principes responsive/accessibilité et requête UX
  `dashboard form errors accessible focus responsive`, checkout épinglé `9b553f6`.
  Recommandations pertinentes retenues : labels natifs, feedback de soumission, focus clavier.
  Les catalogues React/Tailwind ne s’appliquent pas à cette application Python.
- `build-dashboard` : spécification Streamlit, sources contrôlées, indicateurs réconciliés,
  hiérarchie overview/prédiction/performance ; pas de faux monitoring ou KPI de production.
- `data-visualization` : comparaison/ranking, barres à origine zéro, AP distincte du recall/F1,
  valeurs visibles, information sur le seuil et tables de détail.

Plotly est retenu selon la préférence explicite de cette mission pour des graphiques interactifs.
Le CSS propre traite uniquement la typographie éditoriale et le schéma statique, pas les widgets privés.
Aucune animation décorative ; prefers-reduced-motion est respecté pour le CSS ajouté.
Les contrôles navigateur ne constituent pas une certification WCAG ; lecteurs d’écran et tous les navigateurs ne sont pas testés.

## Tests Python et AppTest

```powershell
python -m unittest discover -s tests -v
python -m pip check
```

Résultat observé : **31 tests réussis**, dont les **14 tests d’origine**, les **8 tests d’inférence**,
les **5 tests AppTest** et **4 tests analytiques**. Les erreurs simulées produisent intentionnellement des logs techniques dans les tests négatifs.
Les tests vérifient API réelles RF/SVM/MLP, seuils dynamiques, transformation unique, saisies invalides,
scores invalides, dimensions, absence/corruption d’artefacts, désaccord réel, pages, formulaire, reset,
extrapolation, indisponibilité partielle et sources CSV manquantes.
La suite d’origine entraîne seulement sa petite sonde de reproductibilité temporaire ; aucun modèle livré n’est réentraîné.

## Vérification Playwright réelle

```powershell
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8503
```

Avec le Playwright MCP disponible dans Codex, exécuter `browser_run_code_unsafe`
avec `filename="tests/browser_verification.js"`. Le fichier est une fonction async prenant `page`,
sans installation de navigateur ou service de production supplémentaire.
Le scénario teste la navigation des quatre pages, cinq champs numériques et Type, prédictions,
valeur zéro rejetée, extrapolation, reset et sélection de la matrice au clavier.
Le cas de désaccord correspond à une observation réelle du test partagé :
L / 300.8 K / 311.8 K / 1417 rpm / 43.4 Nm / 223 min ; aucune prédiction fictive n’est injectée.

Formats de la refonte effectivement exécutés : **1440×1000, 768×1024, 390×844 et 320×800**.
La campagne principale a réussi sans erreur console, requête échouée pertinente ni débordement horizontal.
Les quatre pages ont été revérifiées après la correction des légendes et du comportement de capture de sidebar.
Les premiers essais du scénario nécessitaient des attentes adaptées au rendu asynchrone ; ils ne sont pas
présentés comme des passes. Le parcours final est celui décrit ci-dessus.

Limite observée : l’ouverture directe d’une URL profonde, contrairement à la navigation native depuis la racine,
peut produire des 404 de sondage sur `<page>/_stcore/health` et `host-config` avec Streamlit 1.68.0.
Le frontend retrouve ensuite les endpoints racine et la page fonctionne. Utiliser l’URL racine pour démarrer.
Ce comportement du bootstrap n’a pas été masqué par un serveur ou middleware personnalisé.

## Captures réelles et revue visuelle

Les 24 captures actuelles et le détail des vérifications figurent dans le [rapport de finition visuelle](premium/README.md) :
31 tests réussis et 16 états page/viewport vérifiés, avec contrôles supplémentaires du focus et des mouvements réduits.
Les liens natifs Streamlit 1.68.0 n'exposent pas `aria-current` : la sélection visuelle est claire,
mais ce signal programmatique reste une limite d'accessibilité documentée.
Le [rapport de refonte précédent](redesign/REDESIGN_REPORT.md) conserve les décisions analytiques.
Les six fichiers ci-dessous conservent l'interface initiale, avant refonte : captures du navigateur, pas des mockups.
Les images ont été inspectées : légende et cadrage des résultats corrigés avant livraison.
Les captures sont des vues du viewport ; les pages peuvent défiler.

![Overview desktop](screenshots/01_overview.png)
![Formulaire réel](screenshots/02_prediction_form.png)
![Trois résultats réels](screenshots/03_prediction_results.png)
![Comparaison historique](screenshots/04_model_performance.png)
![Méthodologie](screenshots/05_about_project.png)
![Vue mobile](screenshots/06_mobile_view.png)

## Dépannage et évolution

- Module absent : activer `.venv`, installer requirements-app.txt, vérifier le Python effectivement utilisé.
- Numéro de port déjà utilisé : choisir `--server.port 8502` ou un autre port libre, sans arrêter un service non lié.
- Artefact indisponible : restaurer son fichier de confiance et les versions validées ; pas d’entraînement automatique.
- MLP indisponible : vérifier TensorFlow/Keras ; RF/SVM restent utilisables si le préprocesseur est valide.
- CSV/figure absent : message explicite, aucune donnée ou image inventée.
- Changement d’environnement : ne pas remplacer scikit-learn 1.8.0 pour charger les pickles existants.
- Ajout d’un modèle : le former/évaluer dans un travail séparé, préserver le test, enregistrer son schema,
  sa version, son empreinte et son seuil de validation, puis étendre l’adaptateur et ses tests.
  Ne jamais ajouter un modèle au seul motif d’un meilleur score sur le test historique.

Limites scientifiques : données synthétiques, un split aléatoire, test historiquement consulté,
51 pannes, pas de validation externe/industrielle, pas de calibration réelle garantie, pas de RUL.
Windows CPU et Chromium sont testés ; GPU, Linux/macOS et autres navigateurs ne sont pas revendiqués.
L’application ne remplace ni inspection physique ni décision professionnelle de maintenance.
Toute publication sur un hébergement externe demande une autorisation distincte.
