# Perception en impulsion

Écrit avant l'exécution ; « Résultat » est rempli après.

## Pourquoi (discussion avec Quentin, 19 décembre après-midi)

Jusqu'ici, un stimulus présent tient le capteur allumé pendant les trois pas internes :
c'est un forçage, qui change le réseau (deux faces, « stimulus absent » et « stimulus
présent ») et constitue en lui-même un contrôle imposé de l'extérieur. Quentin propose de
modéliser aussi un stimulus court : le biais de la perception n'agit qu'au premier des k
pas internes. Les deux approches se défendent (récepteurs toniques et phasiques ; la
température est plutôt un contrôle, même si « j'ai froid » se ressent vivement de façon
ponctuelle). Notre capteur dit « mon énergie vient de monter » : un événement, plutôt
phasique.

Décisions de Quentin :
- un **biais qui s'active** plutôt qu'une réécriture de l'état du cerveau (le biais se
  modélise par un nœud extérieur, on reste dans le formalisme des SBN) ;
- **trois types de nœuds**, chacun avec ses règles de poids : le nœud de perception e,
  écrit par le monde (sa nature d'interface le justifie), sans arc entrant, relié au
  cerveau par un seul arc e → s de poids fixe E = 7 (dominant) ; le cerveau (s, c1, c2),
  poids qui évoluent dans [−2, 2] ; les moteurs. Changer les règles de poids de e
  permettra plus tard de mettre une plus grande partie du cerveau sous influence ;
- gradualité par la durée (plus le signal est fort, plus il dure) : Quentin et Claude
  sceptiques, laissée de côté.

## Règle

`Corps(..., forcage=d)` : quand le stimulus est présent, le monde tient e allumé pendant
les d premiers pas internes sur k = 3. d = 3 (ou rien) : la règle d'origine (contrôle) ;
**d = 1 : impulsion**. Avec d = 1, le capteur est allumé à la fin du premier pas interne,
quoi que fasse le cerveau ; ensuite le cerveau évolue seul. Les moteurs lisent le cerveau
avec un pas interne de retard : l'action lue à la fin du pas dépend de l'état après le
deuxième pas interne, où le capteur n'est plus forcé. Un réflexe doit donc passer par un
relais (s → c1 → moteur) ou par un capteur qui reste allumé.

Tests (152) : d = 3 redonne exactement la règle d'origine ; d = 1 n'agit qu'au premier pas
interne (cerveau et moteurs recalculés à la main) ; valeurs interdites refusées.

## Protocole

Le résultat 19, en ne changeant que d (`experiments/impulsion/run.py`) : témoin
(`Monde(divide_at=40)`, sans saisons) et neutre, capteur dans le cerveau, B = 2, k = 3,
mutation par poids (1/96, deux copies), 24 populations, 20 000 pas, graine 0, **mêmes flux
de nombres aléatoires qu'au résultat 19** (mêmes populations au départ).

Le résultat 19 est relancé (`experiments/mutation_poids/run.py`) pour ajouter une mesure,
avec contrôle que ses effectifs sont identiques à ceux de décembre (la durée du forçage par
défaut ne change rien).

Nouvelle mesure, **boucles** : part des nœuds du cerveau qui ont une boucle positive sur
eux-mêmes (un nœud allumé tend à le rester, une mémoire possible). Loi uniforme : 2/5 =
40 %.

Comparaisons : témoin contre neutre, dans chaque règle (script du résultat 19) ; témoin en
impulsion contre témoin en contrôle (`experiments/impulsion/compare.py`), à génération
égale (G* = la plus petite génération finale des deux témoins) et à pas égal ; permutations,
p < 0,01.

Test de 2 populations sur 1 000 pas fait avant ce journal, pour vérifier le code
seulement (boucles 55 % contre 40 % au neutre, sur 2 populations ; pas une mesure).

## Hypothèses (Claude)

1. **Contrôle.** Le neutre est le même dans les deux règles pour la structure (le cerveau
   n'y a aucun effet sur la survie ; mêmes flux) ; neutre à la loi uniforme, boucles 40 %.
2. **Viabilité.** Aucune extinction dans le témoin en impulsion.
3. **Comportement.** La dépendance au stimulus du témoin en impulsion est plus forte que
   celle du neutre (p < 0,01), mais **plus faible qu'en contrôle** (57 à 60 points au
   résultat 19 ; p < 0,01) : le stimulus ne dure qu'un pas interne.
4. **Mémoire.** Les boucles positives sont plus fréquentes dans le témoin en impulsion que
   dans le neutre et que dans le témoin en contrôle (p < 0,01) : pour que le stimulus
   atteigne les moteurs, le réseau doit le retenir. Peu confiant (un relais par c1 ou c2
   suffit, sans boucle).
5. **Structure.** Pas de prédiction de sens, ni contre le neutre ni contre le contrôle (au
   résultat 19 : appauvrissement des PC contre le neutre) ; je rapporterai les différences
   quel que soit leur sens.

## Résultat (résultat 23)

Exécution : environ 3 minutes par règle. Résultat 19 relancé : **effectifs identiques** à
ceux de décembre (la durée du forçage par défaut et la nouvelle mesure ne changent rien).
Impulsion : **aucune extinction** (témoin 154 à 205 agents, neutre 388 à 416). Générations à
20 000 pas : témoin 304 ± 56 en impulsion contre 330 ± 27 en contrôle ; neutre 202 dans les
deux. Sélection purifiante : 0,151 mutation par génération en impulsion, 0,138 en contrôle
(0,255 au neutre).

Témoin contre neutre, dans chaque règle, à génération égale (G* = 187,3, fenêtre
[94 ; 187]) :

| mesure | contrôle : témoin / neutre | p | impulsion : témoin / neutre | p |
|---|---|---|---|---|
| dépendance au stimulus (points) | 57,3 / −27,6 | < 0,0001 | 16,5 / −12,4 | < 0,0001 |
| persistance | 0,46 / 0,88 | < 0,0001 | 0,62 / 0,90 | < 0,0001 |
| imagination (%) | 79,3 / 63,1 | 0,013 | 80,5 / 63,1 | 0,0070 |
| boucles positives (%) | 24,1 / 38,9 | 0,0002 | 39,3 / 38,9 | 0,93 |
| PTBN (%) | 4,1 / 9,9 | 0,0005 | 7,9 / 9,9 | 0,37 |
| PSBN (%) | 0,7 / 3,6 | < 0,0001 | 1,1 / 3,6 | 0,0007 |
| PC dynamique de 1 nœud (%) | 37,9 / 58,1 | 0,0013 | 34,2 / 58,1 | 0,0004 |
| PC dynamique de 2 nœuds (%) | 12,1 / 35,9 | < 0,0001 | 22,8 / 35,9 | 0,036 |
| PC de 1 nœud, poids (%) | 6,1 / 12,9 | 0,019 | 6,0 / 12,9 | 0,0031 |
| PC de 2 nœuds, poids (%) | 4,0 / 11,8 | < 0,0001 | 10,6 / 11,8 | 0,77 |

Témoin en impulsion contre témoin en contrôle (`compare.py`, G* = 198,6, fenêtre
[99 ; 199]) : dépendance 18,0 contre 58,2 (p < 0,0001) ; boucles 39,0 contre 23,8
(p = 0,0030 ; 0,021 à pas égal) ; persistance 0,61 contre 0,46 (p = 0,0026) ; **aucune
mesure de structure ne diffère au seuil de 0,01** (PC de 2 nœuds par les poids 10,4 contre
4,1, p = 0,061 ; PTBN 7,7 contre 4,6, p = 0,20). Les deux neutres ont exactement la même
structure (p = 1), mais pas le même comportement (dépendance −12 contre −28), puisque le
cerveau réagit autrement au stimulus.

Hypothèses :
1. **Contrôle : confirmée** (neutres de même structure, à la loi uniforme ; boucles 39 %).
2. **Viabilité : confirmée** (aucune extinction).
3. **Dépendance plus forte que le neutre, plus faible qu'en contrôle : confirmée**
   (16 à 24 points contre 57 à 60).
4. **Plus de boucles positives que le neutre et que le contrôle : réfutée.** L'impulsion en
   a autant que le neutre ; c'est le **contrôle qui les appauvrit** (24 % contre 39 %).
5. **Structure** (sans prédiction) : en impulsion, l'appauvrissement du PTBN et de la PC de 2
   nœuds lue sur les poids, net en contrôle, disparaît (p ≥ 0,37 contre le neutre) ; la PSBN,
   les PC dynamiques et la PC de 1 nœud par les poids restent appauvries. Mais la
   comparaison directe des deux témoins ne franchit pas le seuil (p = 0,061 et 0,20) : un
   indice, pas un résultat.

Analyse décidée après coup (`boucles.py`, populations au pas 20 000) : boucle positive nœud
par nœud, contrôle contre impulsion : **capteur s 17,8 contre 19,2 %** (rare dans les deux
règles, p = 0,86 : le capteur ne doit pas rester allumé seul) ; **c1 17,6 contre 46,2 %**
(p = 0,0095) ; c2 45,2 contre 56,8 % (p = 0,35). c1 et c2 jouent des rôles symétriques et
chaque population fixe presque l'un ou l'autre (écarts-types de 27 à 43) : la lecture
robuste est que les nœuds internes gardent plus souvent une boucle en impulsion (52 % en
moyenne pour c1 et c2, contre 31 % en contrôle), ce qui va dans le sens d'un relais qui
retient l'impulsion, sans le prouver.

Visualisation : la page de travail rejoue la population 0 du témoin en impulsion (effectif
final vérifié : 169 ; le contrôle interne de la page, qui recalcule chaque trajectoire du
cerveau avec le stimulus au seul premier pas interne, passe).
