# 2026-12-20 — Sources fixes et nourriture qui diffuse

Branche `sources-diffusion` (depuis `moteurs-relatifs`).

## Décision de Quentin (20 décembre, 11 h 19 et 11 h 25)

Modifier d'abord la répartition de la nourriture, pour donner un intérêt au changement de
direction : **une ou plusieurs sources fixes, et une nourriture qui diffuse** ; peut-être
un déchet qui diffuse aussi. **Contrôle avec les directions absolues** dans le même monde.

## Règle

Options de `Monde` (nulles par défaut : les simulations précédentes ne changent pas,
empreintes testées) :

- `sources` (1, 4, 9… en grille régulière sur le tore) et `rayon_source` : l'apport d'été
  n'arrive que sur les cases à distance au plus `rayon_source` du centre d'une source.
- `diffusion` (option déjà présente) : chaque unité de nourriture passe sur une case voisine
  avec cette probabilité, sans dépasser le plafond de la case d'arrivée.
- `pourriture` (déjà présente) : chaque unité disparaît avec cette probabilité à chaque pas.
  Sans perte en chemin, la diffusion finirait par remplir tout le monde : c'est la pourriture
  qui donne un gradient de longueur finie.
- `diffusion_dechet` : le déchet diffuse de même, sans plafond ; le total ne change pas.

Le neutre reste le nul de la dérive, inchangé (apport hors des cases).

## Paysage de nourriture sans agents (exploration, avant tout choix)

Nourriture moyenne par case après 600 pas, plafond 5, apport 800, rayon 2, par distance au
centre de la source la plus proche ([0, 2) [2, 4) [4, 6) [6, 8) [8, 11)) :

| sources | diffusion | pourriture | profil |
|---|---|---|---|
| 1 | 0,5 | 0,03 | 5,0 ; 2,9 ; 1,0 ; 0,3 ; 0,1 |
| 4 | 0,2 | 0,03 | 5,0 ; 2,4 ; 0,4 ; 0,1 ; 0,0 |
| 4 | 0,5 | 0,01 | 5,0 ; 3,4 ; 2,0 ; 1,3 ; 0,9 |
| **4** | **0,5** | **0,03** | **5,0 ; 3,0 ; 1,0 ; 0,3 ; 0,2** |
| 4 | 0,5 | 0,10 | 5,0 ; 2,0 ; 0,2 ; 0,1 ; 0,0 |
| 4 | 1,0 | 0,03 | 5,0 ; 3,2 ; 1,3 ; 0,7 ; 0,4 |

Choix de départ : **4 sources de rayon 2 (52 cases), diffusion 0,5, pourriture 0,03, apport
800** : un halo d'environ 6 cases autour de chaque source, du vide entre les sources (la
case la plus éloignée est à 11,3 cases d'une source). Avec cet apport, les disques des
sources sont pleins à chaque pas de l'été. Distance moyenne à la source la plus proche d'une
case tirée au hasard : 6,1 (calculée sur la grille).

Reste du monde : la rampe lente (été 300, hiver de 20 pas puis +1 par an jusqu'à 25, hiver
vide, division 100, impulsion), k = 3, 3 nœuds, B = 2, arcs de perception, mutation par poids
1/96 ; trois régimes (saisons, sans saisons, neutre), 24 populations de 300 agents, 62 ans.

## Calibrage (critères écrits avant les simulations courtes)

Simulations courtes de 2 600 pas, moteurs relatifs et directions absolues, sans diffusion
du déchet. Le monde est gardé si, pour les deux moteurs : au plus 6 extinctions sur 24 dans
le régime saisons, et en fin d'été les agents sont plus près des sources qu'au hasard
(distance moyenne < 6,1). Sinon, rayon 3 puis nouvel essai court.

Diffusion du déchet : chaque unité mangée laisse une unité de déchet sur sa case ; sur une
source très fréquentée, le déchet peut rendre l'empoisonnement presque certain. Règle écrite
avant : si, dans l'essai court, les agents ne sont pas plus près des sources qu'au hasard,
on refait l'essai avec la diffusion du déchet (0,5). Sinon, les simulations complètes se
font sans diffusion du déchet (un changement à la fois), et un essai court avec diffusion
du déchet est montré à Quentin, qui décidera.

## Hypothèses (écrites avant toute simulation avec agents)

Comparaisons : moteurs relatifs dans le monde à sources contre les mêmes moteurs dans le
monde uniforme (résultat 42), directions absolues dans le monde à sources contre le monde
uniforme (résultat 40), et les deux moteurs entre eux dans le monde à sources ; neutre pour
la dérive. Seconde moitié, tests de permutation ; Fisher pour les extinctions.

1. **Les agents se regroupent près des sources**, avec les deux moteurs : distance moyenne en
   fin d'été nettement sous 6,1.
2. **Les virages reviennent** avec les moteurs relatifs : part des pas d'été avec un virage
   au-dessus de 3 % (1 % dans le monde uniforme, p < 0,05).
