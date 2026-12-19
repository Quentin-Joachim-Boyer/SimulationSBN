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

## Résultat

(à compléter après l'exécution)
