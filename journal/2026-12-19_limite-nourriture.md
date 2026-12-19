# Limite de nourriture par case relevée, avec et sans coûts doublés

Écrit avant l'exécution ; « Résultat » est rempli après.

## Pourquoi

Au résultat 26, doubler le coût de manger, de bouger, ou des deux, éteint toutes les
populations avec l'hiver vide, au démarrage. Proposition de Quentin : simplement augmenter
la limite de nourriture sur une case.

Raisonnement : en été, les cases sont presque pleines (environ 4,5 unités pour une limite de
5 au premier été, résultat 21) ; ce qui arrive au-delà est perdu. Une limite plus haute
garde la nourriture : une case peut nourrir longtemps un agent qui ne bouge pas, et une
tentative échoue moins souvent. Les coûts doublés pourraient devenir supportables, et un
comportement sédentaire avoir sa chance. L'hiver vide la case : la limite n'y change rien.

À savoir : au pas 0, chaque case est remplie jusqu'à la limite ; une limite plus haute donne
donc aussi un stock initial plus grand (20 unités par case au lieu de 5), qui aide le
démarrage.

## Protocole

Le résultat 25 (hiver vide de 14 pas, division à 100, impulsion, mutation 1/96, mêmes
populations au départ, 24 populations, 20 022 pas, trois régimes), avec une **limite de
20 unités par case** (en 80 pas d'été, une case reçoit en moyenne 16 unités : la limite ne
joue presque plus) :
- **limite 20, coûts de 1** : l'effet de la limite seule, contre le résultat 25 ;
- **limite 20, manger 2** ; **limite 20, bouger 2** ; **limite 20, les deux 2** : contre la
  limite 20 avec coûts de 1.

`run.py --vide --hiver 14 --division 100 --impulsion --cap 20 [--manger 2] [--bouger 2]`.
Comparaisons sur les populations vivantes (pas égal et génération égale), puis le rythme pas
à pas (`rythme.py`) avec la lecture corrigée du comptage : « compte » si, en hiver, la part
qui mange aux pas 9 à 12 depuis le dernier stimulus est inférieure d'au moins 10 points à
celle des pas 1 à 4.

Visualisation (choix fixé d'avance) : la première population vivante de « limite 20, les
deux 2 » ; sinon de « manger 2 », puis « bouger 2 », puis « coûts de 1 ».

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction dans le régime neutre.
2. **Limite seule.** Avec les coûts de 1, moins d'extinctions qu'au résultat 25 (moins de 10
   sur 24), des populations plus grandes, et des agents qui bougent moins en été (au moins
   10 points sous les 91 % du résultat 25). Moyennement confiant.
3. **Viabilité avec coûts doublés.** Des populations survivent dans chaque variante (moins de
   24 extinctions sur 24), mais plus d'extinctions qu'avec la limite seule. Peu confiant pour
   « les deux 2 ».
4. **Bouger 2.** Les agents bougent moins en été qu'avec la limite seule (p < 0,01).
5. **Manger 2.** Économie d'hiver plus forte qu'avec la limite seule ; après un échec, la
   part qui mange baisse sous 50 % (moyenne des pas 1 à 10 en hiver).
6. **Comptage.** « Compte » (lecture corrigée) pour au moins la moitié des populations
   vivantes de « manger 2 » ou « les deux 2 ». Peu confiant.
7. **Structure.** Pas de prédiction de sens.

## Résultat

(à compléter après l'exécution)
