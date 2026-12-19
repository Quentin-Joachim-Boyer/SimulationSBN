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

Exécution : 19 décembre, environ 6 minutes (`compare_rampe_lente.py`,
`rythme.py --rampe 1 --depart 20`). En préparant la comparaison, Claude a trouvé une erreur de
lecture dans le résultat 34 (fractions lues au dixième près) ; elle est corrigée dans son
journal.

**Extinctions** : 5 sur 24 (10 au résultat 31, Fisher p = 0,21 ; 4 au résultat 34). Elles ont
lieu pendant l'été qui suit les hivers 4, 4, 5, 6 et 8 (23 à 25 pas), qui laissaient 1, 1,
1, 1 et 4 agents. Témoins : 0 sur 24 sans saisons, 0 sur 24 dans le régime neutre à saisons.

**Année par année** (populations vivantes à l'année) :

| année | hiver | fin d'été | fin d'hiver | perte | économie d'hiver | manger en hiver |
|---|---|---|---|---|---|---|
| 1 | 20 pas | 118 | 29 | 75 % | −20 points (*) | 96 % |
| 2 | 21 | 98 | 28 | 71 % | 5 | 92 % |
| 3 | 22 | 103 | 33 | 68 % | 8 | 89 % |
| 4 | 23 | 118 | 37 | 69 % | 9 | 87 % |
| 5 | 24 | 138 | 42 | 69 % | 13 | 82 % |
| 6 | 25 | 155 | 40 | **74 %** | 15 | 79 % |
| 7 | 25 | 163 | 47 | 71 % | 18 | 75 % |
| 8 | 25 | 172 | 52 | 70 % | 21 | 72 % |

(*) La première année, l'été compte les premiers pas, où des agents encore aléatoires mangent
peu (−20 aussi au résultat 31).

Aux mêmes années, l'économie d'hiver vaut 10 à 18 points au résultat 31 (hivers de 25 pas,
après une famine de 91 %) et 3 à 5 points au résultat 34.

**Premier hiver de 25 pas** (perte moyenne par population, permutations) : 75 % avec la
rampe lente, contre 86 % avec la rampe 5 (p = 0,0005) et 91 % au résultat 31 (p < 0,0001).
Sur les effectifs cumulés : 74 %, 86 %, 91 %. Ensuite, la perte reste vers 70 % dans les
trois expériences.

**Cycle établi** (pas égal, seconde moitié ; aucune différence avec le résultat 31,
p ≥ 0,11) : fin d'été 272 agents (87 % de la limite ; 291 au résultat 31, p = 0,49), fin
d'hiver 96 (95), perte 63 % (67 %), diversité 0,60 (0,60), économie d'hiver 22,8 points
(18,8), bouger hiver − été −13,9 points (−7,9, p = 0,11). Structure (PTBN, PSBN, PC par les
poids, boucles) : rien (p ≥ 0,29). Même chose à génération égale (générations 44 à 88).

**Rythme pas à pas en hiver** (19 populations vivantes ; classement à la lecture, après
coup) :
- période 2 nette dans 10 (0, 4, 9, 13, 14, 15, 16, 18, 22, 23 ; amplitude de 37 à 92
  points), soit la moitié, contre 5 sur 14 au résultat 31 et 7 sur 20 au résultat 34 ;
- période 2 faible dans 1 (17 ; 22 points) ;
- part à peu près constante, entre 50 et 70 %, dans 4 (5, 6, 7, 19) ;
- presque sans arrêt dans 3 (1, 10, 12) ;
- irrégulière dans 1 (3). Pas de période 5.

« Compte » : **0 sur 19**. « Compte tard » : **1 sur 19** (18 : pas pairs à 99 %, pas impairs
qui baissent lentement de 65 à 41 %).

**Hypothèses** :
1. **Contrôle : confirmée.**
2. **Premier hiver (20 pas), perte de 70 à 85 % : confirmée** (75 %).
3. **Économie d'au moins 10 points aux années 2 à 5 : réfutée de peu** (5, 8, 9 et 13 points,
   moyenne 9). La sélection agit dès la deuxième année, mais lentement.
4. **Perte d'au plus 75 % au premier hiver de 25 pas : confirmée de justesse** (74 % sur les
   effectifs, 75 % par population), nettement plus bas qu'avec la rampe 5 et qu'au résultat
   31.
5. **Au plus 6 extinctions : confirmée** (5), mais pas moins qu'au résultat 31 de façon nette
   (p = 0,21), ni qu'avec la rampe 5 (4).
6. **Cycle établi inchangé : confirmée.**
7. **Pas de comptage : confirmée.**
8. **Structure** : rien.

**Lecture** : avec la rampe lente, la famine disparaît. Dès la première année, chaque hiver
tue environ 70 % des agents (75, 71, 68, 69, 69, 74, 71, 70 %), comme dans le cycle établi
des autres expériences. Pendant ce temps, l'économie d'hiver monte de 5 à 21 points : la
sélection suit l'allongement de l'hiver. Mais les extinctions ne baissent pas nettement : un
hiver qui tue 70 % d'une petite population (100 à 140 agents en fin d'été) laisse parfois un
seul agent, qui meurt l'été suivant. Et le cycle établi est le même que sans rampe : la rampe
change le chemin, pas le point d'arrivée. Toujours pas de comptage ; le rythme de période 2
est un peu plus fréquent (à confirmer : classement après coup, une graine).