3. **Signature de recherche restreinte** (moteurs relatifs, été) : plus de virages juste
   après la fin d'une suite de repas (1 à 2 pas sans stimulus) qu'après une longue disette
   (5 pas et plus), d'au moins 5 points, dans au moins la moitié des populations.
4. **Persistance plus basse** que dans le monde uniforme avec les moteurs relatifs (0,99 au
   résultat 42 ; p < 0,05).
5. **La stratégie aveugle est pénalisée** : marcher droit sans tenir compte du stimulus fait
   sortir des halos. Moins de populations aveugles qu'au résultat 42 (repas rythmés plus
   fréquents en hiver, arcs de perception non éliminés).
6. **Sans prédiction** : moteurs relatifs contre directions absolues dans le monde à sources
   (survie, effectifs, distance aux sources).

## Résultat du calibrage : négatif (20 décembre, 11 h 40 à 12 h 05)

**Le monde choisi n'est pas viable.** Essais courts de 2 600 pas, 24 populations : 24
extinctions sur 24 dans le régime saisons avec les deux moteurs, et aussi sans saisons (24
et 23). Le critère n'est pas rempli. La règle prévue (rayon 3) a été essayée en diagnostic :
elle ne suffit pas non plus.

**Diagnostic** (population suivie pas à pas, régime sans saisons) : la population tombe de
300 à environ 80 agents en 50 pas, avec ou sans poison. Les agents de départ, dispersés au
hasard avec des cerveaux au hasard, meurent de faim avant d'atteindre une source : la
nourriture de départ pourrit, et rien n'arrive hors des sources. Les quelques survivants se
heurtent ensuite au poison : tous mangent sur la même petite surface, et sans diffusion le
déchet y monte jusqu'à 100 unités par case (empoisonnement presque certain). Avec la
diffusion du déchet (0,5), il reste vers 1 unité par case, mais les sources ne font vivre
qu'une dizaine d'agents (30 à 38 en partant des génotypes évolués du résultat 42). Ordre de
grandeur : N agents qui mangent sur une surface A ajoutent N unités de déchet par pas, qui
disparaissent à 5 % par pas, d'où environ 20 N / A unités par case et un empoisonnement
proche de N / A ; la capacité est fixée par la surface où l'on mange, pas par la nourriture.

**Essais** (`experiments/sources/calibrage.py`, 4 populations, moteurs relatifs ; effectifs
aux pas 50, 300, 600, 900 et 1 200 ; distance moyenne aux sources à la fin, 6,1 au hasard) :

| variante (sans saisons sauf mention) | effectifs (populations 0 à 3) | distance |
|---|---|---|
| 4 sources r2 | 80, puis 0 dans les quatre | — |
| 4 sources r2, déchet 0,5 | 6 à 10 | 1,1 à 1,8 |
| 4 sources r3 | 0 à 26 | 5,0 à 7,3 |
| fond 50 % (la moitié de l'apport partout) | 218 à 306 | 5,8 à 6,2 |
| fond 50 %, déchet 0,5 | 220 à 329 | 6,0 à 6,1 |
| fond 25 %, déchet 0,5 | 157 à 214 | 5,6 à 5,9 |
| fondateurs du résultat 42, déchet 0,5 | 30 à 38 | 2,0 à 2,9 |
| 4 sources r4, déchet 0,5 | 24 à 123 | 3,1 à 4,4 |
| 4 sources r4 | 0 à 68 | 4,3 à 5,4 |
| 9 sources r2, déchet 0,5 (hasard 4,1) | 27 à 120 | 1,7 à 3,0 |
| 4 sources r3, déchet 0,5, tox 40 | 18 à 101 | 2,0 à 2,7 |
| 4 sources r2, déchet 0,5, tox 80 | 18 à 113 | 1,4 à 2,2 |
| 4 sources r4, déchet 0,5, tox 40 (2 600 pas) | 56 à 242 | 3,1 à 3,4 |
| la même, **avec saisons** (2 600 pas) | 191 ; 0 ; 14 ; 115 | 2,5 à 2,9 |

**Lecture.** Deux obstacles : un départ meurtrier (agents au hasard, nourriture seulement aux
sources) et une capacité limitée par le poison. Un fond d'apport réparti partout rend le
monde viable, mais les agents ne se rapprochent plus des sources : plus de gradient à
remonter. Des sources plus grandes, le déchet qui diffuse et un poison moins fort donnent un
monde viable sans hiver, où les agents vivent près des sources (distance 3,1 à 3,4 contre
6,1) ; avec l'hiver, il reste limite. **Les simulations complètes ne sont pas lancées** : la
suite touche au dessin du monde, et la décision revient à Quentin.

Code ajouté pendant le calibrage : `part_sources` (part de l'apport qui va aux sources, le
reste réparti partout ; 1 par défaut), testé.
