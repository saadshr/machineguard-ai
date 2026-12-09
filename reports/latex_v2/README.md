# MachineGuard AI — V2 avec saad_template

Cette version reprend **le même contenu** que la [V1 ENSAM Rabat](../latex/README.md) avec le modèle personnel **`saad_template`** : Latin Modern, marine/or, couverture et titres du rapport de référence ML2.

- [PDF V2](output/MachineGuard_AI_Rapport_V2_saad_template.pdf)
- [Point d'entrée](main.tex)
- [Contrôle de conservation et de qualité](V2_AUDIT.md)
- [Kit du modèle réutilisable](../templates/saad_template/PROFILE.md)

## Conservation du contenu

La V2 importe directement les chapitres, annexes et glossaire de `../latex/`. Les tableaux générés, les 41 figures et les 18 références sont les mêmes fichiers ; aucune copie réécrite du texte scientifique n'est créée. Les noms restent Saad Sahraoui, Hamid Belhous et Hassan Elhajjam, avec Pr Lasri et l'année 2026–2027.

`metadata.tex` adapte ces mêmes informations à la couverture marine/or. `compatibility.tex` fournit uniquement les macros de présentation et chemins nécessaires au texte de la V1. Le style des citations devient auteur-année et les numéros de pages/renvois s'actualisent automatiquement. Le nombre de pages peut donc différer.

Les passages du contenu qui décrivent `rapport.cls`, Times New Roman, XeLaTeX et les commandes de la V1 sont **conservés mot pour mot**, conformément à la demande. Ils documentent la fabrication de la version d'origine. Pour compiler cette V2, utiliser les instructions ci-dessous. Les réserves scientifiques, notes de traçabilité et anciennes attributions documentaires ne sont pas corrigées ou supprimées dans le texte partagé.

## Compilation

Depuis la racine du dépôt, avec MiKTeX/TeX Live et Biber disponibles :

```powershell
& reports/latex_v2/compile.ps1
```

Le script lance pdfLaTeX, Biber et deux passages pdfLaTeX, sans shell-escape. Il écrit les auxiliaires dans `.work/report-v2-build/` puis remet le PDF dans `output/` après contrôle des erreurs, renvois, caractères et débordements. Biber utilise des chemins relatifs pour éviter un problème Windows/Perl avec le tiret Unicode du chemin du dépôt. Aucune configuration globale de MiKTeX n'est modifiée.

Après compilation, `python reports/latex_v2/audit_v2.py` vérifie les empreintes, les imports partagés, les 18 références, les liens internes et les 67 pages A4 (Python avec `pypdf`). Les contrôles des sources ML2 et du skill exigent les chemins locaux enregistrés dans le manifeste. La revue visuelle reste une étape distincte.

Les sources utilisent des chemins relatifs. Pour un transfert manuel vers Overleaf, conserver ensemble `reports/latex_v2/`, `reports/latex/` et `reports/templates/saad_template/`, puis sélectionner `reports/latex_v2/main.tex`, pdfLaTeX et Biber. Aucun transfert vers Overleaf n'est effectué par cette tâche. La V2 dépend intentionnellement des fichiers partagés pour garantir le contenu unique.

## Skill

Le skill personnel `ensam-engineering-report` conserve son nom et propose deux choix explicites : **`ensam_rabat`** et **`saad_template`**. Le nouveau modèle est un modèle personnel, sans statut de certification institutionnelle. Ses assets réutilisables ne reprennent pas les champs ou résultats du projet ML2.

La V1, l'application et les modèles scientifiques restent inchangés. Les empreintes enregistrées dans `evidence/` permettent de contrôler cette conservation. Cette phase crée des commits locaux ; elle n'autorise pas automatiquement un nouveau push.
