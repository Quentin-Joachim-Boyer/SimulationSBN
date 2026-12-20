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

## Résultat (résultat 48 ; 20 décembre, 13 h 25 à 13 h 34)

Moteurs relatifs : 4 minutes ; directions absolues : 46 secondes (presque tout s'éteint) ; puis
`rythme.py` (régimes saisons et sans saisons) et `compare_source_unique.py --stem …`. Page :
population 0 du régime saisons, effectif final vérifié (51).

**Extinctions** : moteurs relatifs, 0 sur 24 sans saisons et 1 sur 24 avec l'hiver ;
**directions absolues, 23 sur 24 et 24 sur 24** (Fisher, saisons : p < 0,001) ; neutre 0 sur 8.

**Moteurs relatifs, seconde moitié (années 16 à 30)** :

| mesure | sans saisons | saisons | neutre (8) |
|---|---|---|---|
| effectif en fin d'été | 216 | 259 | 809 |
| effectif en fin d'hiver | — | 47 (perte 82 %) | 764 |
| repas rythmés (`mange_oscille`) | 6 % | **88 %** | 5 % |
| virages après échec − après repas | **36 pts** | **26 pts** | −6 pts |
| virages (pas avec un virage) | 38 % | 32 % | 36 % |
| cycles visibles (loi 25) | **90 %** | **93 %** | 25 % |
| persistance | 0,22 | 0,53 | 0,50 |
| distance au centre (hasard 12,25) | 5,25 | 5,29 | — |
| PTBN (loi 9,3) | 8,8 % | 2,0 % | 8,6 % |
| générations à 30 ans | 158 | 225 | 13 |

**Lecture du rythme d'hiver** (pas depuis le dernier stimulus, régime saisons) : alternance
nette de période 2 dans 20 populations sur 23 (amplitude au moins 30 points) ; aucun comptage
(0 sur 23). La lecture sur cohorte fixe ne s'applique pas ici : elle suit des suites de 24 pas
sans stimulus, plus longues que l'hiver de 15 pas, et ne garde donc que des agents qui mangent
rarement.

**Virages selon les pas depuis le dernier stimulus** (sans saisons) : après un repas 4 à 60 %
(la plupart sous 15 %) ; au premier pas sans stimulus 12 à 96 % ; critère écrit avant : 22
populations sur 24.

**Convergence** (dernier − troisième quart, moteurs relatifs) : sans saisons, virages organisés
encore +5 points (p = 0,04), cycles stables (p = 0,24) ; avec saisons, tout est stable sauf
l'effectif d'été (+6 agents, p = 0,001).

**Hypothèses** :
1. **Viabilité : confirmée** (0 et 1 extinction sur 24).
2. **Hiver : confirmée** (repas rythmés 88 % contre 5 % au neutre ; perte 82 %).
3. **Recherche autour de la source : confirmée** (36 et 26 points ; cycles 90 et 93 % ; agents
   dans le disque dans toutes les populations).
4. **Convergence à 30 ans : en partie réfutée** : les virages organisés montent encore un peu
   sans saisons.
5. **Contrôle : confirmée, et bien au-delà** : avec les directions absolues, le monde simplifié
   n'est pas viable (47 extinctions sur 48).
6. **Pas de comptage, pas de structure au-dessus du hasard : confirmée** (PTBN 8,8 et 2,0 %
   contre 9,3 ; appauvri avec l'hiver).

**Lecture.** Le monde simplifié (une source, ni déchet ni poison, manger coûte 5, division à
100, hiver de 15 pas) garde tout ce qu'on avait obtenu, en 4 minutes de calcul : le même
cerveau de 3 nœuds cherche autour de la source l'été (virages après un échec, cycles) et mange
un pas sur deux l'hiver. Les directions absolues ne suffisent plus à y vivre.
