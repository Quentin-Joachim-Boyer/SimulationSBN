# Une première année plus longue (premier été de 1 000 pas), été 300, hiver 25

Écrit avant l'exécution ; « Résultat » est rempli après.

## Pourquoi

Aux résultats 31 et 32, le premier hiver (pas 300) tue environ 90 % des agents des
populations qui survivent, et 7 à 10 populations sur 24 s'éteignent dans les six premières
années. À la fin du premier été, les populations n'ont qu'environ 117 agents sur environ 314
possibles (régime sans saisons) : le premier hiver frappe une population encore petite,
tirée au hasard et à peine adaptée à l'été. Décision de Quentin : une première année plus
longue.

## Règle

`Monde(premier_ete=1000)` : le premier été dure 1 000 pas au lieu de 300 ; ensuite, les
années sont inchangées (300 pas d'été puis 25 d'hiver). Le premier hiver tombe donc au pas
1 000 au lieu de 300. Le régime neutre à saisons suit le même calendrier ; le régime sans
saisons n'est pas touché. Test : calendrier vérifié pas à pas.

## Protocole

Le résultat 31 (été 300, hiver vide 25, apport 800, coûts de 1, limite 5, division à 100,
impulsion, mutation 1/96, mêmes populations au départ, 24 populations, trois régimes), avec
un premier été de 1 000 pas ; même nombre d'années (62), soit 20 850 pas.
`run.py --vide --ete 300 --hiver 25 --division 100 --impulsion --apport 800 --premier-ete 1000`.
Comparaison avec le résultat 31 (`compare_premier.py`) : effectif à la fin du premier été,
perte au premier hiver, extinctions, cycle établi (seconde moitié des années), diversité,
structure ; rythme pas à pas avec les lectures fixées d'avance.

Visualisation (choix fixé d'avance) : la première population vivante ; scènes calées sur
l'hiver, avec en plus une scène pour le premier hiver (départ, hiver 1, un hiver vers le
pas 2 000 après le premier, dernier hiver).

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction dans les régimes sans saisons et neutre.
2. **Fin du premier été** : effectif d'au moins 70 % de celui du régime sans saisons au même
   moment.
3. **Premier hiver moins meurtrier** : perte d'au plus 75 % (90 % au résultat 31), sur toutes
   les populations.
4. **Moins d'extinctions** : au plus 5 sur 24 (10 au résultat 31).
5. **Cycle établi inchangé** : effectif de fin d'été et perte d'hiver sans différence nette
   avec le résultat 31 (p ≥ 0,01).
6. **Pas de comptage** (« compte » ou « compte tard » dans moins d'un quart des populations
   vivantes).
7. **Structure.** Pas de prédiction de sens.

## Résultat

(à compléter après l'exécution)
