# 2026-12-20 — Moteurs relatifs : avancer, tourner à droite, tourner à gauche

Branche `moteurs-relatifs` (depuis `convergence`).

## Décision de Quentin (20 décembre, 10 h 42 et 10 h 54)

Repenser les moteurs et les capteurs, en commençant par les moteurs : un moteur pour
bouger et des moteurs pour changer de direction. Choix de Quentin : **un moteur « tourner à
droite » et un moteur « tourner à gauche »**, pour garder la symétrie sans aléatoire ;
**coût de 1 par moteur allumé**, comme aujourd'hui.

## Règle

`Corps(motors=("ingérer", "avancer", "droite", "gauche"))` remplace les quatre directions
absolues ; les directions absolues restent disponibles et inchangées.

- **Cap dans le corps** : nord, est, sud ou ouest. C'est un état de l'agent hors du SBN, que
  le cerveau ne voit pas.
- À chaque pas, les moteurs allumés au pas précédent agissent, **d'abord les virages, puis
  l'avance** : « droite » tourne le cap d'un quart de tour dans le sens des aiguilles d'une
  montre, « gauche » dans l'autre sens ; les deux ensemble s'annulent. « Avancer » déplace
  l'agent d'une case dans son cap (après le virage du même pas). L'agent peut donc repartir
  dans une autre direction en un seul pas, et faire demi-tour en deux.
- **Coût** : 1 par moteur allumé (ingérer, avancer, droite, gauche), plus l'entretien de 1 ;
  deux virages qui s'annulent coûtent quand même 2, comme nord et sud aujourd'hui.
- **Cap à la naissance** (proposition de Claude, non discutée par Quentin, à changer s'il le
  souhaite) : tiré au hasard pour chaque agent de départ et pour l'enfant à chaque division ;
  le parent garde le sien. Sans cela, une lignée partirait en bloc dans le même sens. Le
  hasard n'est tiré qu'avec ces moteurs : les simulations précédentes restent identiques.
- **Mesures** : « bouger » devient « avancer allumé » (déplacement réel) ; `dependance`
  reste l'avance après un échec moins l'avance après un repas ; la persistance (cosinus
  entre deux déplacements successifs) ne change pas. Nouvelles mesures par année :
  `tourner_ete`, `tourner_hiver` (part des pas où un moteur de virage est allumé),
  `dependance_virage` (virages après un échec moins après un repas : la signature d'une
  chimiotaxie de bactérie serait positive) et `chiralite` ((D − G) / (D + G) sur les virages
  nets de l'année : +1 si la population ne tourne qu'à droite, −1 qu'à gauche).

## Protocole

Monde de référence : rampe lente (été 300, hiver de 20 pas puis +1 par an jusqu'à 25, apport
800, division 100, hiver vide, impulsion), k = 3, cerveau de 3 nœuds, B = 2, **arcs de
perception −E, 0, +E** (le dernier choix de Quentin, résultat 40). Mutation par poids 1/96. Le
génome passe de 27 à 24 poids qui évoluent (3 arcs, 9 du cerveau, 12 lectures au lieu de 15).
Trois régimes (saisons, sans saisons, neutre à saisons), 24 populations de 300 agents,
62 ans. D'abord une simulation courte (2 600 pas) pour vérifier la viabilité.

Comparaisons : au résultat 40 (même monde, directions absolues) et au neutre (la loi). Tests
de permutation sur la seconde moitié, Fisher pour les extinctions ; lecture du rythme sur
cohorte fixe (`rythme.py`) ; vitesse de convergence (`convergence.py`).

## Hypothèses (écrites avant le code et avant toute simulation)

Repères du résultat 40, seconde moitié : persistance 0,72 (saisons), 0,41 (sans saisons),
0,89 (neutre) ; avance l'été (`bouger_ete`) 0,63.

1. **Viabilité** : pas de différence nette d'extinctions avec le résultat 40 (1 sur 24 ;
   Fisher p > 0,05).
