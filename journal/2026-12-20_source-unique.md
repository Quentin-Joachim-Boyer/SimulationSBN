# 2026-12-20 — Une seule source, division à 50 : nouvelle référence, et premier hiver

Branche `source-unique` (depuis `calibrage-court`).

## Décision de Quentin (20 décembre, 12 h 49)

Une seule source et division à 50. Pour l'hiver, il faudra peut-être le raccourcir : on
verra.

## Protocole

Monde : **une source de rayon 8** (197 cases, au centre), apport d'été 400, tout manger,
diffusion 0,5, pourriture 0,03, déchet qui diffuse 0,5, poison inchangé, **division à 50** ;
k = 3, 3 nœuds, B = 2, arcs de perception, mutation par poids 1/96 ; hiver de la rampe lente
(20 pas la première année, +1 par an jusqu'à 25, hiver vide). **20 ans** (6 485 pas). Régimes
saisons et sans saisons : 24 populations ; neutre : 8 populations (`--rep-neutre 8`, il coûte
plus que les deux autres réunis). Moteurs relatifs, et directions absolues en contrôle.
Lecture des virages selon le temps sans repas (`rythme.py --years 20 --regime "sans
saisons"`). Pages : population 0, sans saisons et saisons.

Le régime sans saisons est la nouvelle référence ; le régime saisons est le premier essai de
l'hiver sur la source.

## Hypothèses (écrites avant)

1. **Sans saisons, moteurs relatifs** : le comportement du résultat 44 s'installe en 20 ans,
   comme à l'essai S1V1 : virages après échec − après repas au moins 30 points, cycles visibles
   au moins 80 %, persistance sous 0,4, agents dans le disque (distance moyenne sous 8 ; au
   hasard 12,25) ; aucune extinction.
2. **Avec l'hiver** : la division à 50 laisse aux agents 25 à 50 unités d'énergie, et un hiver
   de 25 pas en coûte au moins 25 (davantage avec les moteurs) : **plus de la moitié des
   populations s'éteignent**. Si c'est le cas, l'hiver est à raccourcir (remarque de
   Quentin).
3. **Moteurs relatifs contre directions absolues**, sans saisons : comme au résultat 44,
   effectif plus grand et agents plus près du centre avec les moteurs relatifs.
4. **Neutre** : mesures de génotype au niveau de la loi uniforme.
