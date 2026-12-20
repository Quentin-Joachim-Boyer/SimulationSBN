# 2026-12-20 — Vitesse de convergence, et ce qu'un cerveau de 3 nœuds peut faire en hiver

Branche `convergence` (depuis `perception-arcs`). Aucune nouvelle simulation : deux analyses
des sorties existantes et un calcul exact.

## Questions de Quentin (20 décembre, 10 h 18)

1. Peut-on donner une mesure de la vitesse de « convergence » de la simulation ?
2. Remarque : avec 3 nœuds, il n'est pas sûr qu'on puisse atteindre des comportements
   vraiment meilleurs que ceux observés (alternance manger / se déplacer quand ça va mal,
   bouger et manger quand ça va bien). Le capteur mesure une variation d'énergie : si
   l'agent arrête d'agir quand ça va mal, son énergie ne peut plus monter (même s'il en perd
   moins), donc le stimulus ne revient jamais ; il est bloqué.

## Protocole 1 : vitesse de convergence

Données : les séries par année (62 années, une valeur par population à la fin de chaque
hiver) de quatre simulations de la rampe lente : référence (3 nœuds, ancienne règle), arcs
de perception (résultat 40), 4 nœuds et 5 nœuds (résultat 39). Seules les populations
vivantes à la fin entrent dans les courbes (sinon la moyenne change de composition).

