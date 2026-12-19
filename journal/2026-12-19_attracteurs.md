# Attracteurs de la face « stimulus absent » : analyse, loi exacte, génotypes évolués

Écrit avant l'exécution ; « Résultat » est rempli après. Les trois points ont été acceptés
par Quentin le 19 décembre au soir : (1) écrire l'analyse, (2) la vérifier sur les
génotypes évolués, (3) tester k (journal séparé, `2026-12-19_rythme-k.md`).

## L'analyse (proposée par Quentin, précisée par Claude)

Quentin : augmenter k (pas internes par pas du milieu) favoriserait les comportements à
attracteur non réduit à un point, la dynamique ayant le temps d'atteindre son attracteur.

Précision de Claude. En hiver vide, le stimulus reste éteint : le cerveau tourne seul sur
sa face « stimulus absent », un SBN de dimension 3, et l'agent n'en voit qu'un état tous
les k pas internes. D'où :

1. **Transitoire borné** : au plus 2³ − 1 = 7 pas internes avant un attracteur, soit au plus
   ⌈7 / k⌉ pas du milieu. Au-delà, sans stimulus, le comportement est périodique et ne
   dépend que de l'attracteur atteint. Une oscillation qui dure demande un cycle.
2. **Repliement** : un cycle de L pas internes se répète tous les L / pgcd(L, k) pas du
   milieu ; si L divise k, il est invisible.
3. **Comptage borné** : « arrêter de manger après N échecs » est un transitoire suivi d'un
   point fixe ; N est borné par ⌈7 / k⌉. À k = 3, aucun cerveau de 3 nœuds ne peut cesser
   de manger après 4 échecs. Les lectures « compte » des résultats 21 à 35 ne pouvaient
   donc rien trouver au niveau d'un génotype ; ce qu'elles trouvent ne peut venir que de la
   composition de la population (morts, mélanges). Claude ne l'avait pas vu.
4. **Mémoire** : un comportement qui dépend du passé peut aussi venir de plusieurs points
   fixes, entre lesquels le stimulus fait passer le cerveau.

## Loi exacte (calcul, `simsbn.attracteurs.null_law`)

Sur les 5⁹ = 1 953 125 cerveaux (poids dans [−2, 2]), face « stimulus absent » :
transitoire maximal 7 (au plus 3 pour 94 % des cerveaux) ; plus long cycle 1 (72,4 %),
2 (24,3 %), 3 (2,5 %), 4 (0,7 %), 5 (0,1 %), 6 (0,01 %), jamais 7 ou 8. Au moins un cycle :
27,6 %. Cycle visible : 27,6 % à k = 1, 3,3 % à k = 2, 25,2 % à k = 3, 2,6 % à k = 4,
27,5 % à k = 5. Au moins deux attracteurs : 78,4 %. Fonction testée contre un parcours
naïf état par état, et contre la règle de la simulation (`step_brains_interne`).

## Mesures ajoutées aux relevés annuels (`run.py`)

Calculées à la fin de chaque année (donc à la fin de l'hiver), sur les vivants :
`cycle_absent`, `cycle_visible` (au k de l'expérience), `multi_attracteurs` (mesures du
génotype) et `oscille` (l'état actuel du cerveau mène à un cycle visible : l'agent oscille
tant que le stimulus reste éteint). Les mesures ne tirent aucun nombre au hasard : la
simulation doit rester identique.

## Protocole

Relancer les résultats 31 (hivers de 25 pas), 34 (rampe 5) et 35 (rampe lente) avec ces
mesures. Comparaison (`experiments/attracteurs/compare.py`), seconde moitié des années, pas
égal, populations vivantes, permutations : régime saisons contre neutre à saisons et contre
sans saisons, et loi uniforme. Lien avec le comportement : pour chaque population vivante
du régime saisons, `oscille` à la dernière année contre l'amplitude du rythme de période 2
mesurée par `rythme.py` (corrélation de Spearman, les trois expériences réunies).

## Hypothèses (Claude)

1. **Contrôle.** Effectifs identiques à ceux des résultats 31, 34 et 35. Dans le neutre, les
   trois mesures de génotype à quelques points de la loi uniforme (27,6 ; 25,2 ; 78,4 %).
2. **Cycles sélectionnés par l'hiver** : `cycle_visible` plus fréquent dans le régime saisons
   que dans le neutre (p < 0,01), dans chacune des trois expériences.
3. **Lien avec le rythme** : corrélation de Spearman d'au moins 0,5 entre `oscille` et
   l'amplitude du rythme ; les populations au rythme net (amplitude ≥ 30 points) ont une
   majorité d'agents qui oscillent (`oscille` ≥ 50 %).
4. **Sans saisons** : pas de prédiction de sens (les échecs y existent aussi : case vide,
   concurrence).
5. **Plusieurs attracteurs** : pas de prédiction de sens.

Ce qui réfuterait l'analyse : des populations au rythme de période 2 net sans agents sur un
cycle visible (le rythme viendrait d'autre chose, par exemple du mélange de génotypes).

Visualisation : pas de nouvelle page (les simulations sont les mêmes) ; la page change avec
l'expérience sur k.

## Résultat

Exécution : 19 décembre, 22 h 37 à 22 h 55 (trois relances, `rythme.py` pour le résultat 31,
`experiments/attracteurs/compare.py`).

**Contrôle** : les trois relances sont identiques aux simulations d'origine (0 cellule
différente sur les 27 colonnes communes, 4 464 lignes chacune). Le neutre est à la loi
uniforme : 28,1 à 29,1 % de cerveaux avec un cycle (loi 27,6), 25,3 à 26,2 % avec un cycle
visible (25,2), 77,6 à 77,8 % avec plusieurs attracteurs (78,4).

**Les cycles sont massivement sélectionnés**, mais pas par l'hiver seul (seconde moitié des
années, moyenne des populations vivantes ; p contre le neutre < 0,0001 partout) :

