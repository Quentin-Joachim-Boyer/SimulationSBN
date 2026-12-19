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

## Résultat (résultat 33)

Exécution : 6 minutes. **8 extinctions sur 24** (10 au résultat 31), aucune ailleurs ;
**toutes aux deuxième et troisième hivers** (pas 1 350 et 1 675) : toutes les populations
passent le premier hiver.

| mesure | premier été 300 (résultat 31) | premier été 1 000 |
|---|---|---|
| fin du premier été (toutes les populations) | 117 (vivantes à la fin) | 178 (91 % du régime sans saisons au même pas, 196) |
| perte au premier hiver | 90 % | **89 %** |
| extinctions | 10 sur 24 (années 1 à 6) | 8 sur 24 (années 2 et 3) |
| cycle établi : fin d'été, perte d'hiver | 291, 67 % | 285, 67 % (p ≥ 0,77) |
| diversité, comportement, structure | | aucune différence (p ≥ 0,60) |

Cycle des 16 survivantes : année 1, 193 agents en fin d'été, 21 en fin d'hiver (89 % de
pertes) ; année 2, 119 puis 32 ; année 6, 181 puis 45 ; année 62, 303 puis 101 (67 %).

Rythme pas à pas en hiver (16 populations vivantes) : « compte » 0 sur 16, « compte tard » 0
sur 16 ; amplitude du rythme inférieure à 30 points dans 8 sur 16.

Hypothèses :
1. **Contrôle : confirmée.**
2. **Fin du premier été à au moins 70 % du régime sans saisons au même moment : confirmée**
   (91 %) ; mais le régime sans saisons n'a lui-même que 196 agents au pas 1 000, loin de sa
   limite (314) : 1 000 pas ne suffisent pas à atteindre la limite des ressources.
3. **Premier hiver d'au plus 75 % de pertes : réfutée** (89 %).
4. **Au plus 5 extinctions : réfutée** (8) ; elles sont seulement repoussées aux hivers 2 et 3.
5. **Cycle établi inchangé : confirmée.**
6. **Pas de comptage : confirmée.**
7. **Structure** : rien.

Lecture : la taille de la population et le temps passé en été ne protègent pas du premier
hiver. L'été sélectionne des agents qui mangent et bougent sans arrêt, ce qui est le pire
comportement l'hiver ; un été plus long en sélectionne simplement davantage. Le premier
hiver est un filtre sur le comportement d'hiver, que l'été ne peut pas préparer : il tue
toujours près de 90 % des agents, puis les deuxième et troisième hivers achèvent les
populations les moins armées. Ce n'est pas un problème de démarrage au sens d'une population
trop petite.

Visualisation : la population 0 (effectif final vérifié : 162), avec une scène de plus pour
le premier hiver (départ, hiver 1, hiver 7, hiver 61). Correction faite en route : le
calendrier des scènes était calculé avant que l'expérience soit configurée, ce qui ignorait
le premier été allongé.
