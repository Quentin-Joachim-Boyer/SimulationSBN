# Hiver vide prolongé à 100 000 pas

Écrit avant l'exécution ; « Résultat » est rempli après.

## Pourquoi

Demande de Quentin : pousser la simulation plus loin, d'autres comportements pouvant
apparaître, puisque celui du résultat 21 ne semble pas optimal.

Ce qui est sous-optimal à 20 022 pas (résultat 21) : l'économie d'hiver est surtout un
réflexe (après un stimulus à 0, l'agent mange environ une fois sur deux, en hiver comme en
été) ; **en hiver, 77 % des agents bougent encore**, alors qu'aucune case n'a de nourriture
(chaque moteur de direction coûte 1) ; l'économie monte encore à la fin (figure du résultat
21). Le meilleur comportement n'est pas évident : l'agent ne sent l'été revenir qu'en
essayant de manger, donc ne jamais manger en hiver ferait rater le début de l'été ; mais
bouger en hiver ne sert à rien.

## Protocole

Mêmes 24 populations par régime, même graine, même monde que le résultat 21 (été 80 pas,
hiver vide de 14 pas, division à 100), prolongées à 1 064 années de 94 pas, soit 100 016
pas : les 20 022 premiers pas sont identiques. `experiments/saisons_interne/run.py --vide
--hiver 14 --division 100 --years 1064` (sorties `out/hiver_vide_14_division_100_100016pas.*`).
Comparaisons du script : à pas égal (seconde moitié, pas 50 000 à 100 000) et à génération
égale (le neutre atteignait 29 générations à 20 022 pas, attendu vers 145). Puis l'analyse
réflexe ou mémoire (`experiments/hiver_vide/memoire.py --years 1064`) sur les 2 000 derniers
pas des populations survivantes ; **lecture principale : en hiver seulement** (mêmes agents
d'une classe à l'autre), avec la même règle : « compte » si la part qui mange baisse d'au
moins 10 points de « 1 à 2 » à « plus de 10 » pas depuis le dernier stimulus à 1.

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction dans les régimes sans saisons et neutre ; neutre à la loi
   uniforme.
2. **Extinctions.** Au plus 2 des 14 populations encore vivantes au pas 20 022 s'éteignent
   (elles grossissent).
3. **L'économie d'hiver continue de monter** : au moins 30 points en moyenne à pas égal
   (seconde moitié), contre 20 dans la seconde moitié des 20 022 pas. Réfutation : moins de
   30.
