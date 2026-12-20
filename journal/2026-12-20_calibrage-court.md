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
