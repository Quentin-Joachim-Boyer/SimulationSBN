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
pour 5 500, 11 000 et 22 000 (option `run.py --depart`, d'abord nommée `--population`). Seul le départ change.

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

## Résultats (séries de 5 h 56 à 6 h 14 ; analyse jusqu'à 6 h 16)

`experiments/conserve/balayage.py` (résumé, tests, figure `out/balayage.png`). Régime saisons,
seconde moitié (années 50 à 99), populations vivantes :

| d | énergie | extinctions | fin d'été | énergie sur les cases | divisions / agent / an | générations à 100 ans | avancer été / hiver | écart été − hiver (sans saisons) | populations > 10 points | virages l'été | h → avancer, génotype − fantôme | h écouté l'été | Σ\|w\| − fantôme |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0,02 | 5 500 | 0 | 35 | 87 % | 0,06 | 15 | 23 / 11 % | +12,2 (−1,9) | 11 / 24 | 40 % | +0,00 | 36 % | +0,0 |
| 0,02 | 11 000 | 0 | 278 | 47 % | 0,10 | 44 | 20 / 11 % | +9,4 (−3,1) | 7 / 24 | 7 % | +0,09 | 30 % | −2,1 |
| 0,02 | 22 000 | 0 | 684 | 32 % | 0,10 | 49 | 13 / 9 % | +4,0 (−1,3) | 4 / 24 | 2 % | +0,04 | 18 % | −2,3 |
| 0,1 | 5 500 | **8** | 34 | 87 % | 0,10 | 32 | 35 / 14 % | +20,6 (−2,7) | 12 / 16 | 26 % | +0,10 | 54 % | −0,5 |
| 0,1 | 11 000 | 0 | 265 | 51 % | 0,15 | 53 | 34 / 20 % | +14,5 (−3,9) | 11 / 24 | 2 % | +0,24 | 32 % | −1,7 |
| 0,1 | 22 000 | 0 | 676 | 32 % | 0,19 | 66 | 21 / 19 % | +2,7 (−4,3) | 2 / 24 | 1 % | −0,06 | 11 % | −3,7 |
| 0,5 | 5 500 | **16** | 16 | 86 % | 0,18 | 39 | 37 / 7 % | +30,3 (−1,4) | 5 / 8 | 15 % | +0,17 | 67 % | −0,3 |
| 0,5 | 11 000 | 0 | 248 | 55 % | 0,22 | 64 | 48 / 31 % | +16,5 (−0,2) | 5 / 24 | 2 % | +0,06 | 20 % | −3,0 |
| 0,5 | 22 000 | 0 | 653 | 31 % | 0,28 | 77 | 34 / 33 % | +1,0 (−0,3) | 1 / 24 | 1 % | −0,00 | 4 % | −5,1 |

Tests (permutation sur les populations) :
- **diffusion**, d = 0,02 contre 0,5 à énergie égale : avancer l'été et divisions, p < 0,0001 aux
  trois énergies ; écart été − hiver, p < 0,0001 à 5 500, p = 0,38 à 11 000, p = 0,07 à 22 000 ;
- **énergie**, 5 500 contre 22 000 à diffusion égale : avancer l'été, écart et divisions,
  p ≤ 0,004 aux trois diffusions (écart, p = 0,02 à d = 0,02) ;
- écart saisons contre sans saisons : p ≤ 0,001 partout, sauf d = 0,5 à 11 000 (p = 0,026) et
  **d = 0,5 à 22 000 (p = 0,60 : aucune conduite saisonnière)**.

La case (0,1 ; 11 000) redonne D50 (écart 14,5 points sur 100 ans, 14,1 sur 90).

Hypothèses :
1. L'effectif suit l'énergie totale, presque sans dépendre de la diffusion : **en partie**. Il
   n'est pas proportionnel : les cases gardent un stock presque fixe (4,6 à 6,9 unités par case,
   87 % de l'énergie à 5 500, 32 % à 22 000), et c'est le reste qui fait les agents (environ 21
   unités par agent) : 35, 270 et 680 agents. La diffusion compte peu, sauf à 5 500 où d = 0,5
   divise l'effectif par deux.
2. Avancer l'été et les divisions croissent avec la diffusion : **confirmée** aux trois énergies.
3. L'écart d'avancer croît avec la diffusion et dépend peu de l'énergie : **réfutée pour
   l'énergie**, qui est le paramètre principal (à d = 0,1 : 21, 15 puis 3 points ; à d = 0,5 et
   22 000, plus rien) ; pour la diffusion, confirmée seulement à 5 500.
4. Au moins une extinction à 5 500 : **confirmée** à d = 0,1 (8) et 0,5 (16), **réfutée** à
   d = 0,02 (0).

