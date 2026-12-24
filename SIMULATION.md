# Le modèle courant

Ce document décrit le seul modèle que le code contient depuis l'allègement du 23 décembre 2026
(journal `2026-12-23_allegement.md`). Les modèles d'avant, et la raison de chaque changement,
sont dans [SIMULATION_historique.md](SIMULATION_historique.md) et sur la branche `e-gradue`.

**Principe de travail.** Un changement du modèle remplace ce qu'il change au lieu de s'ajouter
comme une option de plus. Avant d'en faire un, on se demande si ce qu'il touche a encore un
sens ; l'ancienne version reste dans l'historique de git. Les mesures et les outils d'analyse
suivent la même règle.

## La question

La pluripotence (se comporter comme A ou comme B selon le contexte) apparaît-elle sous la
sélection, et, quand elle apparaît, passe-t-elle par une structure (une partie de contrôle qui
commande une partie opérative) ? Le contexte, ici, est la saison.

## Le monde (`simsbn.modele.Monde`)

Depuis le résultat 65 (journal `2026-12-23_monde-conserve.md`), un monde **à énergie
constante** : plus d'apport d'été, de plafond par case ni d'hiver vide.

Valeurs de référence depuis le résultat 70 (journal `2026-12-24_hiver-different.md` ; avant :
énergie 19 000, diffusion 0,1, hiver × 2, seuil de division 100).

- Grille torique de 32 × 32 cases. L'énergie totale (agents et cases) vaut **11 000** et ne
  change jamais (vers 230 agents l'été, 165 en fin d'hiver ; les cases portent environ 70 % de
  l'énergie). La nourriture est comptée en énergie : une unité vaut une unité.
- Ce qu'un agent dépense est **déposé sur sa case**. À chaque pas, avant les repas, chaque case
  garde 50 % de ce qu'elle porte et en donne 12,5 % à chacune de ses quatre voisines
  (**diffusion** d = 0,5) : un dépôt diffuse avant de pouvoir être mangé, sinon rester sur place
  en mangeant serait gratuit.
- Au départ, 300 agents à 25 ; le reste de l'énergie est réparti également sur les cases.
- L'été dure 60 pas, l'hiver 30 (fixe, sans rampe) ; **l'hiver, toutes les dépenses sont
  multipliées par 3**. Le monde ne perd rien l'hiver : l'énergie circule plus vite des agents
  vers les cases. À × 4, des populations entières meurent pendant un hiver (résultat 69).
- Régime **sans saisons** (`saisons=False`) : les dépenses ne changent pas l'hiver ; le
  calendrier ne règle plus que la mesure h. h n'y est pas inutile : il peut servir d'horloge
  (résultat 65).

## L'agent (`simsbn.modele.Corps`, `Vie`)

Un génotype est une matrice de poids `W[i, j]` (arc i → j) sur les nœuds e, h, c1 … cn (le
cerveau, n = 3), et les moteurs ingérer, avancer, droite, gauche ; poids entiers dans [−2, 2].
Arcs possibles : perception → cerveau, cerveau → perception, cerveau → cerveau, cerveau →
moteur, et perception → moteur (les **réflexes**, depuis le résultat 62) : 41 poids pour n = 3.

À chaque pas du milieu, un pas d'agent :

1. **Agir** (après la diffusion du milieu) : les moteurs allumés au pas précédent agissent.
   Tourner d'un quart de tour (les
   deux virages ensemble s'annulent), puis avancer d'une case dans le cap, puis ingérer :
   toute la nourriture de la case, partagée à parts égales entre ceux qui y mangent.
2. **Payer** : métabolisme 1, plus 1 par moteur allumé, plus 0,1 par nœud du cerveau ou de
   perception allumé, plus 0,03 par unité de |w| de chaque arc qui part d'un nœud allumé (le
   coût des connexions, depuis le résultat 64), le tout × 3 l'hiver ; la dépense (au plus
   l'énergie de l'agent) est déposée sur sa case. Énergies décimales.
3. **Mesurer** : m_e = variation d'énergie du pas / 20 (`Monde.echelle_e`, la valeur du monde
   d'avant), bornée à [−1, 1], négative quand l'énergie baisse ;
   m_h = 1 l'hiver, 0 l'été.
4. **Mettre à jour**, ensemble : un nœud du cerveau s'allume si
   Σ_cerveau w·x + Σ_perceptions w·x_p·m_p > 0 ; un nœud de perception s'allume si ce que le
   cerveau lui envoie est > 0 ; un moteur s'allume si Σ_cerveau w·x (le cerveau d'avant la
   mise à jour) + Σ_perceptions w·x_p·m_p > 0. Ce qu'on perçoit au pas t touche le cerveau et,
   par les réflexes, l'action à t + 1 ; par le cerveau, l'action à t + 2.

Mort à 0. À 50 (seuil de division, depuis le résultat 66 ; 100 avant), division sur place : l'énergie est partagée en deux, les deux filles
reçoivent un nouveau numéro, et chacune mute, chaque poids avec la probabilité 1/96 (une autre
valeur de [−2, 2]). L'enfant prend un cap au hasard. Au départ, 300 génotypes au hasard,
énergie 50, états au hasard.

## Les modèles nuls

