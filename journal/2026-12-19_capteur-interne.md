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

Exécuté le 19 décembre (`experiments/capteur_interne/run.py`, graine 0, 24 populations par
régime, 20 000 pas, 3 minutes ; aucune extinction). Moyenne ± écart-type entre
populations, seconde moitié. Figure : `experiments/capteur_interne/out/capteur_interne.png`.

| mesure | témoin | neutre | loi uniforme | p |
|---|---|---|---|---|
| effectif | 180 ± 6 | 400 | | < 0,0001 |
| bouger, stimulus 0 / 1 (%) | 96 / 43 | 57 / 86 | | < 0,0001 |
| dépendance au stimulus (points) | 52,7 ± 18,7 | −29,3 ± 8,1 | | < 0,0001 |
| persistance | 0,52 ± 0,15 | 0,87 ± 0,04 | | < 0,0001 |
| imagination (%) | 68,9 ± 27,4 | 64,5 ± 11,8 | 64,0 | 0,49 |
| PC de 1 nœud, poids (%) | 8,7 ± 9,6 | 11,3 ± 5,9 | 11,53 | 0,27 |
| PC de 2 nœuds, poids (%) | 11,5 ± 11,6 | 12,9 ± 6,4 | 11,53 | 0,64 |
| PC de 1 nœud, dynamique (%) | 34,4 ± 23,4 | 57,5 ± 7,8 | 57,47 | 0,0001 |
| PC de 2 nœuds, dynamique (%) | 23,7 ± 17,0 | 35,1 ± 8,2 | 34,79 | 0,0053 |
| PTBN (%) | 8,8 ± 9,8 | 9,0 ± 4,8 | 9,30 | 0,96 |
| PSBN (%) | 1,9 ± 2,4 | 2,8 ± 1,8 | 2,99 | 0,14 |

1. **Contrôle : tenu.** Aucune extinction ; le neutre est à la loi uniforme pour toutes
   les mesures de structure et pour l'imagination (écarts de moins de 1,4 point).
2. **Structure, question principale : tenue (résultat négatif).** Aucune partie contrôle
   lue sur les poids n'est enrichie (p = 0,27 et 0,64 ; moyennes même un peu plus basses
   que dans le neutre). Lues sur la dynamique, les PC sont **plus rares** que dans le
   neutre (34 % contre 58 %, p = 0,0001 ; 24 % contre 35 %, p = 0,0053) : comme dans
   l'ancienne version, la sélection donne des cerveaux plus intégrés que le hasard. Les
   valeurs du témoin sont très dispersées et en deux groupes : beaucoup de populations
   près de 0, quelques-unes à 20 ou 35 % (une lignée fixée qui a ou n'a pas la propriété).
3. **Imagination : réfutée.** 69 % contre 65 % au neutre (p = 0,49). Les 91 % du
   contrôle court ne se retrouvent pas. Au cours du temps (moyenne des 24 populations) :
   75 % à 500 pas, autour de 85 % de 2 000 à 8 000 pas, puis une baisse jusqu'à 65 % à
   20 000 pas, et toujours pas stabilisée. Entre populations, de 3 % à 100 % : chaque
   population fixe une lignée qui imagine ou non.
4. **Dépendance au stimulus : réfutée.** 52,7 points, au-dessus du seuil de 20, et du même
   ordre que l'ancien agent dans le même monde (43, résultat 16, autre graine). Le
   comportement « rester quand on est nourri, bouger sinon » revient : les agents bougent
   96 % du temps sans stimulus, 43 % avec. Au cours du temps : −1 point à 500 pas, 25 à
   2 000, 33 à 3 000, 49 à 5 000, environ 55 ensuite.

**Leçon sur le contrôle court.** Les deux populations de 3 000 pas ont trompé sur les deux
points vus (imagination et dépendance) : à 3 000 pas, la moyenne des 24 populations était
déjà à 33 points de dépendance, mais ces deux-là n'avaient pas encore basculé. Deux
populations de 3 000 pas suffisent à vérifier que la simulation tourne, pas à décrire le
comportement ; le comportement se met en place entre 2 000 et 8 000 pas.

## Limites

Une graine ; l'imagination et les mesures de structure ne sont pas stabilisées à 20 000
pas ; dispersion énorme de la structure entre populations, en deux groupes (une moyenne
résume mal ces distributions) ; tests non corrigés ; la comparaison avec l'ancien agent
est descriptive.

## Suites

- Le témoin positif artificiel, sur ces mesures (avantage donné aux agents à partie
  contrôle lue sur les poids), pour savoir quelle force d'avantage ce protocole détecte, et
  en combien de pas.
- La forme des distributions entre populations (deux groupes) suggère de regarder aussi la
  part des populations où la propriété est majoritaire, pas seulement la moyenne.
