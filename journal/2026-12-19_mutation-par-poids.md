# Mutation par poids

Écrit avant de lancer l'expérience ; « Résultat » est rempli après.

## Pourquoi

Quentin (19 décembre) : l'échelle de la mutation, c'est le poids. À chaque naissance,
chaque poids doit avoir une probabilité faible de muter, au lieu d'« au plus une mutation
par naissance, sur un poids tiré au hasard ». Avantages : le taux par poids ne dépend pas
de la taille du cerveau (un cerveau plus grand recevra naturellement plus de mutations),
et plusieurs poids peuvent changer à la même naissance.

Décisions de Quentin :

1. une division crée **deux enfants** : le parent et l'enfant mutent tous les deux, avec
   la même règle (avant, seul l'enfant pouvait muter) ;
2. taux **p = 1/96** par poids et par copie : 24 poids × 1/96 = 0,25 mutation par
   génération le long d'une lignée, comme avec l'ancienne règle (mu / 2 = 0,25), pour
   rester comparable aux résultats 15 à 18 ;
3. un poids qui mute prend une **autre valeur de la borne** [−2, 2], tirée au hasard
   (règle du stage, inchangée).

## Code

`Vie(..., par_poids=True)` : `mutation_rate` devient la probabilité par poids et par copie.
`mutate_weights` (evolution.py) : mutation vectorisée, en place. L'ancienne règle reste
celle par défaut, inchangée. Tests : `tests/test_mutation_par_poids.py` (seuls les poids
qui évoluent changent, chaque tirage change bien son poids, les quatre autres valeurs sont
équiprobables, les deux copies mutent, distance à l'ancêtre bornée par les mutations de la
lignée, ancienne règle inchangée). 140 tests au total.

## Protocole

Agent et monde du résultat 17 (capteur dans le cerveau, k = 3, poids dans [−2, 2]), avec
la mutation par poids. Témoin et neutre, 24 populations, 20 000 pas, graine 0 (nouveau
flux de nombres aléatoires : les populations ne sont pas celles du résultat 17). Mesures
et analyse du résultat 18 (`experiments/generations/run.py`, fonction `analyse`) :
génération moyenne, mutations par génération, comparaison à génération égale (G*/2 à G*,
G* étant la plus petite génération finale des 48 populations) et à pas égal (seconde
moitié). Tests par permutation, non corrigés.

Contrôle démographique (2 populations, 3 000 pas) : aucune extinction. Comme l'a montré le
résultat 17, ce contrôle ne dit rien du comportement ; je ne m'en sers pas pour les
hypothèses.

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction. Dans le neutre, 0,25 mutation par génération (à
   ± 0,02) et une structure à la loi uniforme. Sinon la règle est mal codée.
2. **Sélection purifiante.** Le témoin porte moins de mutations par génération que le
   neutre (p < 0,01), comme au résultat 18.
3. **Comportement.** « Rester quand on est nourri, bouger sinon » s'installe : dépendance au
   stimulus d'au moins 20 points dans le témoin.
4. **Structure, à génération égale.** Aucune partie contrôle lue sur les poids n'est
   enrichie par rapport au neutre ; les parties contrôle lues sur la dynamique sont plus
   rares (p < 0,01). Réfutation : un enrichissement à p < 0,01.
5. **Peu d'effet de la règle.** Le taux par génération étant le même qu'avant, les valeurs
   restent dans la dispersion de celles du résultat 18 (comparaison descriptive : autres
   populations).

## Résultat

Exécuté le 19 décembre (`experiments/mutation_poids/run.py`, 3 minutes ; aucune
extinction). Figure : `experiments/mutation_poids/out/mutation_poids.png`.

| | témoin | neutre |
|---|---|---|
| génération moyenne à 20 000 pas | 330 ± 27 | 202 ± 6 |
| mutations par génération | 0,138 ± 0,021 | 0,255 ± 0,014 (attendu 0,25) |

Mesures (en % ou points), à génération égale (générations 94 à 187 ; pas 5 500 à 11 100
dans le témoin, 9 400 à 18 600 dans le neutre) et à pas égal (seconde moitié) :

| mesure | témoin | neutre | p | témoin | neutre | p |
|---|---|---|---|---|---|---|
| | *génération égale* | | | *pas égal* | | |
| dépendance au stimulus | 57,3 | −27,6 | < 0,0001 | 60,2 | −27,9 | < 0,0001 |
| persistance | 0,46 | 0,88 | < 0,0001 | 0,45 | 0,88 | < 0,0001 |
| imagination | 79,3 | 63,1 | 0,013 | 77,1 | 63,6 | 0,048 |
| PTBN | 4,1 | 9,9 | < 0,0001 | 7,2 | 10,2 | 0,20 |
| PSBN | 0,7 | 3,6 | < 0,0001 | 0,9 | 3,8 | < 0,0001 |
| PC de 1 nœud, dynamique | 37,9 | 58,1 | 0,0012 | 33,1 | 58,0 | 0,0004 |
| PC de 2 nœuds, dynamique | 12,1 | 35,9 | < 0,0001 | 13,2 | 36,2 | < 0,0001 |
| PC de 1 nœud, poids | 6,1 | 12,9 | 0,019 | 7,0 | 12,8 | 0,028 |
| PC de 2 nœuds, poids | 4,0 | 11,8 | < 0,0001 | 5,5 | 12,1 | 0,0006 |

1. **Contrôle : tenu.** Aucune extinction ; 0,255 mutation par génération dans le neutre ;
   structure du neutre proche de la loi uniforme (PTBN 9,9 % contre 9,30 %, PSBN 3,6 %
   contre 2,99 %, PC lues sur les poids 12,9 % et 11,8 % contre 11,53 %).
2. **Sélection purifiante : tenue.** 0,138 mutation par génération dans le témoin contre
   0,255 (p < 0,0001) : près de la moitié des mutations éliminées.
3. **Comportement : tenu.** Dépendance au stimulus de 57 à 60 points.
4. **Structure : tenue, et l'appauvrissement est plus net.** Aucune partie contrôle
   enrichie. À génération égale, presque toutes les mesures de structure sont plus rares
   que dans le neutre à p < 0,01 : PTBN (4,1 % contre 9,9 %), PSBN, PC lues sur la
   dynamique, et PC de 2 nœuds lue sur les poids (4,0 % contre 11,8 %). La PC de 1 nœud lue
   sur les poids va dans le même sens sans atteindre le seuil (p = 0,019).
5. **Peu d'effet de la règle : en partie.** Rythme, mutations, comportement : comme au
   résultat 18. Structure : l'appauvrissement est plus fort qu'au résultat 18 (où PTBN et
   PC de 2 nœuds lue sur les poids ne différaient pas du neutre). Je ne peux pas dire si
   c'est la nouvelle règle ou d'autres populations (une graine de chaque côté).

Sans prédiction : l'imagination est de nouveau plus fréquente que dans le neutre (79 %
contre 63 %), mais sous le seuil (p = 0,013 et 0,048).

## Visualisation

Page de travail mise à jour avec la population 0 du témoin
(`voir.py --regime mutation-poids`, effectif final vérifié : 169) et copie archivée. En
la préparant, le contrôle de cohérence de la page a montré qu'avec cette règle un parent
peut muter en se divisant : son génotype change en cours de scène. La page retient
maintenant le génotype de chaque agent à chaque pas, et un pas de division s'affiche avec
le génotype qui a servi pendant ce pas.

## Limites

Une graine ; comparaison avec le résultat 18 descriptive ; rien n'est stationnaire ;
tests non corrigés.

## Après coup : la division est la fin de l'agent

Quentin fait remarquer qu'avec cette règle, la division représente la fin de l'agent. Dans
le code, le parent gardait son numéro ; désormais, les deux filles reçoivent un nouveau
numéro, et la page de visualisation arrête le suivi d'un agent quand il se divise (choix de
Quentin : « s'est divisé au pas X : deux filles le remplacent »). La lignée, numéro de
l'ancêtre du pas 0, garde son sens. Aucun nombre aléatoire en plus : la population rejouée
redonne le même effectif final (169).