- **Sans saisons** : même monde, même agent, mais h ne porte aucune information ; c'est le nul
  de tout ce qui touche à la saison (écoute de h, conduite d'hiver).
- **Le génotype fantôme** : chaque agent porte un second génotype, copié et muté comme le sien
  à chaque division, mais jamais lu. Il a exactement la généalogie de la population (mêmes
  naissances, mêmes morts, mêmes goulots) sans être sélectionné : c'est le nul de toute mesure
  portant sur un génotype. Au départ, il est égal au génotype.

## Les mesures (`experiments/modele/run.py`, une ligne par population et par année)

| mesure | définition |
|---|---|
| `effectif_ete`, `effectif_hiver`, `perte_hiver` | agents en fin d'été, en fin d'hiver ; 1 − rapport |
| `mange_*`, `avance_*`, `tourne_*` | part des pas-agents de la saison où le moteur agit (`_ete`, `_hiver`) |
| `ecoute_e_*`, `ecoute_h_*` | part des pas-agents où le nœud de perception est allumé |
| `noeuds_*` | nœuds du cerveau allumés en moyenne |
| `hibernants` | part des agents de la fin de l'hiver qui ont gardé au plus 0,5 moteur allumé en moyenne pendant l'hiver (dès le 3e pas) : mesurée dans la simulation |
| `naissances` | divisions par agent et par an (le renouvellement) |
| `energie_cases` | part de l'énergie du monde posée sur les cases à la fin de l'année |
| `reflexe_h_genome`, `reflexe_h_fantome` | part des génotypes (des fantômes) dont l'arc h → avancer est négatif (au hasard : 0,4) |
| `poids_genome`, `poids_fantome` | somme des \|w\| d'un génotype (d'un fantôme), en moyenne |
| `generation` | générations moyennes depuis le départ |

Le protocole d'hibernation (`simsbn.hibernation`, mesures `hiberne_*`) est retiré avec le
monde à apport (résultat 65) : il supposait des repas d'une case pleine et un hiver sans
nourriture.

## Une série

    PYTHONPATH=src python experiments/modele/run.py --arret
    PYTHONPATH=src python experiments/modele/compare.py modele_ete60_hiver30_<N>ans [AUTRE]
    PYTHONPATH=src python experiments/modele/voir.py

Options : `--ete`, `--hiver`, `--rampe` (0 : hiver fixe), `--energie`, `--diffusion`, `--hiver-cout`, `--noeud` (coût d'un nœud ; un moteur coûte 1), `--connexion`, `--rep`
(24 populations par régime), `--annees` ou `--arret` (par tranches de 5 ans jusqu'à la
convergence : pour chaque régime et chaque mesure suivie — perte d'hiver, avancer l'été,
avancer l'hiver, écoute de h l'été —, l'écart entre les 10 dernières années et les 10 d'avant tient
dans ± 2 points ; au plus 100 ans), `--graine`. `compare.py` donne la seconde moitié des années
avec intervalle à 95 % et les tests de permutation (régimes, génotype contre fantôme, deux
séries). `voir.py` écrit la page qui rejoue une population pas à pas (trois scènes : le départ,
un hiver du milieu, le dernier hiver) et vérifie l'effectif final.

## Où en est le modèle

Référence du **résultat 70** (`modele_ete60_hiver30_100ans`, 48 populations par régime, 100
ans ; c'était la série « × 3, 30 pas » du résultat 69) : 0 extinction ; environ 230 agents en
fin d'été, 165 en fin d'hiver (perte 0,28) ; **avancer 58 % des pas l'été, 8 % l'hiver** ;
**39 populations sur 48 s'arrêtent l'hiver** (avancer ≤ 20 %, au moins 30 points sous l'été),
12 ont la conduite X complète (avancer ≥ 80 % l'été) ; arc h → avancer négatif +0,30 au-dessus
du fantôme, h écouté 60 % des pas d'été ; 0,46 division par agent et par an, 113 générations en
100 ans. Avant : E0 et les essais du monde à énergie constante (résultats 65 à 69, sorties dans
`experiments/modele/out/avant_reference/`), et le monde à apport (résultats 61 à 64,
`out/apport/`).

## Coût des connexions (étape 4, 23 décembre)

`Monde(connexion=c)`, `run.py --connexion c` : à chaque pas, c × (somme des |w| des arcs qui
partent des nœuds allumés, du cerveau et de perception). Calculé par `cout_du_pas`, partagé
avec le protocole d'hibernation. Mesures `poids_genome` et `poids_fantome` : somme des |w| d'un
génotype, pour le comparer à son fantôme. Résultat 60 (été de 300 pas, hiver fixe) : le coût
élague les réseaux sans empêcher l'hibernation, mais la plupart des populations meurent au
premier hiver. Résultat 61 (été de 60 pas, rampe) : somme des |w| sous le fantôme de 2,2 (c =
0,01) et 4,2 (c = 0,03) avec l'hiver, 0,9 et 2,6 sans saisons ; 0 et 5 extinctions sur 24.
Résultat 64 (réflexes, 64 × 64) : à c = 0,01, presque rien (−0,3) ; à c = 0,03, −5,3 avec
l'hiver, 1 extinction sur 24 : **0,03 entre dans le modèle** (règle écrite avant).

## Arcs réflexes (23 décembre, gardés)

Huit arcs des perceptions e et h vers les quatre moteurs, pondérés par la mesure, au pas même
de la lecture. Résultat 62 (F0, 32 × 32, c = 0) : 98 % des génotypes coupent manger et avancer
par h (21 % des fantômes) ; avancer l'hiver 6 % (sans réflexes : 11 %), perte d'hiver 0,29
(0,35) ; 93 % des hibernants gardent le même état de cerveau de l'été à l'hiver (sans
réflexes : 0 %, et un nœud porte chez 32 %) : **le réflexe remplace la porte**. Quentin les a
gardés (23 décembre, 19 h 27).
