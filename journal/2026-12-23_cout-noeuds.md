# 2026-12-23 — Étape 2 : un coût par nœud allumé

Branche `cout-noeuds` (depuis `perception-commandee`). Résultat 54 de l'état du projet.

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

## Résultats (calcul de 12 h 19 à 12 h 24 ; analyse jusqu'à 12 h 25)

**C2S : arrêt à la convergence à 20 ans (4 min).** Comparaison avec C1S sur les 20 premières
années, seconde moitié, régime saisons :

| | C2S (coût par nœud) | C1S (étape 1) |
|---|---|---|
| extinctions | 0/24 | 4/24 |
| effectif d'été / de fin d'hiver | 783 / 265 | 419 / 235 |
| perte d'hiver | 0,66 | 0,44 |
| manger / bouger l'été | 0,99 / 0,98 | 0,96 / 0,97 |
| manger / bouger l'hiver | **0,99 / 0,98** | 0,29 / 0,46 |
| écoute de e (été) | **0,5 %** | 27 % |
| écoute de h (été / hiver) | **0,8 % / 0,3 %** | 94 % / 88 % |
| nœuds du cerveau allumés (été / hiver) | 1,00 / 0,99 | — |
| cycles visibles | 7 % | 8 % |
| PTBN | 16,5 % (neutre 9,0 %, p = 0,01 ; sans saisons 14,8 %) | 10,3 % |
| `verrou_lu` | 4,1 % (neutre 3,0 %, p = 0,27) | 3,1 % |

Neutre de C2S : 0,74 nœud du cerveau allumé en moyenne ; écoute de e et de h vers 15 %.

Hypothèses :
1. Moins d'écoute de h l'été : **confirmée**, et bien au-delà (0,8 %).
2. Porte saisonnière : **réfutée** (h presque jamais écouté, été comme hiver).
3. Moins de nœuds allumés qu'au neutre : **réfutée** (1,00 contre 0,74, p < 0,0001) : un moteur
   ne s'allume que si au moins un nœud du cerveau est allumé ; la solution la moins chère est
   exactement un nœud allumé, qui s'entretient et commande « manger et avancer » ; le neutre a
   beaucoup de cerveaux éteints, moins chers mais inutiles. C'est aussi ce qui enrichit le PTBN
   (un nœud qui s'entretient est un nœud de contrôle), avec ou sans saisons.
4. Des rythmes reviennent : **réfutée** (7 %).
5. Pas de verrou enrichi : **confirmée**.

**Lecture** : avec un coût égal pour chaque nœud allumé, percevoir ne paie plus. Écouter h coûte
1 à chacun des 315 pas de l'année pour changer de conduite pendant 15 pas d'hiver, où l'on
économiserait au plus 2 par pas ; et manger ne coûtant plus que 1, « manger et avancer à chaque
pas avec un seul nœud allumé » (4 par pas) est la conduite la moins chère, été comme hiver. La
pluripotence fonctionnelle disparaît : une seule conduite toute l'année, sans perception. Le
résultat dit que le rapport entre le coût de percevoir (ou de penser) et le coût d'agir, et la
part de l'année où l'information sert, décident de tout ; des coûts tous égaux ne sont pas
« sans hypothèse », ils fixent ce rapport à 1.
