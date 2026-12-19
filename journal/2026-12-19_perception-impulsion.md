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

## Résultat

(à compléter après l'exécution)
