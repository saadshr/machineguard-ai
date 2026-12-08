# Preuves de refonte — 8 décembre 2026

[Rapport technique](REDESIGN_REPORT.md) · [Tests](test-results.txt) · [16 états navigateur](browser-results.json) · [Intégrité scientifique](protected-artifacts.json)

Captures originales du navigateur, sans modification des données ou retouche de l'interface. Les pages défilent : chaque fichier représente un viewport. Les planches de revue utilisées pendant le développement restent dans le dossier temporaire ignoré `.work`.

## Comparaison de l'aperçu

Avant, 1440 × 1000 :

![Aperçu avant refonte](before/1.png)

Après, 1440 × 1000 :

![Aperçu après refonte](after/overview-desktop.png)

## Avant

- [Overview](before/1.png)
- [Prédiction](before/2.png)
- [Performance](before/3.png)
- [À propos](before/4.png)
- [Navigation ouverte en mobile](before/mobile.png)

## Après — ordinateur

- [Aperçu](after/overview-desktop.png)
- [Formulaire regroupé](after/prediction-form-desktop.png)
- [Résultats indépendants](after/prediction-results-desktop.png)
- [Comparaisons de performance](after/performance-desktop.png)
- [Matrice et erreurs](after/confusion-desktop.png)
- [ROC](after/roc-desktop.png)
- [Précision–rappel](after/pr-desktop.png)
- [Importance du Random Forest](after/importance-desktop.png)
- [Méthodologie](after/about-desktop.png)

## Après — tablette, mobile et reflow

- Tablette 768 × 1024 : [aperçu](after/overview-tablet.png), [prédiction](after/prediction-tablet.png), [performance](after/performance-tablet.png), [méthodologie](after/about-tablet.png).
- Mobile 390 × 844 : [aperçu](after/overview-mobile.png), [prédiction](after/prediction-mobile.png), [performance](after/performance-mobile.png), [méthodologie](after/about-mobile.png).
- Reflow 320 × 800 : [aperçu](after/overview-reflow.png), [prédiction](after/prediction-reflow.png), [performance](after/performance-reflow.png), [méthodologie](after/about-reflow.png).
- Détails mobiles : [courbes PR](after/pr-mobile.png), [importance](after/importance-mobile.png).

Les contrôles et limites d'accès clavier, de contraste, de lecteur d'écran et de validation scientifique sont décrits dans le rapport ; ces images ne constituent pas une certification.
