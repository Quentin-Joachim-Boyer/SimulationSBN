# Perception par des arcs vers chaque nœud du cerveau (−E, 0, +E, évolutifs)

Écrit avant l'exécution (20 décembre, matin) ; « Résultat » est rempli après.

## Décision de Quentin (20 décembre, matin)

Afficher clairement le rôle du capteur dans le SBN : revenir à un nœud de perception e hors du
cerveau, dont les arcs figurent dans la matrice, au lieu d'une règle implicite (« le stimulus
entre dans s avec le poids E »). Garder pour l'instant un poids dominant, mais supprimer
l'asymétrie d'un seul nœud du cerveau touché : un stimulus devrait envoyer « plus loin » dans
le graphe de transition. Choix de Quentin parmi trois propositions de Claude : chaque arc
e → nœud vaut **−E, 0 ou +E**, et mute comme les autres poids.

## Règle (`Corps(perception_arcs=True)`, `SIMULATION.md` section 19)

- e est le nœud d'entrée 0 de la matrice ; le cerveau a 3 nœuds sans étiquette (c1, c2, c3),
  les moteurs viennent ensuite. e n'a aucun arc entrant, aucun arc vers les moteurs.
- Arc e → cj ∈ {−E, 0, +E}, E = 3 × B + 1 = 7 (dominant : le cerveau ne peut ajouter que 6).
  Stimulus présent (premier pas interne, impulsion) : +E allume cj, −E l'éteint, 0 le laisse
  au cerveau. Stimulus absent : le cerveau est un SBN ordinaire (face « stimulus absent »
  inchangée).
- Départ : chaque arc tiré parmi les trois valeurs ; mutation par poids au même taux (1/96),
  vers une autre des trois valeurs. Mutations par génération : 27 poids, 0,28.
- L'ancienne règle est le cas (+E, 0, 0) : testé, même cerveau et mêmes moteurs.

Tests (185 en tout) : le stimulus force chaque nœud selon son arc ; cas (+E, 0, 0) identique à
l'ancienne règle ; mutation des arcs dans {−E, 0, +E}, chaque mutation change la valeur ;
une vie de 400 pas garde les règles (aucun arc vers les moteurs ni vers e) ; l'ancienne
simulation est inchangée (empreinte). La page affiche la ligne e dans le tableau des poids,
calcule la face « stimulus présent » avec ces arcs ; l'action marquée ▸ est celle du pas
suivant (vérifié sur 59 pas). Essai court : le neutre est à la loi des arcs.

## Protocole

Le monde de référence (rampe lente : hiver de 20 pas puis +1 par an jusqu'à 25, été 300,
apport 800, coûts de 1, limite 5, division 100, impulsion, k = 3, 3 nœuds, mutation 1/96 par
poids, 24 populations, trois régimes, 62 années), avec les arcs de perception
(`run.py … --perception`). Comparaison avec la même expérience sous l'ancienne règle (k = 3
du résultat 38) et avec le neutre : `experiments/attracteurs/compare_perception.py`
(extinctions, cycle établi, attracteurs, action, structure, arcs ; motifs d'arcs sur les
populations finales). Rythme sur cohorte fixe.

Mesures nouvelles (relevées chaque année) : `arcs_controles` (part des arcs non nuls),
`arcs_aucun` (agents sans aucun arc : le stimulus n'a aucun effet), `arcs_tous` (les trois
arcs non nuls : le stimulus remet tout le cerveau dans un même état), `arcs_positifs` (part
des arcs non nuls qui valent +E). Loi uniforme exacte : 66,7 % ; 3,7 % ; 29,6 % ; 50 %. Sur
les populations finales : part des agents dont les trois arcs valent −E (loi 3,7 %).

Visualisation (choix fixé d'avance) : la première population vivante.

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction sans saisons ni dans le neutre. Dans le neutre, les mesures
   d'arcs à quelques points de la loi.
2. **Le piège de l'état nul** : les trois arcs à −E envoient tout le cerveau en 000 à chaque
   stimulus ; en 000, aucun moteur ne s'allume et le stimulus ne revient jamais. Ces agents
   doivent disparaître : moins de 0,5 % dans les populations finales du régime saisons
   (loi 3,7 %).
3. **Un stimulus sans effet est contre-sélectionné** : `arcs_aucun` sous 1 % dans le régime
   saisons (loi 3,7 %), seconde moitié.
4. **Même comportement d'hiver qu'avec l'ancienne règle** : cycles visibles bien au-dessus du
   neutre (p < 0,01) ; économie et perte d'hiver sans différence nette avec l'ancienne règle
   (p ≥ 0,01) ; jamais de période 3 (impossible à k = 3) ; aucune baisse sur cohorte fixe.
5. **Extinctions** : pas de différence nette avec l'ancienne règle (5 sur 24 ; Fisher
   p ≥ 0,05).
