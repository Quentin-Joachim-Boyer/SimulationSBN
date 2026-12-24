# 2026-12-24 — Le taux de mutation : plus de populations trouvent-elles la conduite X ?

Branche `mutation` (depuis `balayage`). Écrit à 6 h 51, avant les séries.

## Question (Quentin, 6 h 50)

À d = 0,5 et énergie 11 000 (résultat 67), 4 populations sur 24 ont trouvé la conduite X
complète (vagabondes l'été, immobiles l'hiver, par le réflexe h → avancer), les autres presque
rien. Pourquoi les autres ne la trouvent-elles pas ? Quentin propose de faire varier le taux de
mutation.

## Plan

Monde de la série d = 0,5, énergie 11 000 (seuil 50, 300 agents au départ, 100 ans). Taux de
mutation par poids : **×0,5, ×1, ×2, ×4** (1/192, 1/96, 1/48, 1/24 ; option
`run.py --mutation`). **48 populations par régime** pour compter les populations X (la série
×1 refait les 24 premières à l'identique et en ajoute 24).

Mesures (définies avant) : nombre de populations à **conduite X complète** (seconde moitié :
avancer ≥ 80 % des pas l'été, ≤ 20 % l'hiver) ; **première année** où une population remplit
ce critère (sur une moyenne glissante de 5 ans) ; écart d'avancer été − hiver ; arc h → avancer
négatif (génotype contre fantôme) ; divisions ; somme des |w| contre le fantôme.

## Ce que j'attends

Deux effets opposés. Plus de mutations, c'est plus d'essais par génération : plus de
populations devraient tomber sur X, et plus tôt. Mais X demande plusieurs poids accordés
(ouvrir h l'été, un arc h → avancer assez négatif, garder « avancer » allumé l'été) : trop de
mutations peut le défaire une fois trouvé (au résultat 24, le taux ×4 empêchait l'usage du
stimulus).

## Hypothèses

1. **×2 et ×4 donnent plus de populations X que ×1** (test exact de Fisher, p < 0,05).
2. **×0,5 en donne moins que ×1.**
3. Les populations X apparaissent plus tôt avec plus de mutations (première année médiane).
4. Dans les populations X, le réflexe h → avancer reste aussi fréquent à ×4 qu'à ×1 (sinon :
   la mutation défait X).

## Résultats (séries de 6 h 51 à 7 h 04 ; analyse jusqu'à 7 h 05)

`experiments/conserve/mutation.py` (résumé, tests, figure `out/mutation.png`). 48 populations
par régime, 0 extinction partout. Régime saisons, seconde moitié :

| taux | populations X (seconde moitié) | X au moins 5 ans d'affilée, un jour | trouvée puis perdue | années en X (médiane, chez celles qui l'ont trouvée) | écart été − hiver | divisions / agent / an | Σ\|w\| − fantôme |
|---|---|---|---|---|---|---|---|
| ×0,5 | 4 / 48 | 7 | 2 | 71 | +13,7 | 0,23 | −3,2 |
| ×1 | **7 / 48** | 7 | 0 | 69 | +15,6 | 0,21 | −3,7 |
| ×2 | 1 / 48 (p = 0,06) | 4 | 3 | 18 | +4,8 (p = 0,05) | 0,22 | −4,3 |
| ×4 | **0 / 48** (p = 0,01) | 1 | 1 | 3 | +0,8 (p = 0,002) | 0,35 | −2,8 |

(p : contre ×1, test exact de Fisher pour les populations X, permutation pour l'écart.) À ×1,
les 24 premières populations redonnent la série du balayage (4 X sur 24) ; les 24 nouvelles en
ajoutent 3. À ×1, aucune population ne devient X après l'année 45.

Hypothèses :
1. Plus de populations X avec plus de mutations : **réfutée, c'est l'inverse** (×2 : 1 sur 48,
   ×4 : 0 sur 48, contre 7 à ×1).
2. Moins de populations X à ×0,5 : **non confirmée** (4 contre 7, p = 0,52 ; autant de
   populations l'ont trouvée un jour, 7 et 7).
3. X plus tôt avec plus de mutations : **réfutée** (première année médiane 14 à ×0,5, 31 à ×1,
   sur peu de populations).
4. Réflexe aussi fréquent à ×4 dans les populations X : non testable (aucune), mais la
   question qu'elle posait a sa réponse : **à ×2 et ×4, X est trouvée puis perdue** (3 sur 4
   et 1 sur 1), après 18 et 3 ans en médiane, contre 69 ans à ×1 sans perte.

**Lecture** : ce n'est pas le manque de mutations qui rend X rare : avec deux fois moins de
mutations, autant de populations la trouvent. Avec plus de mutations, X est trouvée moins
souvent et ne tient pas : elle demande plusieurs poids accordés (ouvrir h l'été, h → avancer
assez négatif, « avancer » allumé l'été), que les mutations défont plus vite que la sélection
ne les garde. Et les populations qui la trouvent le font tôt (avant l'année 45 à ×1), quand la
variété du départ n'est pas encore épuisée ; ensuite, une population installée dans une autre
conduite n'y arrive plus. Deux pistes pour savoir pourquoi : X est-elle à une ou deux
mutations des génotypes des populations non X (accès), et un mutant X peut-il envahir une
population non X (avantage) ?
