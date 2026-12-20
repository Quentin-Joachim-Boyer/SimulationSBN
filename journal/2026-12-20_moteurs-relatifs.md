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
