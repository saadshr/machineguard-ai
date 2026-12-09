# Audit de livraison — MachineGuard AI

Contrôle réalisé le 9 décembre 2026. Le périmètre de cette livraison est exclusivement le dossier `presentation/`.

## Résultat de la vérification

La présentation finale contient 28 diapositives : 22 principales pour une soutenance visée de 12 à 15 minutes, une discussion et cinq annexes. Le format est 16:9. Microsoft PowerPoint 16.0 a réellement ouvert le fichier en lecture seule et produit le PDF de 28 pages ainsi que les 28 aperçus PNG de 1920 × 1080 pixels. Le fichier PPTX a également été réimporté avec succès dans le moteur de génération.

Les vérifications structurelles et scientifiques automatisées sont réussies ; leurs résultats et les empreintes des fichiers finaux figurent dans [delivery_checks.json](delivery_checks.json). L'ouverture et l'export natifs sont consignés dans [powerpoint_export.json](powerpoint_export.json).

## Édition et revue visuelle

- 549 formes éditables, sept graphiques PowerPoint natifs et sept classeurs de données intégrés.
- Les valeurs des séries et de leurs classeurs ont été comparées aux métadonnées, métriques et statistiques réelles du projet. Les valeurs numériques originales sont conservées sans arrondi supplémentaire dans les données intégrées.
- Les 28 diapositives comportent des notes du présentateur avec sources, et un fondu natif discret.
- Chaque diapositive a été inspectée individuellement dans les rendus natifs PowerPoint. Après les dernières corrections d'espacement et de texte, les diapositives 19 à 22 ont été revues individuellement. La planche finale des 28 pages a été inspectée.
- Les 28 pages du PDF final ont été rendues par Poppler ; les pages 13 et 21 ont été inspectées à leur taille de lecture pour contrôler le code Keras et la démonstration applicative.
- Les corrections issues de la revue portent notamment sur les polices effectivement enregistrées, la lisibilité de l'extrait Keras, l'espacement des quatre mockups, le titre de démonstration et la conclusion anglaise visible.

Les textes, schémas, matrices et cadres de navigateur restent éditables. Les photographies, captures et figures scientifiques restent des images. Les cinq captures applicatives utilisées sont intégrées à l'identique : leurs empreintes binaires dans le PPTX correspondent aux fichiers sources. Les courbes d'apprentissage originales sont conservées ; aucun historique numérique n'a été inventé pour les redessiner. Les quatre vues de synthèse sont volontairement réduites sur la diapositive 20 ; une vue de résultat agrandie figure ensuite.

## Fidélité scientifique et provenance

Les notebooks, le rapport final V1, les métadonnées et les artefacts sauvegardés constituent les preuves du contenu. Les 32 fichiers du manifeste scientifique protégé et les 32 sources auditées sont inchangés. Aucun entraînement, ajustement du seuil ou changement de résultat n'a été exécuté.

La configuration Keras sauvegardée confirme les couches denses 32, 16 et 1, soit 833 paramètres pour V1. Les configurations RF/SVM et le préprocesseur ont été inspectés en lecture seule. Les résultats présentés distinguent la sélection sur validation de la comparaison sur le test historique. Les limites sont explicites : jeu synthétique, test déjà consulté, absence de validation temporelle ou externe et de calibration industrielle ; aucune prédiction de durée de vie restante n'est revendiquée.

Les 31 tests mentionnés sur la diapositive de conclusion correspondent aux preuves historiques du projet. La suite applicative n'a pas été relancée pour cette tâche documentaire et aucune nouvelle réussite de ces tests n'est revendiquée.

Les sources détaillées, l'extrait de code et les configurations sont conservés dans les fichiers JSON de ce dossier. La photo industrielle et sa licence Pexels sont référencées dans [image_sources.md](../sources/image_sources.md), dans les notes et sur la page de références. Les logos et captures proviennent du projet existant. La photo de référence de couverture a servi uniquement à guider la composition et n'est pas intégrée au livrable.

## Identités et limites de livraison

La couverture utilise les identités confirmées : Saad Sahraoui, Hamid Belhous, Hassan Elhajjam, avec Pr Lasri et l'année 2026–2027. Aucun membre de jury non confirmé n'a été ajouté. Une attribution ancienne « Saad / Person 3 » subsiste dans le code de la page About de l'application ; cette incohérence est documentée dans l'audit des sources, sans modification de l'application ni retouche des captures.

Bahnschrift, Arial et Consolas étaient disponibles sur le poste de contrôle. Un autre poste peut substituer une police absente. Le PDF constitue la version de lecture stable ; le PPTX conserve l'édition native des objets. La durée orale reste une cible à confirmer par répétition.

Les scripts de génération et de contrôle sont fournis ; leurs dépendances sont décrites dans [README.md](../README.md). La production du PDF repose sur Microsoft PowerPoint installé. Aucun service externe n'a reçu le contenu du projet. Cette livraison ne constitue pas une certification industrielle ou institutionnelle.

Les changements sont conservés dans des commits locaux sur `main`. Aucun push ni publication GitHub n'est effectué pour cette demande.
