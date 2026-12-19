# Un peu plus de mutation contre la famine ? (été 300, hiver 25)

Écrit avant l'exécution ; « Résultat » est rempli après.

## Pourquoi

Proposition de Quentin : avec un peu plus de mutation, la population serait peut-être plus
diversifiée et éviterait la famine presque totale (au résultat 31, le premier hiver tue 90 %
des agents des populations qui survivent, et 10 populations sur 24 s'éteignent dans les six
premières années).

Doute de Claude, écrit d'avance : au départ, les 300 génotypes sont déjà tous différents
(tirés au hasard), et avant le premier hiver (pas 300) il ne s'écoule que quelques
générations ; la mutation a peu de temps pour ajouter de la variété. Elle peut en revanche
diversifier les comportements dans le cycle établi. Au résultat 24, le taux ×2 ne changeait
rien et le taux ×4 empêchait l'usage du stimulus.

## Protocole

Le résultat 31 (été 300, hiver vide 25, apport 800, coûts de 1, limite 5, division à 100,
impulsion, mêmes populations au départ, 24 populations, 62 années, trois régimes), avec une
**mutation ×2** (1/48 par poids et par copie, 0,5 mutation par génération).
`run.py --vide --ete 300 --hiver 25 --division 100 --impulsion --apport 800 --taux 2`.

Nouvelle mesure, **diversité** : nombre de génotypes différents rapporté à l'effectif, en fin
d'année (fin d'hiver). Le résultat 31 est relancé pour l'avoir, avec contrôle que ses
effectifs sont identiques.

Mesures : extinctions ; perte au premier hiver (populations vivantes à la fin) ; perte
d'hiver et effectifs en régime établi ; diversité ; comportements ; rythme pas à pas
(lectures fixées d'avance des résultats 30 et 31). Comparaison ×2 contre ×1 (pas égal et
génération égale, permutations).

Visualisation (choix fixé d'avance) : taux ×2, première population vivante, scènes calées
sur l'hiver.

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction dans les régimes sans saisons et neutre ; résultat 31
   relancé identique.
2. **Premier hiver.** Pas moins brutal : perte au premier hiver d'au moins 85 % avec la
   mutation ×2.
3. **Extinctions.** Pas de changement net : entre 7 et 13 sur 24.
4. **Diversité** plus forte qu'au taux ×1 (p < 0,01).
5. **Cycle établi.** Perte d'hiver et effectif de fin d'été sans différence nette avec ×1
   (p ≥ 0,01).
6. **Comportement.** Pas de comptage (« compte » ou « compte tard » dans moins d'un quart des
   populations vivantes).
7. **Structure.** Pas de prédiction de sens.

## Résultat (résultat 32)

Exécution : 11 minutes (résultat 31 relancé, puis ×2). **Résultat 31 relancé identique**
(effectifs et PTBN, toutes années).

| mesure | mutation ×1 (résultat 31) | mutation ×2 | p |
|---|---|---|---|
| extinctions (saisons) | 10 sur 24 | 7 sur 24 | |
| quand (dernière année vivante, pas) | 325 à 1 950 | 650 à 2 600 | |
| perte au premier hiver, populations vivantes | 89,6 % | 86,3 % | |
| perte au premier hiver, toutes les populations | 90,9 % | 87,6 % | |
| **diversité** (génotypes différents / effectif, pas égal) | 0,60 | **0,77** | < 0,0001 |
| effectif en fin d'été | 291 | 292 | 0,94 |
| effectif en fin d'hiver | 95 | 107 | 0,23 |
| perte d'hiver, régime établi | 67 % | 63 % | 0,14 |
| économie d'hiver (points) | 18,8 | 22,4 | 0,32 |
| PTBN, PSBN, PC par les poids, boucles | | | p ≥ 0,26 |

Rythme pas à pas en hiver (17 populations vivantes) : rythme de période 2 net dans 4 (14,
15, 18, 23 ; amplitude 66 à 81 points) ; presque sans arrêt dans 2 (9, 16) ; motif sur
quatre pas dans 1 (7) ; les 10 autres montrent une part de repas à peu près constante vers
60 % ou une alternance faible (amplitude inférieure à 20), sans doute un mélange de
génotypes ou de phases, en accord avec la diversité plus forte. « Compte » : **0 sur 17** ;
« compte tard » : **0 sur 17**.

Hypothèses :
1. **Contrôle : confirmée.**
2. **Premier hiver toujours brutal (au moins 85 %) : confirmée** (86 %).
3. **Pas de changement net des extinctions (7 à 13) : confirmée** (7 contre 10 ; écart
   compatible avec le hasard sur 24 populations).
4. **Diversité plus forte : confirmée** (0,77 contre 0,60, p < 0,0001).
5. **Cycle établi inchangé : confirmée** (p ≥ 0,14).
6. **Pas de comptage : confirmée.**
7. **Structure** : rien.

Lecture : la mutation ×2 rend bien les populations plus diverses (plus de génotypes
différents, des comportements plus mélangés), mais n'évite pas la famine du premier hiver
(86 % de pertes contre 90 %) et ne change ni le cycle établi ni les comportements de fond.
Comme prévu : avant le premier hiver, il y a trop peu de générations pour que la mutation
ajoute de la variété à des fondateurs déjà tous différents ; le premier hiver trie surtout
des réserves et des comportements tirés au hasard.

Visualisation : population 0 au taux ×2 (effectif final vérifié : 121), scènes calées sur
l'hiver.
