# MachineGuard AI — présentation d'ingénierie

## Présentation finale remise

- [Présentation finale — PDF consultable sur GitHub](MachineGuard_AI_Presentation_finale_Saad_Sahraoui_Hassan_Hamid.pdf)
- [Présentation finale — PowerPoint éditable](MachineGuard_AI_Presentation_finale_Saad_Sahraoui_Hassan_Hamid.pptx.pptx)

Version finale fournie par le propriétaire, publiée le 12 décembre 2026. Le PDF de 28 pages a été exporté depuis ce fichier avec Microsoft PowerPoint 16.0, en lecture seule, sans modification du PPTX. Le double suffixe `.pptx.pptx` du fichier fourni est conservé. Le PDF permet une consultation statique ; animations et notes du présentateur restent dans le PowerPoint.

## Version de travail précédente et reproduction

Les liens et notes ci-dessous décrivent la version générée antérieure ; la remise finale est accessible ci-dessus.

- [PowerPoint éditable](MachineGuard_AI_Presentation.pptx)
- [PDF de lecture](MachineGuard_AI_Presentation.pdf)
- [Aperçu global](evidence/montage_overview.png)
- [Audit](evidence/presentation_audit.md)
- [Crédits visuels](sources/image_sources.md)

## Parcours de soutenance

**22 diapositives principales**, puis une page de discussion et cinq annexes. La durée visée est de 12 à 15 minutes, hors questions et annexes. Les notes du présentateur contiennent des explications orales et les sources, en français. La conclusion anglaise demandée figure sur la diapositive 22 et dans les notes de discussion.

Le parcours relie le contexte industriel au jeu AI4I 2020, au prétraitement commun, aux baselines RF/SVM, puis à six diapositives consacrées à la conception et à la sélection des MLP. Il traite ensuite les résultats du test historique, les limites, l'architecture logicielle et une démonstration réelle. Les annexes détaillent l'apprentissage, ROC/PR, l'importance RF, les références et les catégories/modes de panne.

## Édition et ressources

Format 16:9, composition 1920 × 1080. Palette marine, cyan, menthe, ambre et rouge. Bahnschrift pour les titres, Arial pour le corps et les graphiques, Consolas pour le code. Ces polices étaient disponibles sur le poste de création. Un autre poste peut substituer les polices absentes.

Les textes, schémas, matrices de confusion et cadres applicatifs sont éditables. Sept graphiques sont des objets PowerPoint natifs avec leurs feuilles de données intégrées et leurs sources. Les captures et figures scientifiques originales restent des images intégrées. Les transitions sont des fondus natifs discrets. Le contenu est complet même sans animation.

Les sources existantes du dépôt sont référencées par les scripts, sans duplication des logos, captures ou figures dans ce dossier. Le PPTX et le PDF embarquent leurs ressources et s'utilisent indépendamment du dépôt. La seule nouvelle image externe est la photographie industrielle créditée dans `sources/image_sources.md`.

Le jury n'a pas été confirmé et n'est pas inventé. Les trois contributeurs sont Saad Sahraoui, Hamid Belhous et Hassan Elhajjam, avec Pr Lasri et l'année 2026–2027.

## Reproduction

Le générateur utilise le moteur `@oai/artifact-tool` du runtime Codex installé, avec Python (`pypdf`, `openpyxl`, `defusedxml`) et Microsoft PowerPoint pour le PDF et les aperçus natifs. Aucun package, navigateur ou logiciel Office n'est installé par les scripts.

1. Conserver la version finale existante dans un autre emplacement avant une régénération.
2. Définir `RUNTIME_NODE`, `RUNTIME_NODE_MODULES` et `PRESENTATIONS_SKILL_DIR` à partir du runtime réellement installé. Le dernier chemin pointe vers le skill `presentations`, qui fournit les outils de validation.
3. Depuis la racine, exécuter avec le Python qui dispose des dépendances :

```powershell
python presentation/scripts/generate_presentation.py
```

Le script lit les sources, génère le PPTX, ajoute les fondus et les notes de source dans les feuilles intégrées, valide le fichier, le rouvre dans le moteur d'import, puis utilise PowerPoint en lecture seule pour produire le PDF et les aperçus. Les auxiliaires et validations détaillées restent dans `.work/presentation/`. Les PNG dans `evidence/slide_previews/` permettent une inspection individuelle.

La remise finale exige de rendre le PDF et de revoir toutes les diapositives. Le dossier `evidence/` conserve les empreintes des sources, les architectures effectivement lues, le storyboard et l'audit. Les vérifications ne constituent pas une certification scientifique ou institutionnelle. Aucun entraînement ni nouvelle exécution de la suite applicative n'est revendiqué pour cette présentation.

La présentation finale est publiée sur GitHub avec son export PDF. L'application, les modèles et les rapports existants restent inchangés.
