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
