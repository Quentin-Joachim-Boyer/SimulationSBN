# Fin de l'analyse sur k : mesure de l'action, cohorte fixe, k = 2

Écrit avant l'exécution (19 décembre, 23 h 50) ; « Résultat » est rempli après. Demande de
Quentin : finir l'analyse sur k avant de passer à 4 et 5 nœuds.

## Ce qui restait ouvert après les résultats 36 et 37

1. `oscille` regarde l'état du cerveau, pas l'action : un cerveau peut parcourir un cycle en
   mangeant à chaque pas. Le lien attracteurs → rythme n'est donc établi que dans un sens
   (résultat 36 : ρ = 0,11).
2. Les lectures « compte » et « compte tard » mélangent des agents qui meurent pendant
   l'hiver : une baisse peut venir de qui meurt (résultats 21 à 37). La théorie (section 17)
   dit qu'un agent seul ne peut pas baisser après son transitoire ; il faut le montrer sur
   les données, sans l'effet des morts.
3. k = 4 (2,6 % de cerveaux à cycle visible sous la loi uniforme) tue 18 populations sur 24 ;
   la prédiction n'a été testée que sur un k « défavorable ». k = 2 (3,3 %) est un second
   test, écrit d'avance.
4. À k = 1, un pas de retard de lecture des moteurs fausse la lecture du rythme
   (résultat 37). Pas de nouvelle simulation pour ce point : c'est une limite notée.

## Nouvelles mesures et lectures

- **Mesures de l'action** (`simsbn.attracteurs.ACTION_KINDS`, relevées chaque année à la fin
  de l'hiver) : depuis l'état actuel du cerveau, sans stimulus, la suite du moteur
  « ingérer » à la fin de chaque pas du milieu, une fois l'attracteur atteint, calculée
  exactement à partir du génotype. `mange_oscille` : elle n'est pas constante ;
  `mange_part` : part des pas où l'agent mange ; `mange_p2`, `mange_p3` : sa plus petite
  période vaut 2, ou 3. Testé contre la boucle de la simulation (n = 3, 4, 5 ; k = 1 à 4).
  Loi uniforme (cerveau et moteur au hasard, 100 000 agents) : `mange_oscille` 6,5 / 1,2 /
  5,9 / 1,0 / 6,5 % pour k = 1 à 5 ; `mange_p2` 5,2 / 0,2 / 5,5 / 0,0 / 5,2 % ; `mange_p3`
  0,9 / 0,9 / 0,0 / 1,0 / 1,0 % ; `mange_part` 22 % partout.
- **Cohorte fixe** (`rythme.py`) : ne garder que les suites sans stimulus qui atteignent 24
  pas avec l'agent vivant ; chaque pas depuis le stimulus compte alors les mêmes agents.
  Lecture fixée ici : « baisse » si la part qui mange aux pas 17 à 20 est inférieure d'au
  moins 10 points à celle des pas 5 à 8 ; amplitude du rythme de période 2 (pas 1 à 8,
  pairs moins impairs) sur la cohorte.
- **Sauvegarde** des génotypes et des états finaux de chaque population
  (`<stem>_final.npz`), pour des analyses sans relancer.

## Protocole

La rampe lente du résultat 35 (été 300, hiver de 20 pas puis +1 par an jusqu'à 25, apport
800, impulsion, mutation 1/96, 24 populations, trois régimes, 62 années) à k = 3, 4, 5 et 1,
relancés avec les nouvelles mesures, et **k = 2**, nouveau. Comparaisons :
`experiments/attracteurs/compare_k.py` (étendu) et `experiments/attracteurs/suite_k.py`
(lien action–rythme, cohorte, extinctions à k = 4).

Visualisation (choix fixé d'avance) : k = 2, la première population vivante.

## Hypothèses (Claude)

1. **Contrôle.** Les relances (k = 1, 3, 4, 5) sont identiques aux simulations du résultat
   37 sur toutes les colonnes communes. Dans le neutre, `mange_oscille` et `mange_p2` à
   quelques points de la loi uniforme.
2. **Lien action–rythme** : sur toutes les populations vivantes du régime saisons (cinq
   valeurs de k réunies), corrélation de Spearman d'au moins 0,6 entre `mange_p2` (dernière
   année) et l'amplitude du rythme sur la cohorte ; toute population dont l'amplitude sur la
   cohorte est d'au moins 30 points a `mange_p2` ≥ 50 %.
3. **Part de repas** : pour au moins 80 % des populations vivantes du régime saisons,
   `mange_part` (dernière année) est à moins de 10 points de la part qui mange aux pas 5 à 20
   de la cohorte.
4. **Pas de baisse sur une cohorte fixe** à k = 2, 3, 4, 5 : « baisse » dans 0 population
   (le plus long transitoire possible, ⌈7 / k⌉ pas, finit avant le pas 5). Réserve : une
   période de 5 ou 7 pas pourrait faire différer deux fenêtres de 4 pas ; c'est rare sous la
   loi uniforme. À k = 1, pas de prédiction (transitoire jusqu'à 7 pas, plus le retard).
5. **k = 2 comme k = 4** : au moins 12 extinctions sur 24 (Fisher contre k = 3, p < 0,01) ;
   chez les survivantes, `cycle_visible` bien au-dessus du neutre (p < 0,01).
6. **Pourquoi k = 4 tue** : à k = 4, les populations qui s'éteignent ont, aux années 1 et 2,
   moins de cerveaux à cycle visible que celles qui survivent (permutation, p < 0,05).
7. **Structure** : pas de prédiction.

## Résultat

(à compléter après l'exécution)
