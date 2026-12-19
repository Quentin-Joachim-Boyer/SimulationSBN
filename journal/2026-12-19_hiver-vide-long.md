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

## Résultat

(à compléter après l'exécution)
