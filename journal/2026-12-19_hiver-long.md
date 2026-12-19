# Hiver plus long avec un été faste (apport 800), hiver vide en impulsion

Écrit avant l'exécution ; « Résultat » est rempli après.

## Pourquoi

Au résultat 28, un été plus faste (apport 800) fait grandir les populations et rend l'hiver
meurtrier (8 % de pertes), mais manger sans arrêt redevient la meilleure stratégie : 14 pas
d'hiver à manger coûtent 28, que les réserves couvrent (division à 100). Décision de
Quentin : tester un hiver plus long. À 30 pas, manger sans arrêt coûte 60 (90 si l'agent
bouge aussi) : les réserves ne suffisent plus toujours, et économiser pourrait payer. Avec
un hiver long, une longue suite d'échecs devient aussi plus facile à distinguer d'un échec
d'été : compter pourrait payer.

## Protocole

Le résultat 28 (apport d'été 800, coûts de 1, limite 5, division à 100, impulsion, mutation
1/96, mêmes populations au départ, 24 populations, trois régimes), avec un **hiver vide de
20 puis de 30 pas** (été de 80 pas ; années de 100 et 110 pas ; 200 et 182 années, soit
20 000 et 20 020 pas). `run.py --vide --hiver 20 --division 100 --impulsion --apport 800`,
puis `--hiver 30`.

Comparaison contre l'hiver de 14 pas du résultat 28 (`compare_hiver_long.py`) : extinctions,
croissance d'été, perte d'hiver, économie d'hiver, déplacement, structure, à pas égal
(seconde moitié des années) et à génération égale. Puis le rythme pas à pas (`rythme.py`) ;
lecture du comptage fixée d'avance, la même qu'aux résultats 26 à 28 : « compte » si, en
hiver, la part qui mange aux pas 9 à 12 depuis le dernier stimulus est inférieure d'au moins
10 points à celle des pas 1 à 4. Rapporté en plus pour l'hiver de 30 pas, sans test : la
part qui mange aux pas 21 à 24.

Visualisation (choix fixé d'avance) : hiver de 30 pas, première population vivante ; si
toutes sont éteintes, hiver de 20 pas.

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction dans les régimes sans saisons et neutre.
2. **Viabilité.** Hiver de 20 pas : au plus 4 extinctions sur 24. Hiver de 30 pas : des
   extinctions, mais des populations survivent (moins de 24 sur 24). Peu confiant.
3. **Perte d'hiver** plus forte qu'avec 14 pas (8 %) : au moins 15 % avec 30 pas.
4. **Économie d'hiver** qui remonte avec la durée de l'hiver : au moins 20 points avec 30 pas
   (4 avec 14), p < 0,01.
5. **Déplacement** : hiver moins été inférieur à −20 points avec 30 pas.
6. **Comptage** : « compte » pour au moins la moitié des populations vivantes avec 30 pas.
   Peu confiant.
7. **Structure.** Pas de prédiction de sens.

## Résultat

(à compléter après l'exécution)