**Lecture** :
- **La densité décide de la nature de ce qui évolue.** Peu d'agents (35 pour 1 024 cases) : les
  cases restent pleines, bouger l'été rapporte (cases neuves), l'hiver le rend trop cher, et la
  conduite saisonnière est forte (jusqu'à 30 points), h sert (écouté 54 à 67 %, arc h → avancer
  au-dessus du fantôme), et les virages restent fréquents (15 à 40 % des pas, sans qu'on sache
  s'ils servent ou si la sélection, faible à 35 agents, ne les purge pas). Beaucoup d'agents
  (680) : chaque case voisine vient d'être vidée par quelqu'un, bouger rapporte peu même l'été
  (avancer 13 à 34 %), il n'y a rien à couper l'hiver, et la conduite saisonnière disparaît ;
  l'élagage des poids est le plus fort (−5,1). La pluripotence fonctionnelle demande ici que la
  conduite d'été (chercher) ait de la valeur, ce que la densité lui retire.
- **La diffusion règle surtout l'activité** : plus elle est forte, plus on bouge et plus le
  renouvellement est rapide (0,06 à 0,28 division par agent et par an) ; elle renforce la
  conduite saisonnière là où la densité la permet, et la rend plus fragile au bas de l'énergie
  (extinctions à 5 500 : 0, 8, 16).
- **Trajectoires** : à 11 000, la conduite saisonnière est là dès le début à d = 0,02 et 0,1,
  mais n'apparaît qu'après une quinzaine d'années à d = 0,5 (les agents bougent d'abord presque
  tout le temps, 75 % des pas, puis apprennent à rester) ; plusieurs séries ne sont pas
  stabilisées à 100 ans (écart encore en hausse à d = 0,1, avancer l'été encore en baisse à
  22 000).
- **Le prix d'un monde clairsemé** : 35 agents, une dérive très forte et des extinctions dès
  que la diffusion monte.

## Pages de d = 0,5, énergie 11 000 (demande de Quentin, 6 h 23)

La série est **bimodale** (seconde moitié, régime saisons) : **4 populations (3, 7, 15, 23) ont
trouvé la conduite X complète** : avancer 97 à 98 % des pas l'été, 4 à 5 % l'hiver, h écouté à
99 à 100 % des pas d'été, arc h → avancer négatif chez 100 % des génotypes (fantôme 6 à 43 %) ;
deux autres (18, 21) ont un écart de 28 et 9 points ; les 18 autres ne changent pas de conduite
(écart médian des 24 : 0,1 point). La moyenne de 16,5 points vient donc presque toute de ces 4
populations. La population 0 est la moins saisonnière (avancer 5 % l'été, 19 % l'hiver ; h
jamais écouté). Page de travail : population 0 (règle) ; page de la population 7 en plus.

## Diffusion plus forte à 11 000 (demande de Quentin, 6 h 31 ; écrit avant, 6 h 32)

« Si on augmente encore la diffusion dans ce cas-là ? » Séries d = **0,7** et **0,9**, énergie
11 000, 300 agents au départ, seuil 50, 24 populations par régime, 100 ans (comme le
balayage). d = 1 est dégénéré (une case donnerait tout à ses voisines à chaque pas ; sur une
grille paire, l'énergie passerait d'un damier à l'autre). Mesure ajoutée, définie avant de voir
ces séries : **populations à conduite X complète** (seconde moitié : avancer ≥ 80 % des pas
l'été et ≤ 20 % l'hiver) ; à 11 000 : 0 (d = 0,02), 0 (0,1), 4 sur 24 (0,5).

Hypothèses (prolonger les tendances de 0,02 à 0,5) :
1. Avancer l'été et les divisions continuent de croître avec d (à 0,5 : 48 % et 0,22).
2. Plus de populations à conduite X complète qu'à 0,5 (au moins 6 sur 24 à d = 0,9).
3. L'effectif baisse un peu (278, 265, 248 de 0,02 à 0,5), sans extinction.

### Résultats (séries de 6 h 32 à 6 h 36)

Énergie 11 000, régime saisons, seconde moitié ; 0 extinction partout :

| d | fin d'été | divisions / agent / an | avancer été / hiver | écart été − hiver (sans saisons ; p) | conduite X complète | h écouté l'été | Σ\|w\| − fantôme |
|---|---|---|---|---|---|---|---|
| 0,02 | 278 | 0,10 | 20 / 11 % | +9,4 (−3,1 ; < 0,0001) | 0 / 24 | 30 % | −2,1 |
| 0,1 | 265 | 0,15 | 34 / 20 % | +14,5 (−3,9 ; < 0,0001) | 0 / 24 | 32 % | −1,7 |
| 0,5 | 248 | 0,22 | 48 / 31 % | +16,5 (−0,2 ; 0,02) | 4 / 24 | 20 % | −3,0 |
| **0,7** | 251 | 0,22 | 36 / 28 % | +7,8 (+0,2 ; 0,12) | 1 / 24 | 12 % | −4,6 |
| **0,9** | 245 | 0,28 | 47 / 32 % | +15,2 (−0,6 ; 0,015) | 2 / 24 | 19 % | −5,1 |

0,5 contre 0,9 : avancer l'été p = 0,93, écart p = 0,89, divisions p = 0,004. Écarts par
population : à 0,7, quatre populations de 39 à 93 points, les autres de −10 à +9 ; à 0,9, six
de 30 à 93 points (dont deux à conduite X complète, 11 et 14), les autres de −9 à +5.

Hypothèses :
1. Avancer l'été et les divisions continuent de croître : **réfutée** pour avancer (plateau
   au-delà de 0,5) ; divisions seulement à 0,9 (0,28 contre 0,22).
2. Plus de populations à conduite X qu'à 0,5 : **réfutée** (1 et 2 contre 4).
3. Effectif en baisse, sans extinction : effectif **stable** (245 à 251), aucune extinction.

**Lecture** : au-delà de 0,5, la diffusion ne change presque plus rien (le monde est déjà
presque mélangé d'un pas à l'autre) ; seuls l'élagage des poids et un peu le renouvellement
continuent de monter. La conduite X reste l'affaire de quelques populations (1 à 4 sur 24) :
c'est la trajectoire de chaque population qui décide, pas la diffusion.
