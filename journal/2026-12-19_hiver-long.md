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

## Résultat (résultat 29)

Exécution : 9 minutes pour les deux durées.

| hiver | saisons : extinctions | quand (dernière année vivante, pas) | sans saisons | neutre |
|---|---|---|---|---|
| 14 pas (résultat 28) | 0 sur 24 | | 0 | 0 |
| **20 pas** | **9 sur 24** | 600 à 5 200 | 0 | 0 |
| **30 pas** | **24 sur 24** | 110 à 880 (dix dès le premier hiver) | 0 | 0 |

Hiver de 20 pas contre 14 pas, 15 populations vivantes contre 24, pas égal (seconde moitié)
(`compare_hiver_long.py`) :

| mesure | 14 pas | 20 pas | p |
|---|---|---|---|
| effectif en fin d'été | 174 | 51 | < 0,0001 |
| croissance d'été | 1,10 | 1,12 | 0,073 |
| perte d'hiver | 8 % | 9 % | 0,82 |
| économie d'hiver (points) | 3,7 | **33,8** | < 0,0001 |
| manger en hiver (%) | 95 | 60 | < 0,0001 |
| bouger, hiver − été (points) | −12 | **−44** | < 0,0001 |
| dépendance au stimulus (points) | −18 | −55 | < 0,0001 |
| boucles positives (%) | 40 | 26 | 0,025 (0,0010 à génération égale) |
| PTBN, PSBN, PC par les poids | | aucune différence (p ≥ 0,10) | |

Rythme pas à pas, hiver de 20 pas (`rythme.py --hiver 20`) : 11 des 15 populations vivantes
mangent un pas sur deux après le dernier stimulus, souvent presque parfaitement (100, 0,
100, 0 %) ; deux alternent sur quatre pas (pop. 7 : 93, 97, 16, 2 ; pop. 10 : 100, 1, 1,
84), soit encore deux repas sur quatre ; trois mangent sans arrêt. **« Compte » : 0 sur
15.**

Hypothèses :
1. **Contrôle : confirmée.**
2. **Viabilité : réfutée** (9 extinctions avec 20 pas, prédit au plus 4 ; toutes avec 30
   pas, prédit des survivantes).
3 à 6. Non testables pour l'hiver de 30 pas (aucune population vivante). Pour l'hiver de 20
   pas, rapporté sans prédiction : économie d'hiver 34 points et déplacement −44 points
   (p < 0,0001 contre 14 pas), perte d'hiver inchangée, pas de comptage.
7. **Structure** : rien, sauf moins de boucles positives.

Lecture : avec un hiver de 20 pas, la population retrouve le rythme de période 2 (manger un
pas sur deux après un échec) et cesse de bouger en hiver ; c'est la même solution qu'aux
résultats 21, 22 et 25, plus nette. Elle suffit jusqu'à 20 pas ; à 30 pas, les populations
meurent dans les premiers hivers, avant que la sélection n'agisse (problème de démarrage,
comme aux résultats 26 et 27). Le comptage n'apparaît dans aucun réglage : soit il ne paie
jamais assez avant que l'hiver ne tue tout, soit un cerveau de 3 nœuds dont un capteur ne
peut pas facilement le produire.

Visualisation (règle fixée d'avance ; aucune population vivante avec 30 pas) : la
population 0 de l'hiver de 20 pas (effectif final vérifié : 37).