| expérience | cycle visible : saisons | sans saisons | neutre | oscille : saisons | sans saisons | neutre |
|---|---|---|---|---|---|---|
| résultat 31 (hivers de 25) | 87 % | 87 % | 26 % | 78 % | 81 % | 18 % |
| résultat 34 (rampe 5) | 94 % | 87 % | 25 % | 85 % | 81 % | 18 % |
| résultat 35 (rampe lente) | **98 %** | 87 % | 26 % | 90 % | 81 % | 18 % |

Le régime sans saisons en a presque autant : la sélection des cycles vient du monde en
général (les échecs y existent aussi), pas seulement de l'hiver. Seule la rampe lente en a
nettement plus que sans saisons (98 contre 87 %, p = 0,0007 ; résultats 31 et 34 :
p ≥ 0,24). Plusieurs attracteurs : 99,5 % dans les deux régimes spatiaux, contre 78 % au
neutre.

**Lien avec le rythme** (53 populations vivantes du régime saisons, trois expériences) :
- les 22 populations au rythme de période 2 net (amplitude ≥ 30 points) ont toutes une
  majorité d'agents qui oscillent (98 % en moyenne) : aucun rythme net sans cycle visible ;
- mais la réciproque est fausse : beaucoup de populations oscillent (plus de 95 %) sans
  rythme de période 2 (amplitude sous 10). Corrélation de Spearman ρ = 0,11 (p = 0,42) ;
- les populations où peu d'agents oscillent (0 à 38 % ; 8 populations) sont celles qui
  mangent presque sans arrêt (par exemple résultat 34, populations 1 et 17 ; résultat 35,
  populations 1 et 12) : un point fixe « manger ».

**Hypothèses** :
1. **Contrôle : confirmée.**
2. **Cycles plus fréquents que dans le neutre : confirmée** (87 à 98 % contre 25 à 26 %),
   mais le régime sans saisons en a presque autant.
3. **Corrélation d'au moins 0,5 : réfutée** (ρ = 0,11). La deuxième partie est confirmée
   (les 22 populations au rythme net ont une majorité d'agents qui oscillent).
4. **Sans saisons** : pas de prédiction ; résultat : autant de cycles que dans le régime
   saisons, sauf avec la rampe lente.
5. **Plusieurs attracteurs** : presque tous les cerveaux évolués en ont (99,5 %).

Le critère de réfutation de l'analyse (un rythme net sans agents sur un cycle visible)
n'est pas rempli.

**Lecture** : un cycle de la face « stimulus absent » est nécessaire au rythme de période 2,
mais pas suffisant. `oscille` regarde l'état du cerveau, pas l'action : un cerveau peut
parcourir un cycle sans que le moteur « ingérer » change (il mange à chaque état du cycle),
ou avec une période plus longue que 2 (motifs de période 4 ou 5). Une mesure plus fine
serait « l'action de manger change le long du cycle vu tous les k pas » (proposée, pas
faite). Par ailleurs, les cycles sont la règle dans les deux régimes spatiaux, avec ou sans
saisons : dans ces trois expériences, l'évolution produit des cerveaux qui oscillent quand
le stimulus manque, ce que les mesures de structure (PTBN, PC) ne voyaient pas. Les
expériences plus anciennes n'ont pas été relevées.
