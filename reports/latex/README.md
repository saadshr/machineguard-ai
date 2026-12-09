# Rapport d'ingénierie MachineGuard AI — ENSAM Rabat

Rapport commun en français, année universitaire **2026–2027**. Auteurs confirmés : **Saad Sahraoui, Hamid Belhous et Hassan Elhajjam**. Encadrant unique : **Pr Lasri**.

- [PDF final](output/MachineGuard_AI_Rapport_Final.pdf)
- [Audit de livraison](FINAL_REPORT_AUDIT.md)
- [Entrée LaTeX](main.tex)
- [Bibliographie](references.bib)
- [Preuves et contrôles](evidence/)

Le rapport documente le code et les résultats du commit applicatif `d109d7a`. Les modèles, les données et les résultats historiques n'ont pas été remplacés. Les contrôles actuels sont distingués des entraînements historiques. Aucun push, déploiement ou transfert vers Overleaf n'est effectué par cette phase.

## Structure éditoriale

La couverture, les résumés français/anglais, les listes et le glossaire précèdent l'introduction générale. Six chapitres traitent le contexte industriel, AI4I/EDA, le prétraitement et ML, les MLP, l'évaluation et l'application. La conclusion est suivie de la bibliographie et de deux annexes de reproduction et de preuves.

`metadata.tex` centralise les identités et le titre. `chapters/` et `annexes/` contiennent le texte ; `generated/` contient les tableaux et les courts extraits réels du code. Les chiffres sont issus des artefacts et les figures portent leur source dans le texte ou leur légende.

## Template ENSAM

Le modèle d'origine est le dossier `template_ENSAM_complet` fourni par l'utilisateur. Son chemin et les empreintes de ses 47 fichiers figurent dans [template_manifest.json](evidence/template_manifest.json).

`rapport.cls` et les deux logos institutionnels sont copiés **octet pour octet**. Le dossier source externe n'est pas modifié. Le document utilise cette classe : A4, 12 pt, marges gauche/droite 2,5 cm, haute 2 cm, basse 3,5 cm. Times New Roman est conservée et incorporée au PDF ; Consolas sert aux extraits de code, les polices mathématiques viennent du template.

Les attributs Git locaux préservent aussi les fins de ligne et les espaces des fichiers institutionnels copiés. Le contrôle d'espaces y est désactivé uniquement pour conserver ces originaux ; les sources rédigées pour le projet restent contrôlées.

Les adaptations sont séparées dans `preamble.tex`, `metadata.tex`, `main.tex` et `chapters/cover.tex` : français, interligne 1,5 explicitement activé, année 2026–2027, titre académique, trois auteurs et un seul encadrant. La couverture conserve les logos latéraux, l'institution et la formation centrées, le titre entre règles et l'année en bas. Les mentions de diplôme, entreprise, second encadrant et jury non confirmés ne sont pas reproduites. Les en-têtes, pieds et numérotations de la classe sont conservés avec libellés et année adaptés.

Le README d'origine annonce un guide `school_docs/Guide_Redaction_Memoires_PFE.txt`, absent du dossier reçu, et un interligne 1,5 que la classe n'active pas. Ce guide n'a donc pas été présenté comme consulté. `template_reference/` conserve les fichiers explicatifs et la couverture d'origine ; ce sont des références, pas les points d'entrée à compiler.

## Compilation locale

Prérequis existants utilisés : MiKTeX/XeLaTeX, BibTeX et **Times New Roman**. Depuis la racine du dépôt, dans PowerShell :

```powershell
& reports/latex/scripts/compile_report.ps1
```

Le script exécute XeLaTeX, BibTeX, puis deux passages XeLaTeX. Il conserve les auxiliaires sous `.work/report-build/`, rejette les renvois indéfinis, les caractères manquants et les débordements, puis copie le résultat vers `output/MachineGuard_AI_Rapport_Final.pdf`. Il n'active pas shell-escape et n'installe aucun paquet automatiquement. Les sorties doivent encore être inspectées visuellement après une modification.

Équivalent manuel depuis `reports/latex/`, avec un dossier `build/` existant :

```powershell
xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error '-output-directory=build' main.tex
bibtex build/main
xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error '-output-directory=build' main.tex
xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error '-output-directory=build' main.tex
```

