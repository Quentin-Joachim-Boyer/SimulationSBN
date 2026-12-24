# 2026-12-24 — Le taux de mutation : plus de populations trouvent-elles la conduite X ?

Branche `mutation` (depuis `balayage`). Écrit à 6 h 52, avant les séries.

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
