# 2026-12-20 — Une seule source, division à 50 : nouvelle référence, et premier hiver

Branche `source-unique` (depuis `calibrage-court`).

## Décision de Quentin (20 décembre, 12 h 49)

Une seule source et division à 50. Pour l'hiver, il faudra peut-être le raccourcir : on
verra.

## Protocole

Monde : **une source de rayon 8** (197 cases, au centre), apport d'été 400, tout manger,
diffusion 0,5, pourriture 0,03, déchet qui diffuse 0,5, poison inchangé, **division à 50** ;
k = 3, 3 nœuds, B = 2, arcs de perception, mutation par poids 1/96 ; hiver de la rampe lente
(20 pas la première année, +1 par an jusqu'à 25, hiver vide). **20 ans** (6 485 pas). Régimes
saisons et sans saisons : 24 populations ; neutre : 8 populations (`--rep-neutre 8`, il coûte
plus que les deux autres réunis). Moteurs relatifs, et directions absolues en contrôle.
Lecture des virages selon le temps sans repas (`rythme.py --years 20 --regime "sans
saisons"`). Pages : population 0, sans saisons et saisons.

Le régime sans saisons est la nouvelle référence ; le régime saisons est le premier essai de
l'hiver sur la source.

## Hypothèses (écrites avant)

1. **Sans saisons, moteurs relatifs** : le comportement du résultat 44 s'installe en 20 ans,
   comme à l'essai S1V1 : virages après échec − après repas au moins 30 points, cycles visibles
   au moins 80 %, persistance sous 0,4, agents dans le disque (distance moyenne sous 8 ; au
   hasard 12,25) ; aucune extinction.
2. **Avec l'hiver** : la division à 50 laisse aux agents 25 à 50 unités d'énergie, et un hiver
   de 25 pas en coûte au moins 25 (davantage avec les moteurs) : **plus de la moitié des
   populations s'éteignent**. Si c'est le cas, l'hiver est à raccourcir (remarque de
   Quentin).
3. **Moteurs relatifs contre directions absolues**, sans saisons : comme au résultat 44,
   effectif plus grand et agents plus près du centre avec les moteurs relatifs.
4. **Neutre** : mesures de génotype au niveau de la loi uniforme.

## Résultat (résultat 46 ; 20 décembre, 12 h 51 à 12 h 57)

Deux simulations de 2 minutes chacune (contre 12 pour la série précédente), puis
`rythme.py` et `experiments/attracteurs/compare_source_unique.py`.

**Extinctions** : sans saisons 0 sur 24 (moteurs relatifs) et 1 sur 24 (directions absolues) ;
**avec l'hiver, 24 sur 24 pour les deux moteurs**, dès la première ou la deuxième année : le
premier hiver (20 pas) fait passer environ 200 agents à 1.

**Sans saisons, seconde moitié (années 11 à 20)** : moteurs relatifs, directions absolues, p ;
neutre (8 populations) :

| mesure | relatifs | absolus | p | neutre |
|---|---|---|---|---|
| effectif en fin d'été | **226** | 112 | < 0,0001 | 798 |
| distance au centre (hasard 12,25) | 5,38 | 5,72 | 0,003 | — |
| persistance | 0,32 | 0,05 | 0,015 | 0,54 |
| avance après échec − après repas | 42 pts | 6 pts | < 0,0001 | −5 pts |
| virages (pas avec un virage) | 36 % | — | — | 38 % |
| virages après échec − après repas | **39 pts** | — | — | −7 pts |
| cycles visibles (loi 25,2) | **91 %** | 50 % | < 0,0001 | 26 % |
| générations à 20 ans | 272 | 151 | < 0,0001 | 39 |
| PTBN (loi 9,3) | 6,3 % | 4,1 % | 0,29 | 11,9 % |

