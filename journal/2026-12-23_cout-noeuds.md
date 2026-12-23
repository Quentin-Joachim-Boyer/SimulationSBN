# 2026-12-23 — Étape 2 : un coût par nœud allumé

Branche `cout-noeuds` (depuis `perception-commandee`).

## Décision de Quentin (12 h 16)

Proposition de Claude acceptée : des coûts unifiés. À chaque pas, un agent paie un
**métabolisme de base de 1, plus 1 par nœud allumé**, qu'il soit perception, cerveau ou
moteur ; manger n'a plus de coût spécial (1, comme tout moteur, au lieu de 5). Avant la série,
un contrôle de viabilité où seul l'apport peut changer.

## Règle (`Monde(node_cost=1)`, `run.py --cout-noeud 1 --manger 1`)

Coût d'un pas = 1 + (nœuds de perception allumés) + (nœuds du cerveau allumés) + (moteurs
allumés), comptés sur l'état du réseau pendant le pas (celui d'avant la mise à jour ; les
moteurs, ceux qui agissent). Le reste est l'étape 1 telle quelle (résultat 53) : un pas d'agent
par action, perceptions commandées, mesure continue de la saison, grille uniforme, 3 nœuds de
cerveau. Le neutre a les mêmes coûts. Mesure ajoutée : nœuds du cerveau allumés en moyenne, été
et hiver.

## Contrôle de viabilité (écrit avant)

4 populations par régime, 10 ans : viable si au moins 3 populations sur 4 du régime saisons et
toutes celles de sans saisons sont vivantes. Sinon, on ajuste l'apport (seul paramètre touché),
en le disant.

## Série (écrite avant)

**C2S** : 24 populations par régime, 8 au neutre, `--arret` (au plus 100 ans), comparée à C1S
(étape 1).

Raisonnement : écouter h coûte maintenant 1 par pas ; à l'étape 1, les agents l'écoutaient à
94 % des pas d'été, où il ne sert à rien. L'hiver coûte plus cher (l'état d'hiver bon marché
de l'étape 1 coûtait 2 par pas ; avec ses nœuds allumés et h ouvert, 4 à 5). L'état nul,
perceptions fermées, ne coûte que 1 mais ne se réveille plus.

Hypothèses :
1. **On écoute moins h l'été** : écoute de h l'été sous 70 % (C1S : 94 %).
2. **Porte saisonnière** : h écouté plus l'hiver que l'été, d'au moins 10 points (C1S : 88
   contre 94, l'inverse). Ce serait un cerveau qui ouvre sa perception selon son propre mode.
3. **Moins de nœuds allumés** : moins de nœuds du cerveau allumés en moyenne qu'au neutre de
   C2S (non sélectionné), été comme hiver (la mesure n'existait pas pour C1S).
4. **Des rythmes reviennent** : cycles visibles au-dessus de C1S (5 %), si la parade est
   d'ouvrir h de temps en temps l'été (une sentinelle) plutôt que tout le temps.
5. Pas de verrou enrichi : `verrou_lu` pas au-dessus du neutre ni de sans saisons (un verrou
   allumé coûte autant qu'une perception ouverte).

## Contrôle de viabilité (12 h 18 à 12 h 19) : viable

Apport 800 : 4 populations sur 4 vivantes à 10 ans avec l'hiver (266 à 278 agents en fin
d'hiver, 780 à 800 en fin d'été), 4 sur 4 sans saisons. Apport gardé. Aperçu (années 6 à 10,
régime saisons) : les agents ferment presque toutes leurs perceptions (e 0,5 %, h 0,8 % des
pas), gardent un seul nœud du cerveau allumé (1,0 en moyenne) et mangent et avancent à presque
tous les pas, été comme hiver (98 %) ; perte d'hiver 66 %. Manger ne coûtant plus que 1,
manger et avancer sans rien écouter coûte 4 par pas, été comme hiver.

Série C2S lancée à 12 h 19.