4. **On cesse de bouger en hiver** : déplacement hiver moins été inférieur à −20 points à pas
   égal, plus bas que le neutre (p < 0,01). C'est l'amélioration la plus évidente ; peu
   confiant quand même (bouger au début de l'été aide à retrouver la nourriture).
5. **Le comptage apparaît** : en hiver seulement, « compte » pour au moins la moitié des
   populations qui économisent (3 sur 10 au pas 20 022). Peu confiant.
6. **Structure.** Pas de prédiction de sens contre le neutre. Le PTBN plus fréquent avec
   l'hiver vide (12 % contre 5 % sans saisons au résultat 21, p ≥ 0,29) : je prédis qu'il ne
   devient pas significatif contre sans saisons (p ≥ 0,01).

## Résultat (résultat 22)

Exécution : 17 minutes (72 populations, 100 016 pas). Les 20 022 premiers pas sont ceux du
résultat 21 (mêmes extinctions jusque-là).

**Pas d'autre comportement : une convergence.** 12 des 13 populations survivantes finissent
avec le même comportement (moyennes des 100 dernières années) :

| pop. | économie au pas 20 022 → à la fin | mangent été / hiver | bougent été / hiver | effectif |
|---|---|---|---|---|
| 1, 4, 5, 12, 13, 14, 20, 22 | 31 à 39 → 33 à 40 (plateau) | 89 à 94 / 51 à 60 % | 51 à 88 / 47 à 58 % | 71 à 113 |
| 7, 11, 17 (rattrapent) | 18, 10, 0 → 37, 34, 35 | 89 à 93 / 52 à 58 % | 52 à 57 / 46 à 54 % | 95 à 115 |
| 8 (rattrape à moitié) | 0 → 21 | 95 / 75 % | 53 / 70 % | 99 |
| 16 (rien) | 0 → 0 | 100 / 99 % | 96 / 98 % | 13 |
| 15 | éteinte au pas 72 098 | | | |

L'économie de ceux qui l'avaient déjà au pas 20 022 n'a plus bougé pendant 80 000 pas
(200 à 300 générations) : un plateau vers 35 points. Les autres l'ont rejoint. Le
déplacement a baissé **en été** (de 88 à 66 % en moyenne) autant qu'en hiver : les agents
bougent environ une fois sur deux toute l'année.

Tableau du script (saisons / sans saisons / neutre) :

| mesure | génération égale [70 ; 139] | p (neutre) | pas égal, 2e moitié | p (neutre) |
|---|---|---|---|---|
| économie d'hiver (points) | 25,8 ± 13,0 / — / 5,5 | < 0,0001 | 29,3 ± 12,9 / — / 5,4 | < 0,0001 |
| bouger, hiver − été (points) | −6,0 / — / −14,4 | 0,0051 | −3,3 / — / −14,3 | 0,0001 |
| bouger en été (%) | 71,6 / 54,5 / 73,7 | | 65,9 / 57,2 / 73,8 | |
| PTBN (%) | 17,6 / 6,5 / 9,0 | 0,20 (sans : 0,10) | 9,5 / 8,9 / 9,0 | 0,92 |
| PC de 2 nœuds, poids (%) | 11,5 / 6,6 / 12,5 | 0,84 | 18,5 / 9,7 / 12,4 | 0,20 (sans : 0,12) |
| PC de 1 nœud, poids (%) | 16,8 / 4,3 / 11,8 | 0,40 (sans : 0,023) | 13,7 / 8,4 / 11,5 | 0,61 |

Aucune mesure de structure ne diffère au seuil de 0,01, ni contre le neutre ni contre sans
saisons. La PC de 2 nœuds lue sur les poids monte vers 20 à 25 % entre les générations 150
et 350 dans le régime saisons (figure), comme au résultat 20, mais très dispersée (p ≥ 0,12).

Réflexe ou mémoire, **en hiver seulement** (lecture principale), 12 populations qui
économisent : « compte » pour 1, 4, 7 et 22 ; réflexe pour 5, 8, 17 et 20 ; « monte » pour
11, 12, 13 et 14. Mais les courbes de 1, 7 et 22 oscillent (53, 36, 61, 36 % pour la 1) : la
règle à deux classes lit une phase de l'oscillation, pas un comptage. Seule la population 4
baisse vraiment (76 % juste après l'échec, puis 53 % dès le troisième pas, sans plus
bouger) : une mémoire de deux pas, pas un compte de l'hiver.

Hypothèses :
1. **Contrôle : confirmée** (aucune extinction hors du régime saisons, neutre à la loi
   uniforme, écarts ≤ 0,9 point).
2. **Extinctions : confirmée** (une de plus, la 15, au pas 72 098).
3. **L'économie continue de monter : réfutée de peu** (29,3 points à pas égal, seuil 30) ;
   par population, plateau vers 35 points ; la hausse de la moyenne vient des populations
   qui rattrapent.
4. **On cesse de bouger en hiver : réfutée**, et dans l'autre sens que le neutre : les
   agents bougent presque autant en hiver qu'en été (−3 points), mais moins qu'avant toute
   l'année.
5. **Le comptage apparaît : réfutée** (au plus 1 population sur 12).
6. **PTBN non significatif contre sans saisons : confirmée** (p = 0,92 à pas égal ; pic
   passager vers 23 % autour de la génération 120).

Lecture : la stratégie trouvée est « après un gain, manger ; après un échec, manger et
bouger environ une fois sur deux » (une oscillation du cerveau), la même en été et en hiver.
L'économie d'hiver n'en est qu'une conséquence : l'hiver est une longue suite d'échecs. Elle
est stable depuis 200 à 300 générations et la plupart des populations y convergent : soit un
optimum local, soit la limite d'un cerveau de 3 nœuds dont un est le capteur (pour arrêter
de manger après 4 ou 5 échecs, il faut une dynamique qui compte jusqu'à 5, ce que deux nœuds
libres permettent difficilement). Pour distinguer les deux : une épreuve contrôlée sur les
génotypes (suite de stimulus 1, 0, 0, 0…), et un cerveau plus grand.

Visualisation : la page de travail rejoue la population 1 sur 100 016 pas, en cinq scènes
(départ, pas 2 000, pas 19 700, pas 50 008, fin ; effectif final vérifié : 72).
