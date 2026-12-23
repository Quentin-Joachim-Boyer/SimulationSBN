# 2026-12-23 — Étape 4 : un coût fonctionnel des connexions

Branche `cout-connexions` (depuis `allegement`). Écrit à 16 h 00, avant les séries.

## Décision de Quentin (15 h 57)

« Je veux bien essayer les coûts fonctionnels ; on fera les arcs réflexes après. » Des deux
versions proposées (structurelle : chaque poids non nul coûte ; fonctionnelle : chaque arc
qui part d'un nœud allumé coûte), la fonctionnelle.

## Règle (`Monde(connexion=c)`, `run.py --connexion c`)

À chaque pas, en plus du reste, un agent paie c × (somme des |w| des arcs qui partent de ses
nœuds allumés pendant le pas), nœuds du cerveau et de perception, vers tous les nœuds
(cerveau, perceptions, moteurs). Un arc qui part d'un nœud éteint ne coûte rien. Choix de
Claude, à confirmer : le coût suit |w| (un arc de poids 2 transmet deux fois plus qu'un arc de
poids 1) et ne dépend pas de la mesure d'une perception (sinon le coût du pas dépendrait de la
variation d'énergie du même pas). Code : `simsbn.modele.cout_du_pas`, partagé par la simulation
et le protocole d'hibernation ; avec c = 0, la simulation est identique à celle d'avant
(empreinte vérifiée). Mesures ajoutées : `poids_genome`, `poids_fantome` (somme des |w| d'un
génotype, moyenne sur les agents), pour comparer le génotype à son fantôme.

## Ordres de grandeur (série de référence, c = 0, populations finales)

Somme des |w| d'un génotype : 39,3 (fantôme 39,7 ; au hasard, 33 × 1,2 = 39,6) ; 26 arcs non
nuls sur 33. |w| sortant des nœuds allumés en fin d'hiver : 18,4 (saisons), 11,4 (sans
saisons). Avec c = 0,01, un pas d'hibernation passe d'environ 1,3 à 1,5 (+14 %), un pas d'été
actif d'environ 3,2 à 3,3 (+3 %) ; avec c = 0,03, 1,85 (+40 %) et 3,5 (+10 %).

## Séries (écrites avant)

Monde de la série de référence (hiver fixe de 30 pas, nœud à 0,1, e signée), 24 populations
par régime, `--arret` (au plus 100 ans) : **K01** (c = 0,01) et **K03** (c = 0,03), comparées
à la série de référence (c = 0) ; modèles nuls : le fantôme (même généalogie, pas de sélection)
et sans saisons.

Hypothèses (seconde moitié des années) :
1. **Des réseaux plus creux** : à K03, la somme des |w| du génotype est sous celle de son
   fantôme d'au moins 3 (sur environ 39), p < 0,05 (appariés), dans les deux régimes ; à K01,
   dans le même sens, plus faiblement. Seuls les arcs des nœuds allumés coûtent : l'effet est
   dilué par les arcs des nœuds toujours éteints, gratuits.
2. **L'hibernation reste** : part des hibernants (mesurée dans la simulation) au moins 0,8 à
   K01 et 0,6 à K03 (référence : 0,91), car rester actif l'hiver paie aussi ses connexions.
3. **L'hiver tue plus** : perte d'hiver à K03 au-dessus de la référence (0,495).
4. **Moins de nœuds allumés** : nœuds du cerveau allumés l'hiver à K03 sous la référence
   (1,33).

## Résultats (séries de 16 h 00 à 16 h 09 ; analyse jusqu'à 16 h 21)

K01 a convergé à 35 ans, K03 à 30 ans. Seconde moitié des années, populations vivantes à la
fin :

| | référence (c = 0) | K01 (c = 0,01) | K03 (c = 0,03) |
|---|---|---|---|
| extinctions, saisons | 0/24 | **8/24** | **18/24** |
| extinctions, sans saisons | 0/24 | 0/24 | 0/24 |
| somme des |w|, génotype − fantôme (saisons) | −0,4 (fin de série) | **−2,9** (37,1 contre 39,9 ; p = 0,0001) | **−4,6** (34,7 contre 39,2 ; p = 0,03, 6 populations) |
| somme des |w|, génotype − fantôme (sans saisons) | +0,3 (fin de série) | **−1,5** (p < 0,0001) | **−3,6** (p < 0,0001) |
| hibernants (simulation) | 0,91 | 0,91 | 0,94 |
| perte d'hiver | 0,50 | 0,57 | 0,67 |
| avancer l'hiver | 20,2 % | 21,8 % | 23,4 % |
| h écouté l'été / l'hiver | 96 / 85 % | 94 / 79 % | 94 / 79 % |
| nœuds du cerveau allumés l'hiver | 1,33 | 1,23 (p = 0,44) | 1,14 (p = 0,31) |

**Toutes les extinctions ont lieu au premier ou au deuxième hiver** (K03 : les 18 au premier ;
K01 : 7 au premier, 1 au deuxième), avant toute adaptation : 300 génotypes au hasard affrontent
d'emblée un hiver de 30 pas. Dans la série de référence, déjà, certaines populations tombaient
à 12 agents en fin de premier hiver ; un coût en plus fait basculer la plupart. La rampe,
retirée au résultat 58 après un contrôle de viabilité de 4 populations, servait justement à
passer ces premiers hivers : **la retirer était plus fragile que je ne l'avais vu**.

Hypothèses :
1. Des réseaux plus creux : **confirmée** : à K03, −4,6 sous le fantôme avec l'hiver (p = 0,03,
   6 populations seulement) et −3,6 sans saisons (p < 0,0001, 24 populations) ; à K01, dans le
   même sens et plus faiblement (−2,9 et −1,5). L'effet croît avec c.
2. L'hibernation reste : **confirmée** chez les survivantes (0,91 à K01, 0,94 à K03) ; mais
   elles sont 16 et 6 sur 24.
3. L'hiver tue plus : **confirmée** (0,57 et 0,67 contre 0,50).
4. Moins de nœuds allumés l'hiver : **non confirmée** (1,23 et 1,14 contre 1,33, écarts non
   significatifs).

**Lecture** : le coût fonctionnel élague bien les réseaux, et d'autant plus qu'il est fort, sans
empêcher l'hibernation. Mais le monde à hiver fixe de 30 pas dès la première année est au bord
de la viabilité pour des génotypes au hasard : avec ce coût, la plupart des populations meurent
au premier hiver, et les comparaisons portent sur des survivantes (biais de survie). Avant
d'aller plus loin, il faut décider comment fonder les populations (à voir avec Quentin).
