# Audit final du rapport MachineGuard AI

Date : **9 décembre 2026**. Base technique : **`d109d7a`**, branche `main`. Statut : **livraison documentaire techniquement vérifiée ; validation scientifique et pédagogique humaine à réaliser avant remise**.

## Livrables

- [PDF final de 70 pages](output/MachineGuard_AI_Rapport_Final.pdf), A4, environ 7,18 Mo.
- Projet XeLaTeX modulaire : `main.tex`, préambule, métadonnées, couverture, résumés, glossaire, introduction, six chapitres, conclusion, bibliographie et deux annexes.
- **41 figures référencées** : 26 nouvelles figures/diagrammes scientifiques, une figure historique d'apprentissage préservée et 14 captures applicatives réelles.
- Huit tableaux numérotés, deux courts extraits du code réel et 18 références bibliographiques utilisées.
- Scripts de génération, de capture, de compilation et d'audit ; preuves structurées dans `evidence/`.

## Conformité au template fourni

Le dossier externe `template_ENSAM_complet` a été inventorié récursivement : **47 fichiers**. Son `main.tex`, sa classe, sa couverture, son README, sa configuration de compilation, les logos et un rendu de couverture ont été inspectés. Aucun `.sty` distinct n'a été trouvé. Le guide rédactionnel cité dans le README du template n'est pas présent ; aucune consultation ni conformité à ce guide absent n'est revendiquée.

La classe `rapport.cls` et les logos ENSAM/UM5 sont copiés **sans modification**, contrôlés par SHA-256. Les 47 fichiers du dossier original conservent leurs empreintes après travail. Le rapport utilise réellement cette classe : A4, 12 pt, marges latérales 2,5 cm, supérieure 2 cm et inférieure 3,5 cm. Times New Roman est disponible, utilisée et embarquée ; Consolas est utilisée pour le code et les polices mathématiques du modèle pour les équations.

Les adaptations sont isolées du fichier de classe : français, année 2026–2027, interligne 1,5 explicite, couverture de projet académique avec trois auteurs et un seul encadrant. L'interligne annoncé par le README du modèle n'était pas activé dans sa classe ; il l'est dans le préambule du rapport. Les listes, le code et certains tableaux ont un espacement local adapté à la lecture. La disposition institutionnelle de couverture, les règles du titre, les logos authentiques, les en-têtes/pieds et les numérotations sont conservés avec libellés adaptés. Les mentions fictives d'entreprise, diplôme, jury et encadrement professionnel ne sont pas reprises.

Identités confirmées par l'utilisateur : **Saad Sahraoui**, **Hamid Belhous**, **Hassan Elhajjam** ; encadrant **Pr Lasri**. Aucun prénom ou titre supplémentaire de l'encadrant n'est inventé. La date de soutenance et un éventuel jury ne sont pas fournis et n'apparaissent pas sur la couverture.

## Exactitude scientifique

Le script `build_figures.py` a réussi sur les artefacts sauvegardés et le CSV original, sans fit ni réécriture d'un artefact scientifique. Il vérifie les empreintes, les schémas, les UDI ordonnés, les labels, les matrices, les moyennes/variances train-only et les sorties des modèles. Les résultats sont enregistrés dans [statistics.json](evidence/statistics.json).

Constats indépendants :

- CSV : **10 000 × 14**, **9 661 normaux**, **339 pannes**, prévalence **3,39 %** ; aucune valeur manquante ni ligne complète dupliquée.
- Deux identifiants réels : `UDI` et `Product ID`. La fiche UCI emploie `UID`, le CSV livré `UDI` ; le rapport distingue les deux.
- **27 désaccords cible/modes** conservés : 9 cibles panne sans mode positif, 18 cibles normales avec mode positif.
- Six entrées brutes, huit caractéristiques transformées ; catégories explicites L/M/H.
- Train **7 000/237 pannes**, validation **1 500/51**, test historique **1 500/51** ; ensembles disjoints et mêmes lignes pour les trois modèles.
- Scaler ajusté sur **7 000** lignes uniquement ; aucun double scaling ni nouvelle partition.
- RF : 200 arbres, profondeur non limitée, feuille minimale 1, poids équilibrés, graine 42. SVM : RBF, C=10, gamma scale, probabilités internes, poids équilibrés.
- MLP V1 : 8–32–16–1, dropout 0,2, 833 paramètres ; V2/V3 et la sélection sur validation sont documentés. Les meilleurs poids de V1 sont conservés sans nouveau fit après choix du seuil.