Sur Overleaf, importer le contenu du dossier et choisir **XeLaTeX** avec `main.tex`. La disponibilité de Times New Roman doit être assurée légalement ; les fichiers Microsoft ne sont pas redistribués ici. Une police de remplacement demanderait une adaptation explicite et une nouvelle revue. Aucun besoin de minted ou de service externe n'est introduit.

## Reproduire les figures et vérifier les sources

Depuis la racine, dans l'environnement scientifique installé avec `requirements-app.txt` :

```powershell
.venv\Scripts\python.exe -X utf8 reports/latex/scripts/build_figures.py
.venv\Scripts\python.exe -X utf8 reports/latex/scripts/audit_sources.py
```

Le script de figures ne fait aucun fit et écrit seulement dans le dossier du rapport. Il vérifie CSV, schémas, membership, scaler train-only et métriques des modèles sauvegardés. Il produit **26 figures originales en PDF/PNG**, plus une **copie native de la figure historique d'apprentissage**. Les histogrammes utilisent trente classes de largeur égale ; les boîtes suivent 1,5 IQR ; les courbes sont sans lissage ; l'importance est celle de la forêt sauvegardée, sans explication causale inventée. [Le manifeste](evidence/figure_manifest.json) décrit chaque transformation.

Les figures PDF restent vectorielles, à l'exception des points des nuages volontairement rasterisés à 300 dpi. Les PNG nouveaux sont exportés à 300 dpi. La courbe historique reste à sa résolution initiale : les séries numériques ne sont pas inventées ni numérisées à partir de l'image.

## Captures réelles 4K

Lancer l'application sur le port 8503, puis utiliser le Playwright MCP :

```text
browser_run_code_unsafe(filename="reports/latex/scripts/capture_streamlit.js")
```

Le scénario retourne un manifeste JSON à sauvegarder dans `evidence/screenshots.json`, puis `audit_sources.py` y ajoute les empreintes des PNG. Il utilise les données et modèles locaux ; aucun mockup ni rééchantillonnage n'est appliqué.

Les **14 PNG** sont des viewports **3840 × 2160**, obtenus à **1920 × 1080, DPR 2**, vérifiés à partir des dimensions réelles du buffer. Le défilement cible le conteneur Streamlit et les captures attendent les champs et SVG effectivement rendus. Les premières captures de travail ont été écartées après inspection ; elles ne constituent pas les preuves finales. Les pages défilent, donc ces vues ne prétendent pas être des captures de pages entières. [Le manifeste](evidence/screenshots.json) donne dimensions, navigateur, URL locale et empreintes.

## Contrôle du PDF

`scripts/audit_pdf.py` utilise `pypdf` pour vérifier texte, format, renvois internes et métadonnées. Pour cette livraison, il a été exécuté avec le runtime PDF déjà fourni par Codex ; aucune dépendance applicative n'a été ajoutée. Poppler a rendu toutes les pages. Les rendus de travail et planches de revue restent dans `.work/report-render/`, ignoré par Git. Refaire l'inspection de couverture, listes, débuts de chapitres, équations, grandes figures, bibliographie, annexes et dernière page après une révision.

## Réserves et validation humaine

Les 18 références ont fait l'objet d'un contrôle technique des notices publiques et de leur usage. [Le registre bibliographique](evidence/bibliography_verification.json) distingue l'accès aux pages officielles de l'accès limité à l'abstract et aux métadonnées de Carvalho et al. Aucun DOI n'est inventé. La référence *Scientific Agent Skills* est citée dans la note méthodologique car ces procédures ont contribué au travail.

Les identités et contributions sont confirmées par l'utilisateur. L'application et certains README comportent encore une ancienne attribution de la troisième contribution à Saad ; le rapport retient Hassan et conserve les captures réelles sans retouche. Ces divergences sont documentées. La date de soutenance et un éventuel jury ne sont pas fournis et ne sont pas inventés.

La validation scientifique des auteurs et la validation pédagogique restent nécessaires avant remise. Les registres ne prétendent pas qu'un humain a déjà signé chaque source. Le PDF n'est pas balisé PDF/UA. Le benchmark synthétique, le test historiquement consulté, les 51 pannes et l'absence de données externes limitent la portée des résultats.
