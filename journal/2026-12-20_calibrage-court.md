# 2026-12-20 — Une seule source ? Des simulations plus courtes ?

Branche `calibrage-court` (depuis `sources-diffusion`).

## Questions de Quentin (20 décembre, 12 h 34)

1. Une seule source, plus grosse, ne suffirait-elle pas (et ne rendrait-elle pas l'analyse plus
   précise) ?
2. Peut-on recalibrer des paramètres (durées, seuil de division, taux de mutation, économie de
   l'énergie) pour observer toujours de l'évolution, mais dans des simulations plus courtes ?
   Ensuite : l'hiver sur les sources.

## Ce que disent les données existantes (résultat 44, régime sans saisons, moteurs relatifs)

Temps de premier passage sur la moyenne des 24 populations (`convergence.passage`),
générations comptées avec la génération moyenne des agents (6,5 par an sans saisons ; 0,6 au
neutre) :

| mesure | départ → plateau | T50 | T90 | dernier − 3e quart |
|---|---|---|---|---|
| persistance | 0,55 → 0,16 | 2 ans (21 gén.) | 3 ans (28 gén.) | +0,025 (p = 0,04) |
| distance aux sources | 3,20 → 2,74 | 2 ans | 4 ans (35 gén.) | stable |
| cycles visibles | 25 → 85 % | 8 ans (62 gén.) | 31 ans (210 gén.) | **+2,8 pts (p = 0,01)** |
| virages après échec − après repas | −8 → 38 pts | 11 ans (81 gén.) | 34 ans (228 gén.) | **+3,7 pts (p = 0,002)** |
| avance après échec − après repas | −11 → 37 pts | 7 ans (55 gén.) | 33 ans (222 gén.) | **+3,4 pts (p = 0,001)** |
| effectif en fin d'été | 210 → 232 | 20 ans | 39 ans | **+4,4 (p < 0,001)** |

**Les traits qui nous intéressent ne sont pas convergés à 62 ans** : on ne peut pas raccourcir
sans accélérer l'évolution. Avec les directions absolues, tout converge en moins de 12 ans
(rien de lent ne s'y construit).

Coût du calcul : par pas, il croît avec le nombre d'agents. Effectifs moyens : saisons environ
270, sans saisons 232, **neutre environ 800** (l'apport du neutre va à des agents tirés au sort,
sans coût de déplacement). Le neutre fait donc plus de la moitié du calcul.

## Protocole

Script `experiments/sources/vitesse.py` : régime sans saisons seul, monde à sources du
résultat 44, moteurs relatifs, **12 populations, 20 ans** (6 500 pas), mêmes graines que le
résultat 44 (la variante de référence doit redonner exactement ses 12 premières populations :
contrôle). Par variante : temps de calcul, générations à 10 et 20 ans, moyennes à 10 et 20
ans (années 9-10 et 19-20) de la dépendance des virages, des cycles visibles, de la
persistance, de la distance aux sources, de l'effectif, et première année où la moyenne
lissée sur 3 ans atteint 90 % du chemin vers le plateau de référence (moyenne de la seconde
moitié du résultat 44 : virages 38 points, cycles 85 %).

Variantes :
- **V0** référence (division 100, mutation 1/96 par poids) ;
- **V1** division à 50 ;
- **V2** mutation × 2 ; **V3** mutation × 4 ;
- **V4** division à 50 et mutation × 2 ;
- **S1** une seule source de rayon 8 (201 cases, autant que 4 × 49), apport 400 ;
- **S2** une seule source de rayon 5 (81 cases), apport 400.

## Hypothèses (écrites avant)

1. **Contrôle** : V0 redonne exactement les 12 premières populations du résultat 44.
2. **Division à 50** : au moins 1,6 fois plus de générations par pas que V0.
3. **Mutation × 2** : la dépendance des virages et les cycles montent plus vite en années (90 %
   du chemin au moins 1,5 fois plus tôt), sans plateau plus bas ; **× 4** : encore plus vite au
   début, mais peut-être un plateau plus bas (charge de mutations).
4. **V4** est la plus rapide ; critère retenu : atteindre 90 % du plateau de référence pour la
   dépendance des virages et les cycles en 20 ans ou moins, avec un effectif d'au moins 150.
5. **Une seule grande source (S1)** : viable, mais **moins de virages organisés** qu'avec
   quatre sources (dépendance des virages plus basse à 20 ans) : l'intérieur d'un grand disque
   reçoit partout la même chose, comme le monde uniforme où les virages disparaissaient ; seul
   le bord demande de tourner. S2 (plus petite) : plus de bord, mais moins d'agents.
6. **Précision** : quatre sources identiques et symétriques donnent quatre fois plus d'agents
   par bande de distance qu'une seule ; une seule source donne seulement des distances plus
   longues (jusqu'à 22,6 cases contre 11,3).

## Variante ajoutée en cours de route (écrite avant de la lancer, après V0 à S1)

Après les premiers résultats (division à 50 environ deux fois plus rapide ; mutation × 2 sans
effet, × 4 nuisible ; une seule source de rayon 8 la plus rapide), une variante de plus :
- **S1V1** : une seule source de rayon 8 et division à 50.

Hypothèse : S1V1 est la plus rapide, 90 % du plateau pour les virages et les cycles en 6 ans
ou moins, avec au moins 150 agents.

## Résultat (20 décembre, 12 h 40 à 12 h 55)

12 populations, 20 ans, régime sans saisons, moteurs relatifs ; moyennes des années 9-10 et
19-20 ; « 90 % » : première année où la moyenne lissée atteint 90 % du chemin vers le plateau
du résultat 44 (virages 38 points, cycles 85 %). Temps de calcul : 39 à 49 s par variante.

| variante | générations à 10 / 20 ans | virages après échec − après repas, 10 / 20 ans | 90 % | cycles visibles, 10 / 20 ans | 90 % | effectif | distance (hasard) |
|---|---|---|---|---|---|---|---|
| V0 référence | 76 / 140 | 15 / 30 pts | — | 66 / 75 % | — | 216 / 222 | 2,74 (6,14) |
| V1 division 50 | 178 / 348 | 23 / 39 pts | 16 ans | 78 / 83 % | 13 ans | 220 / 227 | 2,75 |
| V2 mutation × 2 | 75 / 142 | 13 / 27 pts | — | 62 / 73 % | — | 221 / 232 | 2,75 |
| V3 mutation × 4 | 82 / 162 | −5 / −6 pts | — | 35 / 30 % | — | 217 / 216 | 2,84 |
| V4 division 50, mutation × 2 | 181 / 358 | 16 / 18 pts | — | 66 / 73 % | — | 226 / 229 | 2,77 |
| S1 une source, rayon 8 | 75 / 136 | **36 / 40 pts** | **9 ans** | **88 / 92 %** | **6 ans** | 218 / 227 | 5,37 (12,25) |
| S2 une source, rayon 5 | 71 / 127 | 32 / 27 pts | — | 72 / 72 % | — | 189 / 193 | 3,42 (12,25) |
| S1V1 une source r8, division 50 | 181 / 351 | 34 / 39 pts | 10 ans | **90 / 91 %** | **3 ans** | 224 / 229 | 5,37 |

**Hypothèses** :
1. **Contrôle : confirmée** (V0 redonne exactement les 12 premières populations du résultat
   44 sur 20 ans).
2. **Division à 50 : confirmée** (2,3 à 2,5 fois plus de générations par pas) ; V1 remplit le
   critère (virages à 16 ans, cycles à 13 ans, 227 agents).
3. **Mutation × 2 plus rapide : réfutée** (pas plus vite) ; **× 4 : plateau plus bas,
   confirmé** et bien pire : le trait ne se forme pas (cycles au niveau du hasard). L'évolution
   n'est pas limitée par l'apport de mutations.
4. **V4 la plus rapide : réfutée** (plus lente que V1 : doubler la mutation nuit quand les
   générations sont déjà deux fois plus nombreuses).
5. **Une seule grande source, moins de virages organisés : réfutée.** C'est la plus rapide
   pour les virages (90 % en 9 ans) et elle atteint le même plateau ; les agents restent dans
   le disque (distance 5,4 pour un disque de rayon 8, contre 12,25 au hasard). Explication
   après coup, non testée : avec quatre sources, la population est coupée en quatre groupes
   d'environ 55 agents, où la dérive pèse plus et où une bonne mutation ne se répand que dans
   son groupe ; une seule source fait une seule population bien mélangée.
6. **Précision** : l'argument géométrique tient (quatre sources symétriques donnent quatre
   fois plus d'agents par bande de distance), mais la rapidité de S1 l'emporte.
7. **S1V1 en 6 ans ou moins : confirmée pour les cycles (3 ans), réfutée pour les virages
   (10 ans, comme S1 seule).**

Réserves : une graine, 12 populations, et l'année des 90 % est lue sur la courbe moyenne sans
intervalle.

**Lecture.** Le temps de calcul par pas ne change presque pas entre variantes ; ce qui change,
c'est le nombre d'années nécessaires. Avec une seule source de rayon 8, 20 ans (6 500 pas)
suffisent là où il en fallait plus de 62. La division à 50 accélère encore les cycles, mais
elle diminue les réserves d'énergie des agents, ce qui comptera quand l'hiver reviendra.
Économies possibles en plus : ne faire tourner que le régime étudié, et un neutre réduit
(il coûte plus que les autres régimes réunis).
