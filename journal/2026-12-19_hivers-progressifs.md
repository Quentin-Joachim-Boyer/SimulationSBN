# Hivers progressifs : 5 pas la première année, +5 par an jusqu'à 25 (été 300)

Écrit avant l'exécution ; « Résultat » est rempli après.

## Pourquoi

Aux résultats 31 à 33, le premier hiver de 25 pas tue environ 90 % des agents, que le
premier été dure 300 ou 1 000 pas : l'été sélectionne des agents qui mangent et bougent sans
arrêt, le pire comportement l'hiver, et le premier hiver est un filtre que l'été ne prépare
pas. Décision de Quentin : essayer des hivers qui commencent courts et s'allongent, pour que
la sélection construise un comportement d'hiver avant que l'hiver devienne mortel.

## Règle

`Monde(hiver_rampe=5)` : l'hiver de l'année k (k = 0, 1, …) dure min(25, 5 (k + 1)) pas :
5, 10, 15, 20, puis 25 à partir de la cinquième année. L'été dure toujours 300 pas. Le
régime neutre à saisons suit le même calendrier ; le régime sans saisons n'est pas touché.
Test : calendrier vérifié pas à pas.

## Protocole

Le résultat 31 (été 300, hiver vide 25, apport 800, coûts de 1, limite 5, division à 100,
impulsion, mutation 1/96, mêmes populations au départ, 24 populations, trois régimes, 62
années), avec les hivers progressifs (62 années, soit 20 100 pas).
`run.py --vide --ete 300 --hiver 25 --division 100 --impulsion --apport 800 --rampe 5`.
Comparaison avec le résultat 31 (`compare_rampe.py`) : extinctions et leur date, perte à
chacun des cinq premiers hivers, cycle établi (seconde moitié des années), diversité,
comportement, structure ; rythme pas à pas avec les lectures fixées d'avance.

Visualisation (choix fixé d'avance) : la première population vivante ; scènes calées sur
l'hiver : départ, premier hiver de 25 pas (hiver 5), un hiver vers le pas 2 000 après lui,
dernier hiver.

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction dans les régimes sans saisons et neutre.
2. **Moins d'extinctions** qu'au résultat 31 : au plus 5 sur 24 (10 au résultat 31).
3. **Premier hiver de 25 pas moins meurtrier** : perte à l'hiver 5 d'au plus 75 % (sur les
   populations encore vivantes à ce moment), contre 90 % au premier hiver du résultat 31.
4. **Cycle établi inchangé** : effectif de fin d'été et perte d'hiver sans différence nette
   avec le résultat 31 (p ≥ 0,01).
5. **Pas de comptage** (« compte » ou « compte tard » dans moins d'un quart des populations
   vivantes).
6. **Structure.** Pas de prédiction de sens.

## Résultat

(à compléter après l'exécution)
