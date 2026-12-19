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

Exécution : 19 décembre 23 h 40 à 20 décembre 0 h 14 (`suite_k.py`, `compare_k.py`).

**1. Contrôle : confirmé.** Les relances de k = 1, 3, 4, 5 sont identiques aux simulations du
résultat 37 (0 cellule différente sur 31 colonnes communes, 4 464 lignes chacune). Dans le
neutre, `mange_oscille`, `mange_p2` et `mange_p3` sont à moins d'un point de la loi
uniforme ; `mange_part` y vaut 27 % (loi 22 % : l'état de fin d'hiver n'est pas tiré au
hasard).

**2. Lien action–rythme : confirmé pour la corrélation, réfuté de peu pour la règle.**
Corrélation de Spearman entre `mange_p2` et l'amplitude du rythme sur la cohorte : ρ = 0,65
(n = 82 populations, p < 0,0001 ; par k : 0,45 à k = 3, 0,52 à k = 1, 0,78 à k = 2, 0,89 à
k = 5 ; non définie à k = 4, où aucun agent n'a de période 2). Sur 22 populations dont
l'amplitude sur la cohorte atteint 30 points, 20 ont `mange_p2` ≥ 50 % ; les 2 autres (k = 2,
populations 10 et 12 : 45 et 43 %) mélangent des agents de période 2 et de période 3. La
mesure de l'action relie bien les attracteurs au comportement, là où `oscille` (l'état du
cerveau) n'y arrivait pas (ρ = 0,11 au résultat 36).

**3. Part de repas : réfutée de peu.** `mange_part` est à moins de 10 points de la part de la
cohorte pour 62 populations sur 82 (76 %, seuil 80 % ; écart médian 6,6 points). Les grands
écarts viennent des populations qui mangent presque sans arrêt : 99 à 100 % prédits pour les
vivants de fin d'hiver, 82 à 85 % dans la cohorte. Lecture après coup : la cohorte compte
aussi des agents tombés dans un attracteur où ils ne mangent plus, qui meurent avant la fin
de l'hiver et manquent donc aux vivants.

**4. Pas de baisse sur une cohorte fixe : confirmé.** « Baisse » dans 0 population, à tous les
k, y compris k = 1 (0 sur 24). Sur une cohorte fixe, les profils sont exactement périodiques
après le transitoire (par exemple k = 3, population 0 : 97, puis 13 et 92 en alternance
jusqu'au pas 24). Les « compte tard » des résultats 30 à 35 venaient donc de la composition
(agents qui meurent pendant l'hiver), comme le prédit la théorie.

**5. k = 2 comme k = 4 : réfuté.** 6 extinctions sur 24 (k = 3 : 5 ; Fisher p = 1). Les cycles
visibles sont bien sélectionnés chez les survivantes (43 % contre 3,7 % au neutre,
p = 0,0003), mais deux stratégies coexistent :
- **période 3** par des cycles de 3 (6 populations : 1, 5, 11, 13, 14, 17 ; `mange_p3` de 77 à
  95 %), et période 2 par des cycles de 4 (population 10) ;
- **manger presque sans arrêt** (10 populations, `mange_part` ≥ 93 %), comme à k = 1.
Le cycle établi est plus coûteux qu'à k = 3 : économie d'hiver 6 points contre 23
(p < 0,0001), perte 74 % contre 63 % (p = 0,0003).

**6. Pourquoi k = 4 tue : confirmé, avec une réserve.** Aux années 1 et 2, les 18 populations
qui s'éteignent ont 1,9 % de cerveaux à cycle visible, les 6 survivantes 29,1 %
(p < 0,0001). Mais à k = 2, avec aussi peu de cycles visibles les premières années (8 à 18 %
des cerveaux aux années 1 à 4), la plupart des populations survivent en mangeant sans arrêt.
La rareté des cycles visibles ne suffit donc pas à expliquer les extinctions de k = 4 : il
faut aussi que manger sans arrêt échoue, ce qui arrive à k = 4 et pas à k = 1 ou 2.
Différence observée (après coup, non testée) : aux années 2 et 3, à k = 4, 97 à 98 % des
agents bougent en hiver comme en été ; à k = 2, la part qui bouge en hiver baisse (90 puis
86 et 78 %). La cause n'est pas établie.

**7. Structure** : rien au seuil de 0,01.

**Périodes observées, selon k** (récapitulatif, `mange_p2` / `mange_p3` dans le régime
saisons, seconde moitié) : k = 1 : 24 / 2 % ; k = 2 : 3 / 27 % ; k = 3 : 70 / 0 % ; k = 4 :
0 / 54 % ; k = 5 : 44 / 29 %. Exactement ce que permet L / pgcd(L, k) : pas de période 3 à
k = 3, pas de période 2 à k = 4, période 2 à k = 2 seulement par des cycles de 4 (rares).

**Lecture** : la théorie des attracteurs prédit bien **quels rythmes** un cerveau de 3 nœuds
peut montrer à chaque k, et la mesure de l'action relie les génotypes au comportement
observé. Elle ne prédit pas, seule, **qui survit** : quand les cycles utiles sont rares, une
population peut aussi survivre en mangeant sans arrêt, selon k pour une raison qu'on n'a pas
établie. Une erreur de Claude est corrigée en passant : `multi_attracteurs` découle presque
de `cycle_absent` (l'état nul est toujours un point fixe) ; voir le journal des 4 et 5
nœuds, où une mesure corrigée est ajoutée.
