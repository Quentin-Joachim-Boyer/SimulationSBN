# 2026-12-20 — Afficher la convergence, et arrêter les simulations à la convergence

Branche `arret-convergence` (depuis `monde-simplifie`).

## Demande de Quentin (20 décembre, 15 h 37)

Afficher quelque part le taux de « convergence », et faire tourner les simulations jusqu'à un
certain seuil ou jusqu'à un certain temps.

## Règle

`run.py --arret` (options `--annees-max 100`, `--tranche 5`, `--fenetre 10`, `--seuil 0,02`) :
toutes les populations avancent par tranches de 5 ans, et reprennent exactement là où elles
s'étaient arrêtées (testé : une population simulée par tranches redonne exactement la même
chose que d'un seul tenant). Après chaque tranche, dès qu'il y a deux fenêtres de 10 ans, pour
chaque régime non neutre et chaque mesure suivie (`STOP_MEASURES` : virages après échec −
après repas, cycles visibles, repas rythmés, effectif en fin d'été) :

- écart, population par population, entre la moyenne des 10 dernières années et celle des 10
  d'avant ; moyenne et intervalle à 95 % (bootstrap sur les populations vivantes) ;
- tolérance : ± 2 points pour les parts, ± 5 % pour l'effectif ;
- **convergée** si tout l'intervalle tient dans la tolérance, ou si l'écart moyen y tient sans
  tendance nette (l'intervalle contient 0).

Arrêt quand toutes les mesures suivies ont convergé, ou à la durée maximale. Les vérifications
sont imprimées à chaque tranche et gardées dans `<nom>_convergence.csv`. La page affiche un
panneau « Convergence de l'expérience » : pour chaque mesure suivie, la courbe moyenne du régime
rejoué, la population rejouée, le neutre, les deux dernières fenêtres, et le verdict de la fin
(recalculé par `voir.py` sur les sorties, même pour une simulation de durée fixe), avec
l'historique des vérifications quand la simulation s'est arrêtée seule.

Changement décidé avant la série (15 h 42, après un premier affichage sur la simulation de 30
ans) : le premier critère (tout l'intervalle dans la tolérance) ne pouvait presque jamais être
rempli pour les virages organisés, très variables d'une fenêtre à l'autre dans une même
population (intervalle de −4 à +7 points pour une variation moyenne de +1,2) ; d'où la seconde
condition, « écart moyen petit et sans tendance nette ».

## Série (écrite avant)

Monde simplifié (résultat 48), moteurs relatifs, 24 populations (saisons et sans saisons),
neutre 8, `--arret --annees-max 80`.

Hypothèse : arrêt entre 35 et 60 ans ; la dernière mesure à converger est l'organisation des
virages sans saisons (encore +5 points au dernier quart à 30 ans, résultat 48).