Métriques du CSV **reproduites par les modèles livrés**, sans mise à jour de ceux-ci :

- RF : seuil **0,125** ; exactitude **0,950667**, précision **0,394495**, rappel **0,843137**, F1 **0,537500**, ROC-AUC **0,977970**, AP **0,749902** ; VN/FP/FN/VP **1383/66/8/43**.
- SVM : seuil **0,119896445084597** ; exactitude **0,938667**, précision **0,330579**, rappel **0,784314**, F1 **0,465116**, ROC-AUC **0,967083**, AP **0,620821** ; **1368/81/11/40**.
- MLP : seuil **0,6173216700553894** ; exactitude **0,949333**, précision **0,387387**, rappel **0,843137**, F1 **0,530864**, ROC-AUC **0,972056**, AP **0,669424** ; **1381/68/8/43**.

La différence entre le gagnant ML de validation (SVM) et la meilleure AP du test historique (RF) est expliquée. AP ne désigne pas l'intégrale trapézoïdale PR ni la métrique Keras de suivi. Les seuils sont propres aux modèles ; aucun classement de risque commun, vote des trois modèles, calibration industrielle, gain financier, RUL ou date de panne n'est inventé.

Les **32 fichiers scientifiques protégés** conservent leurs empreintes. L'application et ses modules ne sont pas modifiés par cette phase de rapport. Les entraînements complets des notebooks 02–04 ne sont pas relancés.

## Tests actuels et preuves historiques

Nouvelle exécution : `python -m unittest discover -s tests -v` → **31 tests réussis en 46,547 s**. [Preuve de résultat](evidence/test_results.json). La sonde de reproductibilité temporaire déjà présente est incluse ; elle ne remplace ni ne réentraîne les modèles livrés.

Les résultats navigateur de la finition précédente couvrant 16 états page/viewport restent des preuves historiques, explicitement séparées de cette livraison. Le nouveau parcours de captures du rapport vérifie les quatre pages, le formulaire, la soumission réelle, les résultats indépendants, les courbes et l'importance.

## Captures et figures

**14 PNG natifs 3840 × 2160** : contexte Chromium 158 sous Windows, viewport 1920 × 1080, DPR mesuré environ 2. Les dimensions sont vérifiées dans le buffer PNG ; aucune interpolation, retouche ou reconstruction générative n'est appliquée. Aucun échec de requête ni erreur console n'est relevé dans le parcours final. [Manifeste complet et empreintes](evidence/screenshots.json).

Les premières captures ont été écartées après découverte d'un défilement appliqué au mauvais conteneur et d'un formulaire encore partiellement chargé. Le scénario final attend les inputs/SVG et fait défiler `stMain`. Les 14 captures finales ont été inspectées. Elles montrent des viewports, pas toute une page déroulante ; les détails importants disposent de vues distinctes. La dernière capture conserve les anciens crédits réellement affichés dans l'application.

Les 26 nouvelles figures sont fournies en PDF et PNG 300 dpi. Le texte/les axes sont vectoriels ; les nuages sont rasterisés à 300 dpi sans supprimer de points. Classes, histogrammes, boîtes, corrélations, deux relations bivariées, types, modes, matrices, six métriques, ROC, PR, seuils, importance et schémas sont liés aux données et au code. Les transformations sont documentées dans [figure_manifest.json](evidence/figure_manifest.json). Aucune incertitude, série d'apprentissage ou frontière SVM ajustée fictive n'est ajoutée.