2. **Stratégie d'hiver inchangée** : cycles visibles bien au-dessus du neutre, repas rythmés
   fréquents avec saisons et rares sans, pas de comptage sur cohorte fixe ; perte et économie
   d'hiver sans différence nette avec le résultat 40. Le changement porte sur le déplacement,
   pas sur la perception, et la contrainte « manger pour percevoir » reste.
3. **Les virages sont contre-sélectionnés** : dans ce monde, la nourriture arrive au hasard
   sur toutes les cases ; un virage coûte 1 et ne rapporte rien. Part des pas d'été avec un
   virage allumé, régime saisons : moins de la moitié de celle du neutre (où les moteurs sont
   gratuits).
4. **Persistance plus haute qu'avec les directions absolues** (p < 0,05, régime saisons) :
   avec un cap dans le corps, deux avances successives vont dans le même sens sauf virage ; si
   les virages deviennent rares (hypothèse 3), la persistance approche 1. Avec les directions
   absolues, l'oscillation du cerveau change souvent de direction (0,72).
5. **Coût d'hiver** : un pas d'hiver coûte encore environ 2 (entre 1,8 et 2,2), comme au
   résultat 41 : l'attente d'hiver est toujours la recherche d'été sur une case vide.
6. **Sans prédiction** : chiralité (une population se spécialise-t-elle d'un côté ?) et
   signe de `dependance_virage`.

## Résultat

Exécution : 20 décembre, 11 h 00 à 11 h 12 (`run.py --perception --relatif`, `rythme.py`),
puis `experiments/attracteurs/compare_relatif.py` et `experiments/convergence/convergence.py`.
Contrôle court (2 600 pas) avant : aucune extinction. Contrôles du code : les nouveaux tests
(virage puis avance, coût, cap des enfants, persistance d'une ligne droite) et l'empreinte de
l'ancienne configuration (arcs de perception et directions absolues), relevée avant les
modifications et inchangée.

**Extinctions** : 0 sur 24 dans chaque régime (résultat 40 : 1 ; Fisher p = 1,0).

**Régime saisons, seconde moitié** (directions absolues au résultat 40, moteurs relatifs, p) :

| mesure | directions absolues | moteurs relatifs | p |
|---|---|---|---|
| effectif en fin d'été | 285 | **338** | < 0,0001 |
| effectif en fin d'hiver | 103 | 92 | 0,22 |
| perte d'hiver | 63,4 % | **72,8 %** | 0,001 |
| économie d'hiver (manger) | 27,1 pts | **11,2 pts** | < 0,0001 |
| manger l'hiver | 62,9 % | 82,7 % | 0,0001 |
| avancer (bouger) l'été | 62,6 % | 47,6 % | 0,005 |
| persistance | 0,71 | **0,99** | < 0,0001 |
| cycle visible | 93,9 % | 96,0 % | 0,51 |
| repas rythmés (`mange_oscille`) | 85,1 % | **41,0 %** | < 0,0001 |
| arcs de perception non nuls | 74,6 % | **49,7 %** (loi 66,7) | < 0,0001 |
| agents sans aucun arc | 0,03 % | **8,2 %** (loi 3,7) | < 0,0001 |

**Virages** (saisons, sans saisons, neutre) : part des pas d'été avec un virage allumé 1,0 ;
0,3 ; 38,1 % (p < 0,0001) ; l'hiver 0,6 contre 34,6 %. Virages après un échec moins après un
repas : +0,9 point (neutre −7,0). Chiralité : aucune population ne se spécialise (|chiralité|
moyenne 10 % avec saisons, 9 % au neutre, p = 0,70 ; aucune au-dessus de 50 %, 13 à droite
et 11 à gauche) ; elle porte sur très peu de virages.

**Coût d'un pas d'hiver** (génotypes finaux, sur l'attracteur d'hiver) : 2,09 (médiane 2,00 ;
manger 0,68, moteurs de déplacement 0,41 par pas) contre 2,01 avec les directions absolues.

**Rythme sur cohorte fixe** : période 2 nette dans 1 population sur 24 (résultat 40 : 12 sur
23) ; aucune baisse.

**Deux sortes de populations** (seconde moitié, une ligne par population) :
- 11 populations **aveugles** : manger à 95-99 % des pas d'hiver, avancer un pas sur deux,
  pas de repas rythmés (`mange_oscille` ≤ 3 %, sauf une à 20 %), 2 à 37 % des agents sans
  aucun arc de perception, perte d'hiver 80 à 83 %, 57 à 66 survivants ;
- 12 populations **rythmées** (`mange_oscille` de 49 à 97 %) : perte de 50 à 74 %, 91 à 171
  survivants. Les meilleures (populations 17 et 21 : perte 51 et 50 %, 171 et 170
  survivants) font mieux que la moyenne du résultat 40 ;
- 1 population à part (11) : manger 91 %, avancer 25 % l'hiver, repas rythmés 20 %, perte
  61 %, 88 survivants, mais un été peu peuplé (226).

Corrélation entre les populations : repas rythmés et survivants d'hiver ρ = 0,93
(p < 0,0001) ; repas rythmés et arcs non nuls ρ = 0,56 (p = 0,004).

**Convergence** : le rythme se répand beaucoup plus lentement. Populations où plus de la
moitié des agents ont des repas rythmés, aux années 1, 6, 16, 36, 46 et 62 : 0, 6, 4, 6, 11,
13 sur 24 (résultat 40 : 2, 13, 18, 21, 21, 21 sur 23 ou 24). `mange_oscille` : T50 de 26 ans
(89 générations) contre 3 ; encore +11 points au dernier quart (p = 0,017). Les cycles
visibles, eux, sont en place en 12 ans. **La simulation n'est pas convergée** ; la
comparaison sur la seconde moitié est donc provisoire. 3,2 générations par an (2,5 au
résultat 40).

**Hypothèses** :
1. **Viabilité : confirmée** (0 extinction contre 1).
2. **Stratégie d'hiver inchangée : réfutée.** Les cycles visibles sont aussi fréquents
   (96 %), et il n'y a toujours ni comptage ni baisse, mais les repas rythmés sont deux fois
   moins fréquents (41 contre 85 %), l'économie d'hiver plus faible (11 contre 27 points) et
   la perte plus forte (73 contre 63 %). Nuance : l'effectif de fin d'hiver ne diffère pas
   nettement (92 contre 103, p = 0,22), parce que l'été est plus peuplé (338 contre 285). La
   moitié des populations reste longtemps sur une stratégie aveugle.
3. **Virages contre-sélectionnés : confirmée**, bien au-delà du seuil prévu (1 % contre
   38 %).
4. **Persistance plus haute : confirmée** (0,99 contre 0,71 ; sans saisons 0,99 contre 0,41).
5. **Coût d'hiver vers 2 : confirmée** (2,09).
6. **Sans prédiction** : pas de chiralité ; les virages sont presque indépendants du stimulus.

**Lecture.** Avec un cap dans le corps, aller tout droit ne demande rien au cerveau, et
les virages disparaissent : les agents marchent en ligne droite (persistance 0,99). Une
stratégie aveugle (manger à chaque pas, avancer un pas sur deux, sans tenir compte du
stimulus) récolte bien l'été et devient un piège durable pour la moitié des populations :
elle perd beaucoup en hiver, et les populations n'en sortent que lentement (de 6 à 13
populations au-dessus de 50 % de repas rythmés entre 36 et 62 ans). Hypothèse après coup, non testée : avec les
directions absolues, avancer en ligne droite demandait un moteur allumé en permanence,
alors que l'oscillation du cerveau, utile l'hiver, faisait aussi changer de direction ;
avec un cap, l'oscillation n'est plus nécessaire pour se déplacer, et la marche droite ne
pousse plus vers elle. Le stimulus sert moins (arcs moins nombreux qu'au hasard, 8 % d'agents
sans arc) : dans les populations aveugles, la perception s'efface. Sans saisons, au
contraire, le stimulus est très utilisé : « rester quand on est nourri, avancer sinon »
(dépendance 73 points).

**Limites** : simulation non convergée ; une graine ; la page montre la population 0
(rythmée) et la population 1 (aveugle).
