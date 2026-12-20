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

## Résultat du calibrage : négatif (20 décembre, 11 h 30 à 11 h 36)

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

## Tout manger (proposition de Quentin, 20 décembre, 11 h 41)

Règle (`Monde(tout_manger=True)`) : un agent qui mange prend toute la nourriture de sa case
(jusqu'à 5 unités, soit 20 d'énergie), partagée à parts égales entre ceux qui y mangent au
même pas ; le reste de la division (en énergie) va au hasard ; chaque unité mangée laisse une
unité de déchet. Sans effet dans le neutre. Testé (partage, reste, conservation de
l'énergie) ; empreintes des anciennes configurations inchangées.

Attentes, écrites avant les essais courts : (1) le monde à sources devient viable avec 4
sources de rayon 2 : un repas sur une source pleine rapporte 20 au lieu de 4, et les
survivants du départ se multiplient vite ; (2) le gradient compte enfin en énergie : une case
du halo à 1 unité rapporte 4, une case de la source 20 ; (3) le déchet monte plus vite aux
sources (5 unités par repas), mais un empoisonnement (−4) pèse peu face à un repas de 20 ;
(4) dans le monde uniforme, les populations deviennent bien plus grandes (l'apport, et non
plus la vitesse de manger, limite la population), donc les simulations plus lentes.

**Essais avec « tout manger »** (11 h 45 à 11 h 55 ; 4 populations, moteurs relatifs ;
`calibrage.py`, puis `essai(..., detail=True)` pour l'activité des 300 derniers pas après un
repas) :

| variante | régime | effectifs | distance | avance / virage après un repas |
|---|---|---|---|---|
| r2, apport 800 | sans saisons | 123 à 167 | 1,3 à 1,6 | 1 à 65 % / 2 à 68 % |
| r2, apport 800, déchet 0,5 | sans saisons | 113 à 157 | 1,4 | — |
| r2, apport 800 | saisons (2 600 pas) | 218 ; 0 ; 0 ; 0 | 1,6 | — |
| r2, apport 800, déchet 0,5 | saisons (2 600 pas) | 10 ; 5 ; 5 ; 0 | 1,0 à 2,0 | — |
| r4, apport 200 | sans saisons | 119 à 146 | 3,0 à 4,4 | 95 à 98 % / 10 à 45 % |
| r4, apport 200, déchet 0,5 | sans saisons | 122 à 141 | 2,6 à 2,9 | 57 à 80 % / 56 à 77 % |
| r4, apport 400, déchet 0,5 | sans saisons | 190 à 208 | 2,7 à 2,8 | 47 à 89 % / 55 à 91 % |

Lecture : attente (1) confirmée sans hiver, pas avec l'hiver. Mais avec un apport de 800 sur
52 cases, chaque case de source se remplit à chaque pas : un agent peut rester assis sur une
source et toucher 20 par repas, sans bouger ni tourner (avance de 1 % dans trois populations
sur quatre). Avec des sources plus grandes et un apport d'environ une à deux unités par case
de source et par pas (rayon 4, apport 200 ou 400), une case vidée met du temps à se
remplir : les agents bougent et tournent beaucoup, restent près des sources, et le poison
n'a pas besoin d'être affaibli. Simulations complètes non lancées : choix de Quentin sur
l'hiver attendu.

## Série complète sans hiver (accord de Quentin, 11 h 49)

**Configuration** (choisie après les essais, approuvée par Quentin) : 4 sources de rayon 4
(196 cases), apport d'été 400 (environ 2 unités par case de source et par pas), « tout
manger », diffusion de la nourriture 0,5, pourriture 0,03, diffusion du déchet 0,5, poison
inchangé (tox 20) ; reste de la rampe lente inchangé. Deux simulations : moteurs relatifs et
directions absolues (contrôle), 24 populations, 62 ans, mêmes graines. **Régime d'intérêt :
sans saisons.** Le régime saisons (hiver vide) tourne aussi, à titre d'information ; le neutre
reste le nul de la dérive. Rythme et virages selon le temps sans repas : `rythme.py --regime
"sans saisons"`. Page : régime sans saisons, population 0.

**Hypothèses** (remplacent celles écrites plus haut pour le monde à 4 sources de rayon 2 ; écrites
avant les simulations complètes). Comparaisons dans le régime sans saisons, seconde moitié ;
monde uniforme = régime sans saisons des résultats 42 (moteurs relatifs) et 40 (directions
absolues).

1. **Regroupement près des sources**, avec les deux moteurs : distance moyenne en fin d'été
   sous 6,1 (la valeur au hasard) dans chaque population vivante.
2. **Les virages restent** avec les moteurs relatifs : part des pas avec un virage au-dessus
   de 3 %, contre 0,3 % dans le monde uniforme sans saisons (p < 0,05).
3. **Signature de recherche restreinte** (moteurs relatifs) : plus de virages 1 à 2 pas après
   le dernier stimulus qu'à 5 pas et plus, d'au moins 5 points, dans au moins la moitié des
   populations.
4. **Persistance plus basse** que dans le monde uniforme sans saisons avec les moteurs
   relatifs (0,99 au résultat 42 ; p < 0,05).
5. **Extinctions** : au plus 2 sur 24 sans saisons, avec chaque moteur ; dans le régime
   saisons, plus de la moitié des populations s'éteignent (d'après les essais).