Virages selon les pas depuis le dernier stimulus : après un repas 6 à 20 % ; au premier pas
sans stimulus 16 à 91 % (la plupart des populations au-dessus de 70 %) ; alternance de période
2 ensuite chez beaucoup ; critère (1-2 pas au-dessus de 5 pas et plus d'au moins 5 points) :
24 sur 24.

**Hypothèses** :
1. **Sans saisons, moteurs relatifs : confirmée** (virages 39 points, cycles 91 %,
   persistance 0,32, distance 5,4 contre 12,25 dans les 24 populations, aucune extinction).
2. **Hiver mortel avec la division à 50 : confirmée**, et au-delà (toutes les populations, dès
   le premier ou le deuxième hiver).
3. **Relatifs meilleurs que absolus : confirmée**, avec un écart plus grand qu'avec quatre
   sources (effectif double : 226 contre 112).
4. **Neutre proche de la loi** : cycles 26 % (loi 25) ; structure un peu au-dessus de la loi
   (PTBN 11,9 contre 9,3 ; 8 populations, écart-type 3), sans test formel.

## Essai : quelle longueur d'hiver ? (écrit avant)

Quentin l'avait prévu : l'hiver sera peut-être à raccourcir. Essai rapide pour l'aider à
choisir (`experiments/sources/hiver.py`) : régime saisons seul, moteurs relatifs, même monde,
12 populations, 20 ans ; hiver final W de 8, 10, 12 ou 15 pas, rampe de même forme
(W − 5 pas la première année, +1 par an). Mesures : extinctions, effectifs en fin d'été et
d'hiver, perte d'hiver, repas rythmés, cycles visibles, virages après échec − après repas
(années 11 à 20).

Hypothèses : (1) la perte croît avec W ; avec W = 8, au plus 2 extinctions sur 12 ; avec W = 15,
plus de la moitié ; (2) sans prédiction : repas rythmés en hiver, et maintien de la recherche
autour de la source l'été.

**Résultat de l'essai** (12 h 59 à 13 h 01) : même W = 8 est très dur.

| hiver final | extinctions / 12 | effectif été → hiver | perte | repas rythmés | cycles | virages (pts) |
|---|---|---|---|---|---|---|
| 8 pas | 5 | 251 → 30 | 88 % | 73 % | 86 % | 23 |
| 10 pas | 8 | 256 → 20 | 93 % | 61 % | 74 % | 21 |
| 12 pas | 11 | 239 → 13 | 95 % | 60 % | 84 % | 23 |
| 15 pas | 12 | — | — | — | — | — |

Hypothèse 1 : la perte croît bien avec W, mais **réfutée pour W = 8** (5 extinctions sur 12,
pas au plus 2). Explication probable, non mesurée : avec la division à 50, les réserves sont de
25 à 50 ; et l'hiver, les agents continuent d'essayer de manger sur la source, où le déchet
s'est accumulé : chaque empoisonnement coûte 4.

**Essai complémentaire** (écrit avant) : division à 100 avec un hiver de 25 (la rampe de
référence) et de 15 pas ; division à 50 avec un hiver de 6 pas. Hypothèse : avec la division à
100, l'hiver de 25 pas laisse vivre la plupart des populations (comme au résultat 44 : 6
extinctions sur 24 avec quatre sources) ; avec la division à 50 et 6 pas, au plus 2
extinctions sur 12.

**Résultat de l'essai complémentaire** (13 h 02 à 13 h 04) :

| division, hiver final | extinctions / 12 | effectif été → hiver | perte | repas rythmés | cycles | virages (pts) | persistance |
|---|---|---|---|---|---|---|---|
| 100, 25 pas | 8 | 174 → 15 | 74 % | 82 % | 89 % | 4 | 0,63 |
| **100, 15 pas** | **0** | 249 → 46 | 82 % | **79 %** | **94 %** | **25** | 0,56 |
| 50, 6 pas | 0 | 228 → 36 | 84 % | 27 % | 86 % | 29 | 0,42 |

Hypothèses : division à 100 et hiver de 25 pas viable pour la plupart : **réfutée** (8
extinctions sur 12 ; une seule source est plus dure que quatre pour l'hiver) ; division à 50 et
6 pas, au plus 2 extinctions : **confirmée** (0), mais un hiver aussi court ne fait presque plus
apparaître le rythme des repas.

**Lecture** : deux mondes viables avec l'hiver. Division à 100 et hiver de 15 pas : aucune
extinction, repas rythmés en hiver (79 %) et recherche autour de la source l'été (25 points) ;
évolution environ deux fois plus lente en générations par pas. Division à 50 et hiver de 6 pas :
aucune extinction, plus rapide, mais l'hiver ne sélectionne presque plus le rythme. Le choix
revient à Quentin.
