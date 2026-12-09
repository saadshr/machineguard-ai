# Audit V2 — saad_template

Contrôle du 9 décembre 2026. Résultat : compilation et vérifications réussies, PDF de **67 pages A4**. La V1 compte 70 pages ; la différence provient de la présentation.

## Conservation

- Les **122 fichiers** de la V1 enregistrés avant cette tâche sont identiques par SHA-256, y compris son PDF final.
- Les **12 entrées** de contenu sont importées directement depuis la V1, dans le même ordre : préliminaires, glossaire, huit chapitres et deux annexes.
- Les **41 figures**, tableaux générés, extraits de code et **18 références** utilisent les mêmes sources. Les 18 clés bibliographiques se retrouvent dans la sortie Biber.
- Les **70 fichiers** du dossier source ML2 inspecté et les **32 artefacts scientifiques protégés** sont inchangés.
- La couverture reprend les trois contributeurs confirmés et Pr Lasri. Aucun auteur, module ou résultat du projet ML2 n'est introduit.

Les empreintes et résultats sont disponibles dans `evidence/content_baseline.json`, `content_parity.json` et `pdf_checks.json`. La garantie porte sur les sources et les ressources partagées ; les fichiers PDF ne sont pas identiques puisque les polices, citations, renvois et sauts de page changent.

## Présentation et compilation

Le kit `reports/templates/saad_template/` applique le style du document fourni : classe `book` 12 pt, Latin Modern, marges de 2,5 cm, marine/or, logos UM5 et ENSAM, titres et couverture adaptés aux métadonnées MachineGuard. Une couche de compatibilité distincte fournit les chemins et macros nécessaires à la V1. Les citations utilisent le style auteur-année du modèle et la même base bibliographique.

La compilation a exécuté pdfLaTeX, Biber, puis deux passages pdfLaTeX. Le journal final ne contient ni débordement Overfull, ni caractère manquant, ni référence indéfinie, ni demande de nouveau passage. Biber émet un avertissement local de locale Windows et utilise la locale C ; la bibliographie et ses 18 entrées sont produites. Aucune configuration globale de MiKTeX n'a été modifiée.

Les 67 pages ont été rendues et inspectées sur huit planches. La couverture, la page des métriques, une capture applicative et la bibliographie ont également été inspectées à 2 200 pixels. Aucun chevauchement ou contenu coupé par la mise en page n'a été observé. Les captures applicatives conservent leurs limites de viewport d'origine.

## Skill personnel

Le skill `C:/Users/hp/.codex/skills/ensam-engineering-report` propose désormais `ensam_rabat` et `saad_template`. Ses 13 fichiers ajoutés ou modifiés ont été vérifiés après installation. Le validateur officiel de skill-creator a réussi sur la préparation et sur le skill installé. Le kit générique contient des métadonnées à compléter, sans données propres au projet ML2. Une sauvegarde locale de l'ancien skill est conservée dans `.work/skill-before-saad-template/` ; le manifeste d'installation est `evidence/skill_update.json`.

## Reproduction et limites

Depuis la racine, lancer `reports/latex_v2/compile.ps1`, puis `python reports/latex_v2/audit_v2.py` avec `pypdf` installé. L'audit des sources externes et du skill nécessite leur présence aux chemins locaux du manifeste. Une recompilation peut changer les octets du PDF à cause des métadonnées de génération.

Les passages décrivant la fabrication de la V1 (Times New Roman, XeLaTeX, classe `rapport.cls`) restent inchangés pour respecter la demande de contenu exact ; les instructions de compilation V2 sont dans son README. Le skill est installé localement et ne fait pas partie du dépôt Git : le kit réutilisable et le manifeste y sont conservés. Les résultats historiques et les réserves scientifiques ne sont pas recalculés. Aucun nouveau test applicatif ou entraînement n'est revendiqué pour cette tâche de présentation. Aucun push n'est effectué pour cette phase.
