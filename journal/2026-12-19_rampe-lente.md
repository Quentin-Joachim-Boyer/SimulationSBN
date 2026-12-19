# Rampe lente : hiver de 20 pas la première année, +1 par an jusqu'à 25 (été 300)

Écrit avant l'exécution ; « Résultat » est rempli après.

## Pourquoi

Au résultat 34 (hivers de 5, 10, 15, 20, puis 25 pas), les hivers de 5 à 15 pas ne
sélectionnent aucun comportement d'hiver : les agents y mangent presque à chaque pas
(économie d'hiver nulle). La sélection ne commence que vers 20 pas, et le premier hiver de
25 pas tue encore 86 % des agents. Proposition de Claude, acceptée par Quentin : commencer
la rampe là où la sélection commence, à 20 pas, et l'allonger d'un pas par an, pour que
chaque hiver soit sélectif sans être beaucoup plus dur que le précédent.

## Règle

`Monde(hiver_rampe=1, hiver_depart=20)` : l'hiver de l'année k (k = 0, 1, …) dure
min(25, 20 + k) pas : 20, 21, 22, 23, 24, puis 25 à partir de la sixième année. Sans
`hiver_depart`, la rampe du résultat 34 est inchangée (premier hiver = `hiver_rampe`).
Été de 300 pas. Le régime neutre à saisons suit le même calendrier ; le régime sans saisons
n'est pas touché. Test : calendrier vérifié pas à pas.

## Protocole

Le résultat 31 (été 300, hiver vide 25, apport 800, coûts de 1, limite 5, division à 100,
impulsion, mutation 1/96, mêmes populations au départ, 24 populations, trois régimes, 62
années), avec la rampe lente (62 années, environ 20 140 pas).
`run.py --vide --ete 300 --hiver 25 --division 100 --impulsion --apport 800 --rampe 1 --depart 20`.
Comparaison avec les résultats 31 et 34 (`compare_rampe_lente.py`) : extinctions (test
exact de Fisher contre le résultat 31), perte et économie d'hiver année par année, perte au
n-ième hiver de 25 pas, cycle établi (seconde moitié des années), diversité, comportement,
structure ; rythme pas à pas avec les lectures fixées d'avance.

Visualisation (choix fixé d'avance) : la première population vivante ; scènes calées sur
l'hiver : départ (avec le premier hiver de 20 pas), premier hiver de 25 pas (hiver 6), un
hiver vers le pas 2 000 après lui, dernier hiver.

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction dans les régimes sans saisons et neutre.
2. **Premier hiver (20 pas)** : perte de 70 à 85 % (73 % pour l'hiver de 20 pas du résultat
   34, mais sur des populations plus grandes, 183 agents contre environ 118 ici).
3. **La sélection agit dès les premiers hivers** : économie d'hiver d'au moins 10 points en
   moyenne aux années 2 à 5 (0 point aux hivers courts du résultat 34 ; environ 20 points
   dans le cycle établi du résultat 31).
4. **Premier hiver de 25 pas moins meurtrier** : perte à l'hiver 6 d'au plus 75 % (86 % au
   résultat 34, 91 % au résultat 31).
5. **Extinctions** : au plus 6 sur 24 (10 au résultat 31, 4 au résultat 34). Le premier hiver
   est plus dur qu'au résultat 34 et tombe sur des populations plus petites, d'où un risque
   plus grand au départ.
6. **Cycle établi inchangé** : effectif de fin d'été et perte d'hiver sans différence nette
   avec le résultat 31 (p ≥ 0,01).
7. **Pas de comptage** (« compte » ou « compte tard » dans moins d'un quart des populations
   vivantes).
8. **Structure.** Pas de prédiction de sens.

Ce qui réfuterait l'idée de la rampe lente : une économie d'hiver nulle aux années 2 à 5
(hypothèse 3), ou une perte à l'hiver 6 aussi forte qu'au résultat 34 (hypothèse 4).

## Résultat

(à compléter après l'exécution)
