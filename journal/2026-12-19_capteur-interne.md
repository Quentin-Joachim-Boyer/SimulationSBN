# Capteur dans le cerveau : témoin de la nouvelle version

Écrit avant de lancer l'expérience ; « Résultat » est rempli après.

## Pourquoi

Quentin (19 décembre) : le capteur doit être un nœud du cerveau. Le cerveau peut créer des
sensations, mais un stimulus extérieur l'emporte de loin sur ce que le cerveau produit
seul. Dans l'ancienne version, le capteur ne lisait rien du cerveau : chaque agent avait,
par construction, une partie contrôle (le capteur) et une partie opérative (le cerveau),
et le capteur était donc sorti des mesures. Ici la séparation devient un trait qui évolue.
Règle complète : `SIMULATION.md`, section 15. Décisions de Quentin : stimulus absent, le
cerveau décide ; les moteurs lisent aussi le capteur ; PC lues sur les poids (définition)
et sur la dynamique (à côté) ; toutes les PC comptées ; configuration minimale, **cerveau
de 3 nœuds dont le capteur** ; **B = 2** (borne du stage en dimension 3, poids du
stimulus E = 7) ; **k = 3** (le stimulus atteint les nœuds internes avant le pas suivant ;
Quentin note qu'un temps de réponse court donnerait un sens à une notion de réflexe, à
explorer plus tard).

Cette expérience établit le **témoin** de la nouvelle version : ce que la sélection fait
dans le monde de référence, comparé au neutre et à la loi uniforme. Elle précède le témoin
positif artificiel (avantage donné aux agents à partie contrôle), qui sera défini sur ces
mesures.

## Code

`Corps(capteur_interne=True)` ; `step_brains_interne`, `stimulus_strength` (monde.py) ;
`CerveauClassifier` (structure.py). Tests : `tests/test_capteur_interne.py` (stimulus
dominant, imagination et persistance du capteur sans stimulus, ancien capteur comme cas
particulier, réflexes, trois pas d'agent, bilan d'énergie exact, classement identique à
l'ancien sur les mêmes matrices, loi uniforme exacte retrouvée). L'ancienne version est
inchangée (les 119 tests existants passent).

## Protocole

Monde de référence (`Monde(divide_at=40)`), agent : cerveau (s, c1, c2), cinq moteurs
lecteurs retardés, k = 3, poids dans [−2, 2], mutation 0,5, 300 génotypes uniformes.
Régimes : **témoin** et **neutre** (`neutral=True`). 24 populations par régime, 20 000 pas,
graine 0, fenêtres de 100 pas, une valeur par population (moyenne de la seconde moitié),
test par permutation (20 000, bilatéral, p < 0,01), non corrigé.

Mesures : celles de la référence (effectif, comportement selon le **stimulus**,
dépendance au stimulus, persistance), la structure du cerveau sur la face « stimulus
absent » (PC de 1 et de 2 nœuds lues sur les poids et sur la dynamique, PTBN, PSBN), et
**imagination** : part des agents dont c1 ou c2 a un poids positif vers le capteur (le
cerveau peut alors allumer le capteur sans stimulus). Loi uniforme (B = 2) : PC lues sur
les poids 11,53 % chacune, PTBN 9,30 %, PSBN 2,99 %, imagination 64 %.

## Contrôle démographique (vu avant d'écrire les hypothèses)

2 populations par régime, 3 000 pas : aucune extinction ; 179 agents (témoin), 402
(neutre). **Ce contrôle a déjà montré** une imagination de 91 % dans le témoin (67 % au
neutre), et des agents qui bougent presque toujours, stimulus présent ou absent
(dépendance au stimulus −3 points). Les hypothèses 3 et 4 portent sur ces deux points :
elles ne sont donc pas des prédictions à l'aveugle, et je le signale.

## Hypothèses (Claude)

1. **Contrôle** : aucune extinction ; le neutre reste proche de la loi uniforme pour
   l'imagination et la structure (sinon le masque des poids ou la borne seraient faux).
2. **Structure, la question principale** : aucune partie contrôle lue sur les poids n'est
   enrichie par rapport au neutre (p ≥ 0,01 pour les PC de 1 et de 2 nœuds), comme dans
   tous les mondes testés jusqu'ici. Réfutation : un enrichissement à p < 0,01. Le contrôle
   court (2 populations) montrait des PC de 1 nœud à 25 % contre 13 %, mais avec une
   dispersion énorme ; je ne change pas la prédiction.
3. **Imagination (vue dans le contrôle)** : plus fréquente que dans le neutre (p < 0,01) à
   20 000 pas. Je n'ai pas d'explication à l'avance ; une lecture possible est qu'un
   capteur allumé par le cerveau rend le comportement indépendant du stimulus.
4. **Dépendance au stimulus (vue dans le contrôle)** : inférieure à 20 points à 20 000 pas,
   contre 43 pour l'ancien agent dans le même monde (résultat 16, comparaison descriptive,
   d'autres graines). Réfutation : 20 points ou plus.

## Résultat

(à compléter après l'exécution)