6. **Sans prédiction de sens** : part des arcs non nuls et des remises à zéro complètes
   (`arcs_controles`, `arcs_tous`), part des +E, dépendance au stimulus, structure.

## Résultat

Exécution : 20 décembre, 9 h 54 à 10 h 04 (`compare_perception.py`, `rythme.py --perception`).

**Extinctions** : 1 sur 24 (ancienne règle : 5 ; Fisher p = 0,19). Aucune sans saisons ni dans
le neutre.

**Arcs de perception** (seconde moitié, moyenne des populations vivantes ; neutre ; loi) :

| mesure | saisons | sans saisons | neutre | loi | p saisons / neutre |
|---|---|---|---|---|---|
| arcs non nuls | 74,6 % | 81,1 % | 67,0 % | 66,7 % | 0,019 |
| aucun arc (stimulus sans effet) | **0,0 %** | 0,6 % | 3,7 % | 3,7 % | < 0,0001 |
| trois arcs (remise à zéro complète) | 36,2 % | 52,4 % | 30,4 % | 29,6 % | 0,36 |
| arcs à +E parmi les non nuls | 60,1 % | 59,6 % | 50,2 % | 50,0 % | 0,056 |

Populations finales : **trois arcs à −E chez 0,04 % des agents** du régime saisons (0,02 % sans
saisons), contre 3,54 % dans le neutre (loi 3,7 %). Motifs les plus fréquents dans le régime
saisons : 0+− (15,8 %), +0+ (15,7 %), 0−+ (7,8 %), +−+ (7,1 %) ; l'ancienne règle (+00) ne
représente que 4,0 % des agents (11e motif sur 26 ; loi 3,7 %) et n'est majoritaire dans
aucune population. Ces fréquences sont dominées par quelques lignées par population.

**Comportement et attracteurs** (seconde moitié, régime saisons ; ancienne règle, nouvelle,
p) : perte d'hiver 63,4 et 63,4 % (p = 1,0) ; économie d'hiver 22,8 et 27,1 points (0,15) ;
dépendance au stimulus −26 et −9 points (0,11) ; cycle visible 98 et 94 % (0,61 ; neutre
25 %) ; repas par intermittence 76 et 85 % (0,24 ; sans saisons 2 %) ; période 2 : 70 et 67 %
des agents ; période 3 : 0 %. Plusieurs attracteurs hors état nul : 16 % (neutre 24 %,
p = 0,10). Structure (PTBN, PSBN, PC par les poids) : pas de différence nette avec l'ancienne
règle (p ≥ 0,06).

**Rythme sur cohorte fixe** : rythme de période 2 net dans 12 populations sur 23 (ancienne
règle : 10 sur 19) ; aucune baisse.

**Hypothèses** :
1. **Contrôle : confirmée** (neutre à la loi des arcs : 67,0 ; 3,7 ; 30,4 ; 50,2 %).
2. **Piège de l'état nul : confirmée** (0,04 % contre 3,5 %).
3. **Stimulus sans effet contre-sélectionné : confirmée** (0,0 % contre 3,7 %).
4. **Même comportement d'hiver : confirmée** (cycles, économie, perte, pas de période 3, pas
   de baisse).
5. **Extinctions sans différence nette : confirmée** (1 contre 5, p = 0,19).
6. **Sans prédiction** : un peu plus d'arcs non nuls qu'au hasard (75 contre 67 %, p = 0,019,
   sous le seuil) ; remise à zéro complète et signe des arcs au niveau du neutre au seuil de
   0,01.

**Lecture** : la nouvelle règle est viable et ne change pas le comportement. La sélection sur
les arcs de perception est surtout négative : elle élimine les deux motifs inutiles ou
mortels (aucun arc ; trois arcs à −E, qui envoient le cerveau dans l'état nul), sans
préférer un motif particulier. En moyenne, un stimulus force 2,2 nœuds sur 3 (contre 1 avec
l'ancienne règle) : il envoie bien « plus loin » dans le graphe de transition. Sans saisons,
les arcs sont plus nombreux encore (81 %, et 52 % de remises à zéro complètes), ce qui
mériterait un test (non fait). L'ancienne règle (+E, 0, 0) n'a rien de particulier : elle
est à peu près aussi fréquente qu'au hasard (4,0 % contre 3,7 %).