La figure historique de loss/accuracy des trois réseaux est copiée sans retouche à sa résolution native. Les séries numériques n'étant pas exportées, le rapport ne les invente pas. Ses libellés anglais d'origine sont conservés et sa légende/interprétation sont en français.

## Bibliographie et provenance

**18 entrées BibTeX citées**, sans clé orpheline ni référence inutilisée. Les notices des articles fondateurs RF/SVM, du livre de Goodfellow et al., de l'article PR, du jeu UCI, des API officielles et de *Scientific Agent Skills* ont été recoupées avec les sources publiques. La référence procédurale est ajoutée à la note d'assistance documentaire, pas présentée comme une preuve de performance du projet.

L'accès au texte éditeur complet de Carvalho et al. a échoué ; l'abstract institutionnel des auteurs a été ouvert et les métadonnées éditeur visibles ont été recoupées. Cette référence ne soutient qu'une phrase de contexte général, aucun résultat ou chiffre du projet. Le registre [bibliography_verification.json](evidence/bibliography_verification.json) signale cette portée d'accès. Les autres entrées s'appuient sur les pages officielles ouvertes. Les contrôles de syntaxe et d'identifiants ne sont pas présentés comme une validation humaine complète des propositions.

[source_manifest.json](evidence/source_manifest.json), [claims.json](evidence/claims.json) et [consistency_manifest.json](evidence/consistency_manifest.json) relient les paragraphes, fichiers et valeurs. Les registres indiquent **validation humaine en attente** ; aucun signataire humain, accord de remise ou certificat de conformité n'est fabriqué.

## Compilation et revue du PDF

XeLaTeX → BibTeX → deux passages XeLaTeX, **sans shell-escape**. La dernière compilation réussit. Contrôles : **70 pages A4**, polices incorporées, **292 liens** dont **260 internes**, zéro citation/renvoi indéfini, zéro débordement `Overfull`, zéro caractère manquant et aucune page vide détectée. [Métadonnées, empreinte et contrôles PDF](evidence/pdf_checks.json).

Les **70 pages ont été rendues et inspectées** en huit planches ; couverture, noms, résumés, listes, chaque ouverture de chapitre, tableaux, équations, figures, bibliographie, annexes et dernière page sont contrôlés. Des rendus à 2200 pixels complètent la revue des équations, des métriques et des résultats applicatifs. [Registre de revue](evidence/visual_review.json).

Corrections finales : table des matières séparée de l'abstract, titres sans coupure de mots, suppression d'une fin de chapitre presque isolée, huit features réunies dans le même listing, captures chargées et correctement cadrées. Aucun chevauchement, tableau tronqué ou figure déformée n'a été observé dans la version finale. Les petites vues de dashboard illustrent la composition ; les valeurs essentielles sont aussi disponibles en tableaux et figures scientifiques lisibles.

## Réserves restantes et remise

- Validation académique et scientifique finale par les auteurs et Pr Lasri avant remise. Le rapport n'est pas une certification institutionnelle ou industrielle.
- Certains anciens README et les crédits de l'application mentionnent encore Saad pour la contribution 3 ; le rapport applique la confirmation de l'équipe en faveur de Hassan et signale la divergence sans retoucher l'interface.
- Jeu synthétique, test déjà consulté, un seul split avec 51 pannes, aucune validation externe/chronologique/par machine, aucune calibration ou rentabilité réelle garantie.
- PDF non balisé PDF/UA ; pas de certification WCAG ni revue par lecteur d'écran.
- Compatibilité Overleaf conditionnée par la disponibilité légale de Times New Roman ; aucune police Microsoft n'est redistribuée et aucun projet n'a été envoyé à un service externe.
- Aucun push ni déploiement effectué pendant cette phase. Les sources et le PDF sont remis localement avec leurs commits de documentation.
