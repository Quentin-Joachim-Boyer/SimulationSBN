# 2026-12-24 — Diffusion et énergie totale : la trajectoire change-t-elle ?

Branche `balayage` (depuis `division`). Écrit à 5 h 54, avant les séries.

## Demande de Quentin (5 h 53)

Essayer différentes valeurs du facteur de diffusion et de l'énergie totale : la trajectoire ou
la nature de ce qui évolue change-t-elle selon ces paramètres ?

## Plan

Monde de D50 (résultat 66 : énergie constante, seuil de division 50, hiver de 30 pas à
dépenses × 2, 32 × 32, réflexes, connexions 0,03). Grille de 3 × 3 :
- diffusion d = 0,02, 0,1 (D50), 0,5 ;
- énergie totale 5 500, 11 000 (D50), 22 000 (la moitié, le double).

24 populations par régime (saisons, sans saisons), **100 ans fixes** pour toutes les séries
(pas d'arrêt à la convergence : les trajectoires se comparent sur la même durée). La case
(d = 0,1 ; 11 000) refait D50 sur 100 ans au lieu de 90 (mêmes graines : les 90 premières années
sont identiques). Mesures sur la seconde moitié et trajectoires année par année : effectif,
divisions par agent et par an, énergie sur les cases, avancer été / hiver (et l'écart avec sans
saisons), virages, arc h → avancer (génotype et fantôme), écoute de h et de e, nœuds allumés,
somme des |w| (génotype − fantôme), nombre de populations dont l'écart d'avancer été − hiver
dépasse 10 points.

**Changement avant tout résultat (5 h 56)** : la série à 5 500 ne démarre pas, 300 agents à 25
demandant déjà 7 500. La population de départ suit donc l'énergie totale, pour que les agents
portent au départ la même part de l'énergie que dans D50 (68 %) : **150, 300 et 600 agents**
pour 5 500, 11 000 et 22 000 (option `run.py --population`). Seul le départ change.

## Ce que j'attends (raisonnement)

- **Énergie totale** : à l'équilibre, le niveau de nourriture des cases se règle sur ce qu'il
  faut aux agents pour ne pas perdre d'énergie (de l'ordre de leur dépense par pas) ; l'énergie
  en plus va surtout dans de nouveaux agents. Donc : **l'effectif suit l'énergie totale**
  (environ 260 agents à 11 000 ; à 5 500, très peu, peut-être des extinctions ; à 22 000, plus du
  double), **la conduite change peu**. La dérive est plus forte à 5 500 (populations petites).
- **Diffusion** : faible (0,02), un agent immobile reprend presque toute sa dépense et ses
  voisines lui apportent peu ; la zone vidée autour de lui est petite et lente à se former :
  **moins de raison de bouger, moins de divisions** (proche du « retour exact », où l'immobilité
  est gratuite). Forte (0,5), le monde se mélange vite, un immobile perd la moitié de son dépôt à
  chaque pas : **plus de mouvement, plus de divisions, conduite saisonnière plus nette** (à
  d = 0,5, l'essai à la main donnait la victoire de X, vagabond l'été et immobile l'hiver, en
  30 ans au lieu de plus de 60).

## Hypothèses

1. L'effectif de fin d'été croît avec l'énergie totale, à peu près linéairement, et ne dépend
   presque pas de la diffusion.
2. À énergie égale, avancer (été) et les divisions par agent et par an croissent avec la
   diffusion.
3. L'écart d'avancer été − hiver (saisons moins sans saisons) croît avec la diffusion ; il
   dépend peu de l'énergie totale.
4. À 5 500, au moins une extinction sur 24 avec l'hiver.

Réfutation : une tendance inverse ou nulle là où j'en annonce une (comparaisons par permutation
entre les séries, au seuil de 0,01 pour une tendance).
