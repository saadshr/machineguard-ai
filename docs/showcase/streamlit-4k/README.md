# Galerie Streamlit 4K

Les quatre mockups du README utilisent les captures réelles déjà vérifiées pour le rapport : Overview, résultats de prédiction, Model Performance et About Project. Les PNG sources restent dans `reports/latex/figures/streamlit/`, sans duplication ni modification.

- Sources : **3840 × 2160 px**, viewport 1920 × 1080, DPR 2.
- Compositions : **4480 × 2520 px**, cadre de navigateur marine et ombre externe.
- Échelle du contenu : **1:1**, sans agrandissement, déformation ou reconstruction générative.
- Provenance : [manifeste des captures](../../../reports/latex/evidence/screenshots.json), commit applicatif `d109d7a`, captures du 9 décembre 2026.
- Vérification : empreintes SHA-256, dimensions, comparaison exacte des pixels intérieurs avant/après cadrage ; inspection des quatre sources et mockups, détails natifs et aperçus à 360 px.

Le cadre est décoratif. Les images montrent un viewport de bureau et certaines pages continuent en dessous. L'aperçu réduit dans GitHub présente l'interface ; ouvrir l'original 4K pour lire les détails. Aucun nouvel entraînement ou test applicatif n'est nécessaire pour ces images dérivées.

## Reproduire

Avec Python et Pillow déjà disponibles, depuis la racine du dépôt :

```powershell
python docs/showcase/streamlit-4k/scripts/build.py .work/showcase-rebuild
```

Utiliser un dossier de sortie neuf. Le script refuse les écrasements, vérifie les sources contre le manifeste de capture et produit quatre PNG, leurs fiches JSON et `manifest.json`. Le helper local `scripts/frame.py` provient du skill personnel `high-resolution-showcase` ; il conserve les pixels intérieurs et n'effectue aucun appel réseau. Les images livrées sont dans `mockups/`.