Mesures suivies : deux mesures calculées exactement sur les génotypes, qui ne dépendent pas
de la durée de l'hiver (`cycle_visible`, `mange_oscille`), et deux mesures de résultat
(`perte_hiver`, `economie_hiver`). Les mesures de résultat sont confondues avec la rampe
pendant les 5 premières années (l'hiver passe de 20 à 25 pas).

Pour chaque simulation, régime et mesure :

- **Temps de relaxation τ** : ajustement de m(t) = P + (A − P) exp(−t / τ) sur la moyenne des
  populations, t en années ; intervalle de confiance par bootstrap sur les populations
  (1 000 tirages). T90 = τ ln 10 (temps pour faire 90 % du chemin), converti en
  générations avec la génération moyenne des agents à cette année.
- **Contrôle sans modèle** : T50, première année où la moyenne lissée sur 3 ans franchit
  la moitié du chemin entre l'année 1 et le plateau (moyenne de la seconde moitié).
- **Convergence atteinte ?** Tendance résiduelle sur la seconde moitié (années 32 à 62) :
  par population, corrélation de Spearman entre l'année et la mesure ; proportion de
  populations à p < 0,05 dans chaque sens (2,5 % attendus par sens sans tendance).
- **Modèle nul** : le même calcul sur le régime neutre, qui part de la loi uniforme et
  devrait y rester (pas de relaxation).

## Protocole 2 : stratégies d'hiver réalisables à 3 nœuds

Calcul exact, sans hasard. Énumération de tous les cerveaux de 3 nœuds de la version de
référence (9 poids entiers dans [−2, 2], soit 5^9 = 1 953 125 cerveaux), k = 3. Pour chaque
cerveau, les attracteurs de la face « stimulus absent » (l'hiver vide, et l'été sur une
case vide) et la suite des états lus par les moteurs (un tous les 3 pas internes). Pour
chaque attracteur autre que l'état nul, la plus petite fraction de pas où « ingérer » peut
être allumé (moteur à seuil sans biais, 3 poids dans [−2, 2], soit 125 lectures possibles),
avec au moins un repas par période : sans repas, l'énergie ne monte jamais et le stimulus
ne revient pas (c'est l'argument de Quentin, et le piège de l'état nul). Les moteurs de
direction peuvent rester éteints. Coût minimal d'un pas d'hiver : 1 (entretien) + cette
fraction. Comparaison au coût observé (1 + `manger_hiver` + au moins `bouger_hiver`, seconde
moitié).

Ce calcul donne une condition nécessaire, pas suffisante : il ne dit pas si une stratégie
d'hiver plus économe serait meilleure dans le monde, puisque le même régime sert l'été
quand la case de l'agent est vide.

## Hypothèses (écrites avant tout calcul)

1. **Convergence rapide** : dans le régime saisons de la référence, `cycle_visible` et
   `mange_oscille` font 90 % du chemin en moins de 10 années (T90 < 10 ans, moins d'un
   sixième de la simulation) ; la seconde moitié est un plateau.
2. **Pas de tendance résiduelle** : pour chaque mesure, au plus 10 % des populations ont une
   tendance significative dans un sens sur la seconde moitié.
3. **Modèle nul** : dans le neutre, `cycle_visible` reste près de la loi (environ 25 %) du
   début à la fin.
4. **Taille du cerveau** : sans prédiction ferme (plus de poids mutent par génération, mais
   les cycles utiles sont peut-être plus rares) ; descriptif.
5. **Arcs de perception** : convergence du même ordre que la référence (τ à un facteur 2
   près).
6. **Stratégies d'hiver** : des attracteurs avec un repas par période de 4 pas ou plus
   existent à 3 nœuds et k = 3 ; le coût d'hiver minimal est nettement inférieur au coût
   observé. Une période de 3 pas est impossible (un cycle de L pas internes se voit avec la
   période L / pgcd(L, 3), et L ≤ 7).
7. **Rareté** : ces cerveaux sont rares dans la loi (moins de 1 %).

## Résultat

Scripts : `experiments/convergence/convergence.py` (protocole 1) et
`experiments/convergence/hiver_possible.py` (protocole 2) ; contrôle du second dans
`tests/test_hiver_possible.py`.

### Deux changements de méthode, décidés avant de lire les résultats

Le premier passage du protocole 1, tel qu'écrit plus haut, a montré deux défauts. Je les ai
corrigés avant d'interpréter quoi que ce soit.

- **Tendance résiduelle.** Le test de Spearman par population suppose des années
  indépendantes. Or l'autocorrélation d'une année à la suivante, dans une même population,
  vaut 0,2 à 0,8 selon la mesure. Le critère prévu donnait des tendances significatives dans
  les deux sens à la fois (`mange_oscille` : 9 populations sur 19 en hausse, 3 en baisse ;
  `perte_hiver` : 3 et 8) : c'est la signature d'une dérive autocorrélée, pas d'une
  tendance. Il est remplacé par un **écart apparié** : pour chaque population, moyenne du
  dernier quart (années 47 à 62) moins celle du troisième (32 à 46), testé en inversant les
  signes au hasard (100 000 tirages). Les populations, elles, sont indépendantes.
- **Vitesse.** L'ajustement exponentiel est instable : τ de 1 à 500 ans, intervalles de
  bootstrap jusqu'à la borne. Il est remplacé par des **temps de premier passage** T50 et
  T90 : première année où la moyenne des populations, lissée sur 3 ans, a fait 50 % (90 %)
  du chemin entre le départ et le plateau (moyenne de la seconde moitié), avec intervalle
  par bootstrap sur les populations (2 000 tirages). Pour les mesures de génotype, le départ
  est la loi uniforme au temps 0 (la population initiale), plutôt que l'année 1, déjà à mi-
  chemin. τ reste imprimé, pour mémoire.

### Protocole 1 : vitesse de convergence (régime saisons)

| simulation | mesure | départ → plateau | T50 | T90 | dernier − 3e quart |
|---|---|---|---|---|---|
| référence (3 nœuds) | `cycle_visible` | 25 → 98 % | 2 ans [2–3] (6 gén.) | 17 ans [6–23] (45 gén.) | +0,8 pt (p = 0,29) |
| | `mange_oscille` | 6 → 76 % | 5 ans [3–7] (14 gén.) | 18 ans [6–33] (48 gén.) | +2,1 pts (p = 0,69) |
| | `economie_hiver` | −20 → 23 pts | 3 ans | 8 ans [4–24] (22 gén.) | +0,6 pt (p = 0,74) |
| | `perte_hiver` | 75 → 63 % | 3 ans [2–19] | 34 ans [3–43] | −1,7 pt (p = 0,30) |
| arcs de perception | `mange_oscille` | 6 → 85 % | 3 ans [2–10] | 31 ans [14–35] (80 gén.) | **+2,6 pts (p = 0,023)** |
| | `perte_hiver` | 71 → 63 % | 2 ans | 21 ans [2–42] | **−2,1 pts (p = 0,009)** |
| 4 nœuds | `mange_oscille` | 9 → 80 % | 15 ans [8–18] (46 gén.) | 28 ans [19–37] (85 gén.) | **+5,7 pts (p = 0,049)** |
| 5 nœuds | `mange_oscille` | 11 → 79 % | 11 ans [7–19] (36 gén.) | 34 ans [23–37] (106 gén.) | **+4,1 pts (p = 0,018)** |
| | `perte_hiver` | 70 → 65 % | 34 ans | 42 ans | **−1,8 pt (p = 0,013)** |

Générations par an dans le régime saisons : 2,4 (3 nœuds), 2,5 (perception), 2,8 (4 nœuds),
2,9 (5 nœuds) ; sans saisons 1,1 à 1,4 ; neutre 0,6. Écarts tardifs dans le régime saisons :
aucun dans la référence ; 10 sur 12 à p ≤ 0,05 pour la perception, 4 et 5 nœuds réunis,
tous dans le sens d'une amélioration (plus de repas rythmés, plus d'économie, moins de
pertes). Le hasard n'en donnerait qu'environ 0,6. Sans saisons, `cycle_visible` monte
encore dans la référence (+3,1 pts, p = 0,004). Neutre : plateau à la loi (`cycle_visible`
26,2 % pour une loi de 25,2 % ; 36,7 pour 35,9 à 4 nœuds ; 44,8 pour 45,5 à 5 nœuds), aucun
écart tardif (p ≥ 0,13).

**Hypothèses** :
1. **T90 < 10 ans : réfutée.** La moitié du chemin est rapide (T50 de 2 à 5 ans, 6 à 14
   générations), les derniers 10 % sont lents (T90 de 17 et 18 ans, 45 et 48 générations,
   intervalles larges).
2. **Pas de tendance résiduelle : confirmée pour la référence seulement** (critère apparié).
   La perception, 4 et 5 nœuds ne sont pas tout à fait convergés au bout de 62 ans : ils
   gagnent encore 2 à 6 points de repas rythmés au dernier quart.
3. **Neutre à la loi : confirmée.**
4. **Taille du cerveau (descriptif)** : `cycle_visible` converge aussi vite (T50 de 3 ans),
   mais les repas rythmés sont plus lents : T50 de 5, 15 et 11 ans, T90 de 18, 28 et 34 ans,
   à 3, 4 et 5 nœuds. C'est plus lent aussi en générations, puisque les grands cerveaux en
   font plus par an.
5. **Perception du même ordre : confirmée** (T50 de 3 ans contre 5 ; T90 de 31 ans contre 18,
   intervalles qui se recouvrent), avec un reste de lente amélioration.

### Protocole 2 : ce qu'un cerveau de 3 nœuds peut faire en hiver

Calcul exact, 1 953 125 cerveaux, k = 3. Périodes visibles possibles sur un attracteur non
nul : 1 (53,2 % des cerveaux pour la plus longue), 2 (24,3 %), 4 (0,73 %), 5 (0,11 %) ; aucun
cycle de 7, comme la section 17 de `SIMULATION.md` l'établissait déjà ; 21,6 % des cerveaux
n'ont que le piège de l'état nul. **La plus petite part de pas à manger, avec au moins un
repas par période, vaut 1/5.** 25,2 % des cerveaux permettent de manger au plus un pas sur
deux, 0,83 % au plus un pas sur quatre, 0,11 % un pas sur cinq.

Coût minimal d'un pas d'hiver (entretien 1, ingérer 1, chaque moteur de direction 1, hors
poison) : **1,2** (période 5, un repas, sans bouger) ; 1,25 (période 4) ; **1,5** (manger un
pas sur deux sans bouger, possible pour un quart des cerveaux).

Agents évolués, fin du dernier hiver (ils sont sur leur attracteur d'hiver) :

| | référence (1 990 agents) | arcs de perception (2 492) |
|---|---|---|
| part des pas à manger | 0,574 | 0,564 |
| moteurs de direction allumés par pas | 0,38 | 0,45 |
| **coût d'un pas d'hiver** | **1,95** (médiane 2,00) | **2,01** (médiane 2,00) |
| période 1 / 2 / 4 / 5 | 5,4 / 78,7 / 13,3 / 2,6 % | 5,7 / 74,8 / 19,5 / 0 % |
| mangent au plus 1/4 des pas | 0 % | 0 % |
| jamais de repas (piège) | 1,1 % | 1,0 % |
| aucune direction en hiver | 32,6 % | 24,1 % |

Contrôle : la part des pas à manger est exactement `mange_part` mesuré par la simulation
(0,574 et 0,564). Sur un hiver de 25 pas, un agent évolué dépense environ 49 unités ; une
attente à 1,5 en dépenserait 37,5, et une à 1,2 en dépenserait 30, pour un seuil de
division de 100.

**Hypothèses** :
6. **Confirmée** : des attracteurs à un repas par période de 4 ou 5 pas existent, et le coût
   minimal (1,2) est bien en dessous du coût observé (2,0). Une période de 3 est impossible.
7. **Rareté confirmée (0,83 %), mais ce n'est pas elle qui limite** : les agents évolués ont
   des attracteurs de période 4 ou 5 bien plus souvent que la loi (16 % contre 0,84 %), et
   ils s'en servent pour manger plus d'un pas sur deux, pas pour économiser.

### Lecture

**Vitesse de convergence.** Dans le monde de référence, la moitié de l'évolution se fait en 2
à 5 ans (6 à 14 générations) et 90 % en 8 à 34 ans selon la mesure (20 à 90 générations).
La référence est convergée à 62 ans ; les variantes plus riches (arcs de perception, 4 et 5
nœuds) s'améliorent encore lentement à la fin. Leurs comparaisons sur la seconde moitié
restent valables pour l'ordre de grandeur, mais pas pour de petites différences.

**Remarque de Quentin.** L'argument tient. Le stimulus exige un repas réussi : un agent qui
cesse d'agir ne peut plus savoir que le printemps est revenu, et l'état nul est un piège
(les agents évolués ne s'y trouvent presque jamais : 1 %). Il faut ajouter une seconde
contrainte : sans stimulus, un cerveau de 3 nœuds ne peut pas compter plus de 3 pas
(transitoire ≤ 7 pas internes). Le régime d'attente de l'hiver est donc aussi celui de
l'été sur une case vide. L'alternance manger / bouger est un compromis entre chercher
(utile l'été) et attendre (seul utile l'hiver).

En revanche, « on ne peut pas faire mieux à 3 nœuds » n'est pas établi. Des attentes
nettement moins chères sont réalisables (1,5 ou 1,2 par pas au lieu de 2,0). Leur prix
serait payé l'été, puisqu'un agent sur une case vide ne chercherait plus ailleurs. Ce calcul
ne dit pas si ce prix est plus grand que le gain : seul un test dans le monde le dira (par
exemple des agents construits à la main, qui attendent sans bouger, face aux agents
évolués). Ce qui est vraiment impossible à 3 nœuds : compter une sécheresse de plus de 3 pas,
manger moins d'un pas sur cinq tout en guettant, et la période 3. Les cerveaux de 4 et 5
nœuds lèvent ces limites, mais aucun comptage n'y est apparu (résultat 39), et ils ne sont
pas tout à fait convergés.
