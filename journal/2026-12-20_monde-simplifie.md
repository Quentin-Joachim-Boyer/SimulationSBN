# 2026-12-20 — Monde simplifié : une source, sans déchet, manger coûte 5, division à 100, hiver de 15 pas

Branche `monde-simplifie` (depuis `role-dechet`).

## Décision de Quentin (20 décembre, 13 h 22)

Simplifier le modèle (retirer le déchet, coût de manger à 5) ; seuil de division à 100 ; hiver
de 15 pas.

## Règle ajoutée

`Monde(dechet=False)` (`--sans-dechet`) : manger ne laisse plus de déchet, et il n'y a plus de
poison. Testé (aucun empoisonnement, aucun déchet, énergie conservée) ; empreintes des
anciennes configurations inchangées.

## Protocole

Monde : une source de rayon 8 au centre, apport d'été 400, tout manger, diffusion 0,5,
pourriture 0,03, **sans déchet, coût d'une tentative de manger 5**, **division à 100** ; hiver
vide de **15 pas** (rampe : 10 pas la première année, +1 par an) ; k = 3, 3 nœuds, B = 2,
arcs de perception, mutation par poids 1/96. **30 ans** (9 450 pas ; avec la division à 100, il
y a environ deux fois moins de générations par an qu'avec 50). Régimes saisons et sans saisons
: 24 populations ; neutre : 8. Moteurs relatifs, et directions absolues en contrôle. Lecture
du rythme des repas l'hiver (`rythme.py`, régime saisons) et des virages selon le temps sans
repas (régime sans saisons). Comparaison au neutre et, pour la convergence, entre les deux
derniers quarts. Pages : population 0 du régime saisons (moteurs relatifs).

## Hypothèses (écrites avant)

1. **Viabilité** : au plus 2 extinctions sur 24 dans chaque régime, avec les moteurs relatifs.
2. **Hiver** (moteurs relatifs) : repas rythmés au moins 60 % dans le régime saisons (88 % à
   l'essai), bien au-dessus du neutre ; perte d'hiver vers 80 %.
3. **Recherche autour de la source**, moteurs relatifs : virages après échec − après repas au
   moins 30 points sans saisons et au moins 15 points avec saisons ; cycles visibles au moins
   80 % ; agents dans le disque (distance moyenne sous 8 ; au hasard 12,25).
4. **Convergence** : à 30 ans, pas d'écart net entre les deux derniers quarts pour les virages
   organisés et les cycles (régime sans saisons).
5. **Contrôle** : avec les directions absolues, moins d'agents et moins de cycles qu'avec les
   moteurs relatifs (comme aux résultats 44 et 46).
6. **Pas de comptage** sur cohorte fixe (cerveau de 3 nœuds), et **pas de structure** au-dessus
   du hasard (PTBN, PSBN, PC).

**Correction avant la série** (essai de fumée, 13 h 25) : avec un coût de manger de 5, le neutre
s'éteint (un agent nourri y reçoit une unité, soit 4, et paie 1 + 5 par pas d'été). Le neutre
est le nul de la dérive, pas un monde à imiter : avec « tout manger », on lui garde le coût de
manger de référence (1). Les simulations précédentes ne changent pas (coût de manger 1).
