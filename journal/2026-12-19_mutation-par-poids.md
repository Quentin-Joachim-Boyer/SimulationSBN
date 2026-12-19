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

(à compléter après l'exécution)