6. **Sans prédiction** : moteurs relatifs contre directions absolues dans ce monde (effectif,
   distance aux sources, persistance) ; structure des cerveaux.

## Résultat de la série sans hiver (résultat 44)

Exécution : 20 décembre, 11 h 50 à 12 h 14 (`run.py`, moteurs relatifs puis directions
absolues), puis `rythme.py --regime "sans saisons"` et
`experiments/attracteurs/compare_sources.py`. Pages : population 0 du régime sans saisons,
effectif final vérifié (245 avec les moteurs relatifs, 212 avec les directions absolues).

**Extinctions** : 0 sur 24 sans saisons avec les deux moteurs. Avec l'hiver (régime saisons, à
titre d'information) : 6 sur 24 (moteurs relatifs) et 5 sur 24 (directions absolues) ; pertes
d'hiver 89 et 81 % ; repas rythmés 84 et 80 %.

**Régime sans saisons, seconde moitié** (sources et moteurs relatifs ; sources et directions
absolues ; monde uniforme et moteurs relatifs, résultat 42 ; monde uniforme et directions
absolues, résultat 40) :

| mesure | sources, relatifs | sources, absolus | uniforme, relatifs | uniforme, absolus |
|---|---|---|---|---|
| effectif en fin d'été | 232 | 210 | 351 | 329 |
| distance aux sources (hasard 6,14) | **2,74** | **3,08** | — | — |
| avance (bouger) | 36 % | 17 % | 41 % | 48 % |
| persistance | **0,16** | 0,76 | 0,99 | 0,41 |
| dépendance (avance après échec − après repas) | 37 pts | 12 pts | 73 pts | 63 pts |
| virages (pas avec un virage) | **39 %** | — | 0,35 % | — |
| virages après échec − après repas | **38 pts** | — | 0,5 pt | — |
| cycles visibles | **85 %** | 34 % | 33 % | 88 % |
| PTBN (`controle_cerveau`, loi 9,3) | 9,3 % | 6,8 % | 6,7 % | 2,8 % |

Toutes les différences sources contre uniforme et relatifs contre absolus des lignes
ci-dessus sont à p < 0,005, sauf le PTBN (relatifs : p = 0,20 ; absolus : p = 0,016). Virages
contre neutre : 39 contre 36 % (p = 0,057). Chiralité : aucune préférence d'ensemble
(moyenne 0, écart-type 39 points entre populations).

**Virages selon les pas depuis le dernier stimulus** (moteurs relatifs ; part des pas avec un
virage, %) : juste après un repas, 5 à 26 % ; au 1er pas sans stimulus, 46 à 90 % ; ensuite une
alternance de période 2 (virage et avance un pas, rien le suivant), dont l'amplitude baisse
lentement après une dizaine de pas. Critère écrit avant (1-2 pas au-dessus de 5 pas et plus,
d'au moins 5 points) : 24 populations sur 24.

**Attention** : `gain_ete` (4 × part des repas servis − 1 − 4 × part des empoisonnés) ne vaut
plus avec « tout manger », où un repas rapporte de 1 à 20 ; il n'est pas interprété.

**Hypothèses** :
1. **Regroupement près des sources : confirmée** (24 populations sur 24 avec chaque moteur ;
   2,74 et 3,08 contre 6,14).
2. **Les virages restent : confirmée** (39 % contre 0,35 % dans le monde uniforme,
   p < 0,0001). Ils reviennent au niveau du neutre (36 %), mais ils sont organisés : les
   agents tournent après un échec, presque jamais après un repas (38 points).
3. **Signature de recherche restreinte : confirmée au critère écrit** (24 sur 24), avec une
   réserve : le profil est surtout une alternance de période 2 après un échec, et la baisse
   lente au-delà de dix pas peut venir de la composition (les agents restés longtemps sans
   stimulus ne sont pas un échantillon au hasard ; la lecture sur cohorte fixe des repas ne
   montre aucune baisse).
4. **Persistance plus basse : confirmée** (0,16 contre 0,99).
5. **Extinctions** : sans saisons, **confirmée** (0 sur 24) ; avec l'hiver, **réfutée** :
   5 et 6 extinctions sur 24 seulement, pas plus de la moitié.
6. **Sans prédiction** : les moteurs relatifs font mieux que les directions absolues dans ce
   monde (effectif 232 contre 210, plus près des sources) ; avec les directions absolues, les
   agents vont au contraire plus droit que dans le monde uniforme (persistance 0,76 contre
   0,41) et ont peu de cycles. Structure : aucun enrichissement au-dessus du hasard ; le PTBN
   et les PC sont seulement moins appauvris que dans le monde uniforme avec les directions
   absolues.

**Lecture.** Le monde à sources donne un usage aux virages. Avec un cap dans le corps, la
conduite qui s'installe est : rester et manger tant que ça rapporte ; après un échec, tourner
et avancer un pas sur deux. L'agent tourne en rond autour de l'endroit où il a mangé
(persistance 0,16), ce qui le garde dans la source. Ce comportement passe par une dynamique
du cerveau (85 % de cycles visibles sans hiver, contre 33 % dans le monde uniforme) : pour la
première fois, des cycles sont sélectionnés sans saisons. Avec les directions absolues, rester
près des sources passe par une autre solution, moins efficace : peu bouger et aller droit.
