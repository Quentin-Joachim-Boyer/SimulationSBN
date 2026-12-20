# 2026-12-20 — Le déchet sert-il encore à quelque chose ?

Branche `role-dechet` (depuis `source-unique`).

## Question de Quentin (20 décembre, 13 h 11)

Dans le monde à une source, le déchet ne semble plus très utile : il y en a trop partout pour
qu'il influence les comportements.

## Ce que fait le déchet

Chaque unité mangée laisse une unité de déchet sur la case ; le déchet disparaît à 5 % par pas
et, ici, diffuse (0,5) ; une tentative de manger s'empoisonne avec la probabilité déchet / 20
et coûte alors 4. Dans le monde uniforme, il poussait l'agent à quitter l'endroit où il venait
de manger. Ici, tout le monde mange sur la source, et le déchet qui diffuse en couvre toute la
surface : c'est une taxe à peu près uniforme sur les repas, qui ne dit plus rien de l'endroit
où aller. Il peut pourtant encore compter : il limite le nombre d'agents sur la source (essais
du 20 décembre) et il rend l'hiver coûteux si les agents continuent d'essayer de manger sur une
source empoisonnée.

## Protocole

Nouvelle mesure par année dans le monde à sources : `poison_ete`, `poison_hiver` (part des
tentatives de manger empoisonnées). Monde du résultat 46 (une source de rayon 8, division à 50,
moteurs relatifs), 12 populations, 20 ans :
- été seul (`vitesse.py`, régime sans saisons) : **S1V1** référence ; **P0** sans poison (le
  déchet n'a plus aucun effet) ; **D0** déchet qui ne diffuse pas ;
- hiver (`hiver.py`, régime saisons) : division 50 et hiver de 8 pas, avec et sans poison ;
  division 100 et hiver de 15 pas, avec et sans poison.

## Hypothèses (écrites avant)

1. **Quentin a raison pour l'été** : sans poison, le comportement autour de la source ne change
   pas (virages après échec − après repas, cycles visibles, persistance et distance au centre à
   ±5 points ou ±0,1 de la référence à 20 ans) ; il y a seulement plus d'agents (le poison
   limitait leur nombre).
2. **Le déchet fait la dureté de l'hiver** : sans poison, l'hiver de 8 pas avec la division à
   50 tue beaucoup moins (au plus 1 extinction sur 12, contre 5) ; part des tentatives
   empoisonnées l'hiver avec poison : au moins 20 %.
3. **Sans diffusion (D0)**, le déchet reste là où l'on mange : sans prédiction ferme sur le
   comportement (il pourrait à nouveau pousser à quitter l'endroit d'un repas).
