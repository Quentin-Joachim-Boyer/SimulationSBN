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

## Résultat (13 h 15 à 13 h 22)

| variante (12 populations, 20 ans) | effectif | empoisonnées (été / hiver) | virages après échec − après repas | cycles | persistance | distance |
|---|---|---|---|---|---|---|
| référence S1V1 | 229 | **95 %** | 39 pts | 91 % | 0,28 | 5,38 |
| P0 sans poison | **746** | (98 %, sans effet) | **2 pts** | **34 %** | 0,43 | 5,25 |
| D0 déchet sans diffusion | 221 | 93 % | 40 pts | 92 % | 0,35 | 5,41 |

| hiver (régime saisons) | extinctions / 12 | effectif été → hiver | perte | repas rythmés | manger l'hiver | empoisonnées l'hiver |
|---|---|---|---|---|---|---|
| division 50, 8 pas | 5 | 251 → 30 | 88 % | 73 % | 74 % | 88 % |
| division 50, 8 pas, sans poison | 0 | 738 → 505 | 32 % | **1 %** | 99 % | (94 %) |
| division 100, 15 pas | 0 | 249 → 46 | 82 % | 79 % | 69 % | 81 % |
| division 100, 15 pas, sans poison | 0 | 692 → 455 | 34 % | **2 %** | 99 % | (86 %) |

**Hypothèses** :
1. **Réfutée.** Sans poison, le comportement autour de la source disparaît (virages organisés
   2 points au lieu de 39, cycles au niveau du hasard, presque plus de virages : 3 %) et la
   population triple. Quentin a raison sur un point : le déchet est partout sur la source (95 %
   des tentatives empoisonnées), il ne dit plus où aller. Mais il agit comme un coût presque
   fixe d'environ 4 par tentative de manger, et ce coût fait tout : un petit repas ne fait plus
   monter l'énergie, si bien que le capteur signale « cette case était riche », pas seulement
   « j'ai mangé ».
2. **Confirmée** : sans poison, l'hiver de 8 pas (division 50) ne tue plus (0 extinction,
   perte 32 %) ; 88 % des tentatives de manger l'hiver étaient empoisonnées. Mais sans poison,
   le rythme des repas d'hiver disparaît aussi (1 à 2 %) : manger à chaque pas ne coûte plus
   assez.
3. **D0** : le déchet sans diffusion donne le même comportement (il est de toute façon partout
   sur la source).

## Essai : remplacer le déchet par un coût de manger (écrit avant)

Si le déchet n'agit que comme un coût presque fixe, on peut le remplacer par un coût de manger
plus élevé, sans poison : **coût d'une tentative de manger 5** (1 + 0,95 × 4 ≈ 4,8), poison nul.
Modèle plus simple (plus de déchet du tout). Variantes : **E5** (été, `vitesse.py`) et hiver de
15 pas avec division à 100 (`hiver.py`).

Hypothèse : E5 reproduit la référence l'été (virages après échec − après repas au moins 30
points, cycles au moins 80 %, effectif entre 150 et 300) ; et l'hiver de 15 pas avec division
à 100 (au plus 2 extinctions sur 12, repas rythmés au moins 60 %).

**Résultat de l'essai** (13 h 24 à 13 h 26) :

| variante | effectif | virages après échec − après repas | cycles | persistance | distance | 90 % du plateau (virages, cycles) |
|---|---|---|---|---|---|---|
| référence (déchet, poison 4, manger 1) | 229 | 39 pts | 91 % | 0,28 | 5,38 | 10 ans, 3 ans |
| **E5 (sans poison, manger 5)** | 220 | **44 pts** | **93 %** | 0,27 | 5,23 | **7 ans, 3 ans** |

Hiver de 15 pas, division à 100, sans poison et manger 5 : **0 extinction sur 12**, 260 → 45
agents (perte 83 %), **repas rythmés 88 %** (79 % avec le déchet), cycles 93 %.

**Hypothèse confirmée** : un coût de manger de 5, sans déchet, reproduit l'été et l'hiver du
monde à déchet. Le déchet n'agissait que comme un coût presque fixe. Proposition à Quentin :
retirer le déchet (poison nul, pas de diffusion du déchet) et fixer le coût d'une tentative de
manger à 5 : un modèle plus simple, avec le même comportement. (La colonne « empoisonnées »
reste calculée, mais sans effet quand le poison est nul.)
