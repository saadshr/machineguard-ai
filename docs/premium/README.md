# MachineGuard AI — Industrial Intelligence

Passe visuelle du 8 décembre 2026, basée sur `22a379b`, branche `main`. L'application et ses analyses restent locales ; cette passe n'autorise aucun push ni déploiement.

## Identité et système visuel

- Monogramme MG et signature MachineGuard AI en SVG local : aucun asset externe, image de stock ou package ajouté.
- Marine profond `#092A30`, bandeaux `#10363C`, action vert minéral `#0B655C`, accent menthe `#A4E8D2`, fond clair `#EFF5F1` et panneaux blancs.
- Une échelle typographique commune, titres plus affirmés, chiffres tabulaires, notes méthodologiques opaques et lisibles.
- Surfaces différenciées : KPI vert tendre, panneaux analytiques blancs, contexte teinté, résultats avec bordure d'état. Rayons, bordures, ombres et espacements sont définis dans les tokens du thème/CSS.
- Hover discret des boutons et contours ; apparition du bandeau limitée à 220 ms. Les mouvements applicatifs sont désactivés avec `prefers-reduced-motion: reduce`.
- Contours de focus explicites sur les commandes du workspace et menthe sur les liens de navigation.

## Composants et navigation

La sidebar de 252 px utilise le logo natif `st.logo`. Les quatre pages restent enregistrées par `st.navigation(position='hidden')` ; leurs liens sont des `st.page_link` natifs dans des conteneurs à clés explicites. Le menu sélectionné est signalé par son fond et un trait latéral. La sidebar conserve ses commandes natives de rétraction.

Les styles personnalisés ciblent des classes applicatives, les classes publiques `st-key-*` et des éléments sémantiques. Aucun sélecteur `data-testid` ou classe interne `st-emotion-*` n'est utilisé dans le CSS de production. Les outils de vérification peuvent inspecter ces structures pour mesurer le rendu.

`heading`, `panel`, `note` et `chart` centralisent la présentation dans `app_src/ui_components.py`. Les notes statiques utilisent une classe propre pour éviter l'opacité héritée des captions natives sur les nouvelles surfaces. Les formulaires, boutons, selects, tableaux, alertes, liens et expanders restent des commandes Streamlit.

Les grilles se replient sur tablette/mobile. Les figures gardent leurs données, leurs traces, seuils, axes et légendes ; seuls la police, les grilles et l'environnement visuel sont harmonisés. Les trois couleurs de modèles conservent leur signification.

## Vérification

Les résultats, captures et contrôles finaux sont regroupés dans ce dossier. Le scénario reproductible reste [tests/browser_verification.js](../../tests/browser_verification.js), avec le serveur local sur le port 8503.

Les 31 tests existants couvrent les pages, l'inférence, les cas d'erreur et les calculs. Les vérifications de rendu et les captures relèvent de Playwright, pas d'AppTest. Les campagnes navigateur sont exécutées séparément par largeur pour garder des preuves lisibles.

Résultats finaux : **31 tests réussis en 40,576 s**, **16 états page/viewport** contrôlés (1440×1000, 768×1024, 390×844 et 320×800), sans exception applicative, erreur console ni requête échouée dans ces parcours. Les contrôles de largeur n'ont détecté aucun débordement horizontal de page ou de graphique. Les 24 captures ont été inspectées.

Le parcours couvre les trois prédictions indépendantes, la saisie zéro rejetée, l'extrapolation, le reset, la persistance, un désaccord réel, la sélection SVM au clavier, les courbes et les exports. Les CSV téléchargés contiennent 3 lignes de métriques et 4 500 scores, réconciliés avec les résultats livrés. Le focus visible et la désactivation des mouvements demandée par le système ont également été vérifiés. Neuf paires de couleurs opaques mesurées donnent des contrastes de 5,74:1 à 12,20:1 ; cet échantillon ne couvre pas tous les états natifs.

Preuves structurées : [résultats navigateur](browser-results.json) et [tests, intégrité et contrastes](verification.json). Les empreintes scientifiques de référence restent dans [le manifeste existant](../redesign/protected-artifacts.json).

Les premières tentatives du scénario ont révélé un encodage incorrect de ses propres libellés et des attentes trop courtes lors des reruns. Ces tentatives ne sont pas comptées comme des passes. Le fichier final est en UTF-8 ; les captures attendent que la largeur SVG Plotly corresponde au conteneur natif après reflow.

Les données, modèles, notebooks et résultats scientifiques restent identiques à la base. `app_src/analytics.py`, `artifacts.py`, `inference.py` et `validation.py` sont inchangés. Aucune dépendance installée ou ajoutée.

## Captures finales

- Ordinateur : [Overview](overview-desktop.png), [formulaire](prediction-form-desktop.png), [résultats](prediction-results-desktop.png), [Performance](performance-desktop.png), [About](about-desktop.png).
- Analyses : [confusion](confusion-desktop.png), [ROC](roc-desktop.png), [PR](pr-desktop.png), [importance](importance-desktop.png).
- Tablette : [Overview](overview-tablet.png), [prédiction](prediction-tablet.png), [Performance](performance-tablet.png), [About](about-tablet.png).
- Mobile : [Overview](overview-mobile.png), [prédiction](prediction-mobile.png), [Performance](performance-mobile.png), [About](about-mobile.png).
- Reflow 320 px : [Overview](overview-reflow.png), [prédiction](prediction-reflow.png), [Performance](performance-reflow.png), [About](about-reflow.png).
- Accessibilité et détail mobile : [focus du formulaire](focus-desktop.png), [courbe PR mobile](pr-mobile.png).

Captures originales du navigateur, aux dimensions du viewport. Les pages peuvent défiler ; les captures ne sont pas des montages de pages complètes.

## Skills et références

Les six skills demandés sont appliqués : `developing-with-streamlit`, `streamlit-dashboard-quality`, `frontend-design-intelligence`, `build-dashboard`, `data-visualization` et `scientific-visualization`. Leurs références déjà consultées dans ce projet restent applicables : thème natif, CSS ciblée, hiérarchie, responsive, contraste et conservation des encodages scientifiques.

Pour cette passe, les API de logo, navigation masquée, liens de page et clés de conteneurs ont été recoupées avec les docstrings installées de **Streamlit 1.68.0**. Context7 sert une documentation courante faute d'index exact 1.68 ; l'API locale a donc servi d'arbitre, notamment pour la taille entière du logo et `icon_size`.

Les détails des références UX, Plotly et la référence bibliographique *Scientific Agent Skills* sont conservés dans le [rapport précédent](../redesign/REDESIGN_REPORT.md). Le rendu est vérifié avec les versions existantes Streamlit 1.68.0 et Plotly 7.2.0, sans migration React.

## Limites

Les menus, grilles de données, popovers et certains états restent natifs Streamlit. Les styles sont vérifiés sur la version épinglée ; une mise à jour du framework demande une nouvelle revue visuelle. Ces contrôles ne constituent pas une certification WCAG ni un test de lecteur d'écran. Les limites scientifiques de la démonstration synthétique restent affichées.

Limite observée de Streamlit 1.68.0 : les liens natifs `st.page_link` n'exposent pas `aria-current` dans le DOM. La page active est visible dans la sidebar, mais son état courant n'est pas annoncé par cet attribut aux technologies d'assistance. Aucun script de modification du DOM interne n'est ajouté pour contourner cette limite.
