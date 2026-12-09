# saad_template

Modèle personnel demandé par l'utilisateur, extrait du rapport `ML2-Customer-Segmentation/reports/latex/main.tex` et de son préambule. Ce modèle ne remplace pas le modèle institutionnel `ensam_rabat`.

Style : A4, `book` 12 pt/oneside, Latin Modern, marges de 2,5 cm, marine `#12304A`, or `#B8903A`, fonds `#EAF1F5`, gris `#3F4A52`. Couverture UM5 à gauche/ENSAM à droite, titre entre règles marine/or, champs auteurs/encadrant/année. Bibliographie auteur-année, `biblatex`/Biber, tri `nyt`.

Les champs propres au rapport ML2 sont remplacés par des macros de métadonnées ; aucun résultat de segmentation n'entre dans le nouveau rapport. Les logos sont copiés sans retouche. `reference/` conserve les sources inspectées pour traçabilité, sans être compilé. Les fichiers originaux du projet ML2 restent inchangés.

Pour un nouveau projet, copier `main.tex`, `preamble.tex`, `metadata.tex`, `cover.tex`, `content.tex`, `references.bib` et `logos/`, puis renseigner les métadonnées confirmées et remplacer le contenu témoin. Compiler avec pdfLaTeX, Biber, puis deux passages pdfLaTeX. Les champs « À compléter » sont intentionnels dans le kit et ne doivent pas être présentés comme une couverture finalisée.

La V2 MachineGuard AI applique cette feuille de style avec une couche de compatibilité distincte afin de réutiliser les sources scientifiques de la V1 à l'identique. Elle n'utilise ni le titre, ni le module, ni les personnes, ni la date du document de référence.
