> **Document figé (23 décembre 2026).** Il décrit tous les modèles essayés jusqu'au résultat
> 58 de l'état du projet, dont le code est sur la branche `e-gradue` (commit `87f9dd3`). Le
> modèle courant, seul dans le code depuis l'allègement, est décrit dans
> [SIMULATION.md](SIMULATION.md) (journal `2026-12-23_allegement.md`).

# La simulation de référence

Ce document décrit, en un seul endroit, la simulation sur laquelle porte le projet depuis
le 15 novembre 2026 : le monde, l'agent, un pas de simulation, l'évolution, les mesures et
le protocole. Il est écrit à partir du code (branche `energie-milieu`, monde
`Monde(divide_at=40)` et corps `Corps(("ingérer", "nord", "sud", "est", "ouest"),
ticks=2)`), pas de mémoire. En cas d'écart, le code et ses tests font foi, et l'écart est
une erreur de ce document à corriger.

Les expériences passées sont des variantes de cette référence, ou des étapes qui l'ont
précédée ; la section 13 dit, pour chacune, ce qui diffère. Les résultats eux-mêmes sont
dans `journal/`.

## En un paragraphe

Sur une grille torique de 32 × 32 cases, de la nourriture tombe au hasard et chaque repas
laisse un déchet qui empoisonne ceux qui mangent ensuite au même endroit. Chaque agent est
un réseau booléen à signe (SBN) : un capteur d'un bit qui dit « mon énergie a monté »,
un cerveau de trois nœuds sans rôle attribué, et cinq moteurs qui lisent le cerveau
(ingérer, aller au nord, au sud, à l'est, à l'ouest). Les agents paient pour vivre, manger
et bouger, meurent à énergie nulle et se divisent à 40 d'énergie ; l'enfant hérite du
génotype avec, une fois sur deux, un poids changé. Personne ne choisit de « bon »
comportement : seuls survivent ceux qui mangent assez. La question est de savoir si cette
sélection donne des cerveaux décomposés (une partie qui en contrôle une autre) plus
souvent que le hasard.

## 1. La question (provisoire)

Dans ce monde, la sélection enrichit-elle les cerveaux en **partie contrôle** (PC, lue sur
les poids) ou en **nœud de contrôle** (PTBN), par rapport à une évolution sans sélection
(régime neutre) et à la loi uniforme des poids ? Le comportement (section 9) sert à savoir
ce que la sélection a produit.

Cette formulation reprend ce que mesurent les expériences ; elle reste à préciser avec
Quentin, en même temps qu'un témoin positif (un monde où l'on sait qu'une PC est
avantageuse).

## 2. Le monde

- **Grille** : 32 × 32 cases, torique (on sort par un bord, on rentre par l'autre).
- **Nourriture** : chaque case en porte un stock entier, de 0 à 5. À chaque pas, chaque
  case reçoit un nombre d'unités tiré selon une loi de Poisson de moyenne 200 / 1 024
  (environ 200 unités pour tout le monde) ; ce qui dépasserait 5 est perdu.
- **Déchet** : chaque case en porte un stock entier, sans plafond. Chaque unité de
  nourriture mangée ajoute une unité de déchet sur sa case. À chaque pas, chaque unité de
  déchet disparaît avec la probabilité 0,05. Le déchet ne porte pas d'énergie.
- **Poison** : un agent qui tente de manger sur une case qui porte w unités de déchet est
  empoisonné avec la probabilité w / 20 (certain à partir de 20).

## 3. L'agent

L'agent est un SBN de 9 nœuds, rangés dans cet ordre : le capteur, les trois nœuds du
cerveau (c1, c2, c3), les cinq moteurs.

    capteur ──► cerveau (c1, c2, c3) ──► moteurs (ingérer, nord, sud, est, ouest)
                  ▲      │
                  └──────┘   (le cerveau se lit lui-même, boucles comprises)

- **Génotype** : une matrice entière W de 9 × 9, où `W[i, j]` est le poids de l'arc
  i → j, dans [−3, 3]. **27 poids évoluent** : capteur → cerveau (3), cerveau → cerveau
  (9, boucles comprises), cerveau → moteurs (15). Les autres sont fixés : la boucle du
  capteur vaut 1 (sans effet, le capteur étant imposé par le monde), tous les autres
  valent 0. Le capteur ne lit rien, les moteurs ne lisent que le cerveau, et rien ne
  revient des moteurs.
- **Règle de chaque nœud** : un nœud s'allume si la somme pondérée de ce qu'il lit est
  strictement positive. Tous les nœuds se mettent à jour en même temps (mode synchrone).
- **Capteur** (« bien-être ») : vaut 1 si l'énergie de l'agent a augmenté au dernier pas
  du monde, 0 sinon. Concrètement, il vaut 1 quand l'agent a mangé une unité sans être
  empoisonné **et** n'avait pas plus d'un moteur de direction allumé (voir section 11).
- **Moteurs** : ce sont des nœuds SBN ordinaires, donc ils ont un pas d'agent de retard sur
  le cerveau (**lecture retardée**). « Ingérer » allumé : l'agent tente de manger.
  Chaque moteur de direction allumé déplace l'agent d'une case dans sa direction ; les
  effets s'additionnent (nord et est donnent une diagonale, nord et sud s'annulent).
- **Deux pas d'agent par pas du monde** (k = 2) : le capteur est tenu fixe, le cerveau et
  les moteurs se mettent à jour deux fois, et l'action du pas suivant est la valeur des
  moteurs à la fin. Ainsi l'agent peut réagir au capteur dès le pas suivant. Ces pas
  supplémentaires ne coûtent rien.

## 4. Un pas de simulation, dans l'ordre

0. **Actions** : chaque agent lit ses moteurs, calculés à la fin du pas précédent.
1. **Milieu** : la nourriture arrive (plafond 5) ; le déchet disparaît en partie.
2. **Déplacement** : chaque agent avance de la somme des directions allumées, sur le tore.
   On mange donc sur la case d'arrivée.
3. **Repas** : chaque agent qui tente de manger est d'abord exposé au poison (déchet de la
   case après l'étape 1, avant les repas de ce pas), **qu'il obtienne ou non de la
   nourriture**. Puis, case par case, les demandeurs sont rangés au hasard et les premiers
   reçoivent une unité chacun, tant qu'il en reste. Chaque unité mangée ajoute une unité
   de déchet.
4. **Énergie, capteur, cerveau** : l'énergie change (section 5), le capteur est recalculé,
   puis le cerveau et les moteurs font leurs deux pas d'agent avec ce capteur.
5. **Morts et naissances** : les agents à énergie nulle ou négative meurent, puis ceux qui
   ont au moins 40 se divisent (section 6).

## 5. Énergie et démographie

À chaque pas : énergie ← énergie + 4 × (unité mangée : 0 ou 1) − coût, avec

    coût = 1 (entretien) + 1 × (ingérer allumé) + 1 × (nombre de moteurs de direction allumés)
           + 4 × (empoisonné)

- Un agent meurt quand son énergie atteint 0 ou moins ; il ne laisse rien.
- Il n'y a ni vieillesse ni mort accidentelle : un agent bien nourri vit indéfiniment.
- **Bilan** : l'énergie entre sous forme de nourriture gardée sur les cases et sort par
  les dépenses ; le code tient ce bilan à chaque pas (`Vie.energie_totale`, `Vie.bilan`),
  et un test vérifie qu'il est exact. Le système est ouvert : il n'est pas à énergie
  constante.

## 6. Évolution : héritage et mutation

- **Division** : un agent qui atteint 40 d'énergie se divise. L'enfant reçoit la moitié de
  l'énergie (arrondie vers le bas), naît sur la même case, avec une copie de l'état du
  cerveau, des moteurs et du capteur du parent. C'est une fission : le parent continue, et
  rien ne distingue l'enfant du parent sinon une éventuelle mutation.
- **Mutation** : avec la probabilité 0,5 par naissance, un des 27 poids qui évoluent,
  tiré au hasard, prend une des 6 autres valeurs de [−3, 3], tirée au hasard. Au plus une
  mutation par naissance.
- **Lignée** : chaque agent garde le numéro de son ancêtre du pas 0.

## 7. Départ

300 agents, génotypes tirés uniformément (chaque poids qui évolue uniforme dans [−3, 3]),
placés sur des cases au hasard ; énergie 20 ; état du cerveau et des moteurs au hasard ;
capteur à 1. Toutes les cases ont 5 unités de nourriture, aucune n'a de déchet.

## 8. Paramètres

| Paramètre | Valeur | D'où vient la valeur |
|---|---|---|
| Grille | 32 × 32, torique | choix initial (14 novembre) |
| Apport de nourriture | 200 unités par pas, Poisson par case | valeur de départ (14 novembre), jamais recalibrée |
| Plafond par case | 5 unités | valeur de départ (14 novembre) |
| Disparition du déchet | 0,05 par unité et par pas | valeur de départ (14 novembre) |
| Seuil de poison (certain) | 20 unités de déchet | **calibré** le 14 novembre (10 → 20), avec des agents construits à la main, en lecture directe et avec division à 20 |
| Gain d'une unité mangée | 4 | valeur de départ (14 novembre) |
| Entretien, tentative de manger, moteur de direction | 1, 1, 1 | valeurs de départ (14 novembre) |
| Poison | 4 | valeur de départ (14 novembre) |
| Seuil de division | 40 | doublé le 15 novembre pour les saisons (réserve d'hiver), gardé depuis |
| Poids | entiers dans [−3, 3] | borne B₄ = 3 du stage : le réseau capteur + cerveau a 4 nœuds |
| Cerveau | 3 nœuds, sans étiquette | décision de Quentin (15 novembre) |
| Moteurs | 5 (ingérer, nord, sud, est, ouest), lecture retardée | décisions de Quentin (15 novembre) |
| Pas d'agent par pas du monde | k = 2 | décision de Quentin (15 novembre) ; k = 2 est le plus petit qui permet de réagir au pas suivant |
| Mutation | 0,5 par naissance | choix de Quentin (15 novembre) |
| Départ | 300 génotypes uniformes | choix de Quentin (15 novembre) |
| Durée | 20 000 pas | durée de référence depuis le 14 novembre |

## 9. Mesures

Toutes les mesures sont relevées par fenêtres de 100 pas.

**Comportement** (sur tous les agents et tous les pas de la fenêtre) :

- `manger_s`, `bouger_s` : part des pas où l'agent a « ingérer » allumé, ou au moins un
  moteur de direction allumé, selon la valeur s (0 ou 1) du capteur auquel l'action a pu
  réagir (avec k = 2, le dernier capteur calculé) ;
- **dépendance au capteur** = `bouger_0 − bouger_1`. C'est une mesure de population : elle
  peut venir de la réaction de chaque agent ou de la composition de la population. Elle
  ne voit pas un agent qui bouge toujours mais change de direction selon le capteur ;
- **persistance** : cosinus entre deux déplacements nets successifs d'un même agent, compté
  quand il se déplace aux deux pas (0 pour une marche au hasard, 1 pour un cap constant) ;
- démographie et milieu : effectif, naissances et morts par pas, part des repas tentés qui
  sont servis ou empoisonnés, nourriture et déchet par case, énergie entrée et dépensée.

**Structure** (sur le cerveau seul, trois nœuds ; le capteur et les moteurs sont hors
mesure), part de la population qui a la propriété à la fin de la fenêtre :

| Mesure | Définition | Loi uniforme |
|---|---|---|
| PC de 1 nœud (`pc1_po2_poids`) | un nœud du cerveau ne reçoit aucun poids non nul des deux autres (sa boucle et le poids venant du capteur ne comptent pas) | 6,00 % |
| PC de 2 nœuds (`pc2_po1_poids`) | un nœud du cerveau n'envoie aucun poids non nul aux deux autres : les deux autres forment la partie contrôle, lui la partie opérative | 6,00 % |
| PTBN (`controle_cerveau`) | la dynamique du cerveau, **capteur fixé à 0**, a un nœud de contrôle (un nœud dont la valeur suivante est toujours sa valeur actuelle) | 8,49 % |
| PSBN (`psbn_cerveau`) | de plus, la décomposition selon ce nœud ne contient que des SBN | 2,49 % |

Les valeurs de la loi uniforme sont exactes (calculées sur toutes les matrices). Le code
relève aussi d'autres mesures, secondaires ou abandonnées (scission SBN, contrôle interne,
deux nœuds de contrôle, PC lues sur la dynamique).

## 10. Comparaisons et protocole

- **Régime neutre** (`Monde(divide_at=40, neutral=True)`) : même agent, même départ, même
  mutation, mais la nourriture est tirée au sort entre les vivants (Poisson de moyenne 200
  unités par pas, une unité au plus par agent), chacun paie 2 par pas quoi qu'il fasse, et
  il n'y a ni poison ni effet de la position. Aucun comportement n'y a d'effet sur la
  survie. C'est le modèle nul de la **dérive** et de la **structure** ; ce n'est pas un
  modèle nul du **comportement** (le capteur n'y reçoit pas la même chose, et les moteurs
  n'y coûtent rien).
- **Loi uniforme** : la structure d'un cerveau aux poids tirés au hasard (tableau de la
  section 9), vers laquelle le neutre converge.
- **Générations** (depuis le 19 décembre) : chaque agent porte le nombre de divisions de
  sa lignée (`Vie.generation` ; une division fait passer le parent et l'enfant à la
  génération suivante) et le nombre de mutations qu'elle porte (`Vie.mutations`). La
  génération moyenne de la population avance de 2 × (naissances par agent et par pas).
  Le témoin fait environ 1,7 fois plus de générations par pas que le neutre ; comparer à
  pas égal lui donne donc plus de temps d'évolution (`journal/2026-12-19_generations.md`).
- **Protocole** : 24 populations indépendantes par régime, graine 0 (chaque population a
  son propre flux de nombres aléatoires), 20 000 pas. Une valeur par population : la
  moyenne des fenêtres de la seconde moitié (pas 10 001 à 20 000). Deux régimes se
  comparent par un test de permutation des populations sur la différence des moyennes
  (20 000 permutations, bilatéral, seuil 0,01), sans correction pour le nombre de tests.

## 11. Détails qui surprennent (lus dans le code)

Ces points découlent des règles ci-dessus mais n'étaient pas toujours décrits ainsi dans
les journaux ou l'état du projet.

- **Le capteur mesure un gain net, pas « avoir mangé sans poison ».** Avec deux moteurs de
  direction allumés, un repas sans poison coûte 1 + 1 + 2 = 4 et rapporte 4 : l'énergie ne
  monte pas, le capteur reste à 0. Sur une population du témoin (pas 3 000 à 6 000),
  c'est le cas de 1,6 % des repas sans poison : marginal, mais c'est une règle.
- **Le poison frappe toute tentative de manger**, même quand la case était vide ou qu'un
  autre agent a eu la nourriture.
- **« Bouger » compte les moteurs allumés, pas le déplacement net** : nord et sud allumés
  ensemble comptent comme « bouger » et coûtent 2, sans déplacer l'agent (0,2 % des pas
  avec un moteur de direction allumé, même population). La persistance, elle, utilise le
  déplacement net.
- **Le PTBN ne regarde que la face « capteur = 0 »** du cerveau. Un cerveau qui n'a un
  nœud de contrôle que quand le capteur vaut 1 n'est pas compté.
- **Les mesures de structure portent sur toute la dynamique**, y compris des états que
  l'agent ne visite jamais, et les PC lues sur les poids ignorent les poids venant du
  capteur.
- **Dans le neutre, les moteurs sont gratuits** : le coût est fixe (2), alors que dans le
  monde chaque moteur allumé coûte 1.
- **Les enfants naissent sur la case du parent avec le même état de cerveau** : une lignée
  commence en paquet synchronisé, ce qui explique les groupes alignés vus dans la page.

## 12. Ce qui reste arbitraire

Choix de Claude ou héritages, que Quentin n'a pas validés explicitement et qui pèsent sur
les résultats :

- le capteur de bien-être unique, qui mêle faim, concurrence, poison et coût des moteurs ;
- la règle du poison (toute tentative, probabilité proportionnelle au déchet) ;
- les paramètres du monde, fixés le 14 novembre pour un autre agent (lecture directe,
  déplacement au hasard, division à 20) et jamais revus depuis, dont le seuil de poison
  calibré avec des agents construits à la main ;
- la perte de la nourriture au-delà du plafond (c'est elle qui faisait la différence avec
  la variante à énergie fixe, résultat 16) ;
- la gratuité des pas d'agent (k) et l'absence de vieillesse ;
- la définition du neutre (coût fixe, moteurs gratuits) ;
- les mesures de structure (sur les poids, cerveau seul, tous les états).

## 13. Les expériences passées par rapport à cette référence

| Résultat | Ce qui diffère de la référence | Journal |
|---|---|---|
| 1 à 4 | pas de monde : évolution neutre, tâches à contexte, agents 1/3/1, table de simulabilité | `2026-11-14_*` |
| 5 | autre monde (deux ressources partagées, sans espace) | `2026-11-14_milieu-partage.md` |
| 6, 8, 9 | lecture directe (deux nœuds du cerveau sont « ingérer » et « bouger »), « bouger » va sur une case voisine au hasard, division à 20, mutation 0,1 ; régime mélangé (1 case) en plus | `2026-11-14_monde-dechet.md`, `2026-11-15_classes-de-pluripotence.md`, `2026-11-15_parties-controle-operative.md`, `2026-11-15_lecture-structurelle.md` |
| 7 | deux moteurs (ingérer, bouger au hasard), avec ou sans retard, k = 1, division à 20, mutation 0,1 | `2026-11-15_moteurs-lecteurs.md` |
| 10, 11 | lecture directe, saisons (été 40 / hiver 8 puis 80 / 20), division à 20 puis 40 | `2026-11-15_saisons-cachees.md`, `2026-11-15_saisons-reserve.md` |
| 12 | deux moteurs (ingérer, bouger au hasard), k = 1, 2 ou 4, division à 20, mutation 0,1 | `2026-11-15_rythme-agent.md` |
| 13 | cinq moteurs, k = 2 comme la référence, mais division à 20 et mutation 0,1 | `2026-11-15_directions-absolues.md` |
| 14 | comme le 13, mais départ de 300 clones d'un fondateur, mutation 0 à 1 | `2026-11-15_fondateur-unique.md` |
| 15 | la référence, avec saisons (été 80, hiver 20) ; son régime « sans saisons » **est** la référence ; prolongé à 100 000 pas | `2026-11-15_saisons-directions.md` |
| 16 | la référence (« témoin ») et cinq variantes du flux d'énergie : recyclage, énergie fixe, diffusion, accidents, cadavres | `2026-11-17_energie-milieu.md` |

## 14. Où est quoi dans le code

| Fichier | Contenu |
|---|---|
| `src/simsbn/monde.py` | le monde (`Monde`), le corps (`Corps`), la population qui vit (`Vie.step` : le pas de la section 4) |
| `src/simsbn/milieu.py` | `step_brains` : mise à jour du cerveau par le capteur et lui-même |
| `src/simsbn/agents.py` | `Architecture` : ordre des nœuds, poids qui évoluent, tirage uniforme |
| `src/simsbn/evolution.py` | `mutate` : la mutation d'un poids |
| `src/simsbn/structure.py` | mesures de structure et loi uniforme exacte |
| `src/simsbn/stats.py` | test de permutation |
| `experiments/energie/run.py` | le protocole complet le plus récent (témoin = référence) |
| `experiments/monde_dechet/voir.py` | la page qui rejoue une population |

## 15. Nouvelle version : le capteur dans le cerveau

Décidée avec Quentin le 19 décembre, à partir de son idée : le cerveau peut créer des
sensations, mais un stimulus extérieur l'emporte de loin sur ce que le cerveau produit
seul (« on peut imaginer une image, mais la voir est bien plus fort »). Elle est codée
comme une option (`Corps(..., ticks=3, capteur_interne=True)`, poids dans [−2, 2]) ;
les sections 1 à 14 décrivent l'ancienne version, toujours disponible et inchangée.
Premier témoin : `journal/2026-12-19_capteur-interne.md`.

**Pourquoi.** Dans la version actuelle, le capteur ne lit rien du cerveau, par
construction : dans le réseau complet, chaque agent a donc une partie contrôle (le
capteur) et une partie opérative (le cerveau), que nous imposons. C'est pour cela que le
capteur était sorti des mesures. Ici, cette séparation devient un trait qui évolue : si la
sélection garde une perception que le cerveau ne perturbe pas, c'est une partie contrôle
qui émerge au lieu d'être construite.

**Configuration minimale.** Le cerveau a **3 nœuds, dont le capteur** : s (capteur),
c1, c2. On commence petit (choix de Quentin) : un effet, même faible, dans une
configuration minimale est déjà informatif, et l'on pourra agrandir le cerveau ensuite.
Avantage : la face « stimulus absent » est un SBN ordinaire de dimension 3, celle du
stage, dont les lois sont connues exactement.

**Règle du capteur.** Avec e le stimulus extérieur (1 si l'énergie a monté au dernier pas
du monde, 0 sinon) :

    s ← [ E·e + w_ss·s + w_1s·c1 + w_2s·c2 > 0 ]

où E dépasse tout ce que le cerveau peut ajouter (E = 3B + 1, B étant la borne des poids).

- Stimulus présent (e = 1) : le capteur est allumé, quoi que fasse le cerveau.
- Stimulus absent (e = 0) : le capteur est un nœud ordinaire, que le cerveau peut allumer
  (imagination) ou entretenir par sa boucle (persistance).
- La version actuelle est le cas particulier w_1s = w_2s = 0, w_ss ≤ 0.

**Le reste de l'agent.**

- c1 et c2 lisent s, c1 et c2 : `c ← [w_sc·s + w_1c·c1 + w_2c·c2 > 0]`.
- Les cinq moteurs lisent les trois nœuds, **capteur compris** (« les moteurs voient tout
  le cerveau » ; cela permet des réflexes capteur → moteur), avec un pas d'agent de
  retard comme aujourd'hui.
- Poids qui évoluent : cerveau → cerveau (9, boucle du capteur comprise) et cerveau →
  moteurs (15), soit **24**. Le poids E du stimulus est fixe.
- Le reste du monde, de l'énergie, de la démographie et de l'évolution est inchangé.

**Mesures de structure.** Sur les trois nœuds du cerveau, capteur compris ; le stimulus
extérieur est hors du réseau. **Toutes les parties contrôle** sont comptées, qu'elles
contiennent le capteur ou non (distinguer les deux cas viendra plus tard).

- Lues sur les **poids** (la définition, décision du 15 novembre) : PC de 1 nœud (un nœud
  ne reçoit aucun poids non nul des deux autres) et PC de 2 nœuds (un nœud n'envoie aucun
  poids non nul aux deux autres).
- Lues sur la **dynamique**, à côté : PTBN et PSBN de la face « stimulus absent », qui est
  un SBN de dimension 3 au sens du stage. Sur la face « stimulus présent », le capteur
  est fixé à 1 : ses poids entrants n'y ont aucun effet.
- La lecture sur les poids est aussi pertinente pour le capteur que pour les autres nœuds,
  puisque le cerveau décide quand le stimulus est absent. Il reste la limite générale déjà
  connue : un poids non nul peut être sans effet.

**Lois nulles (poids uniformes)** : PC de 1 nœud et de 2 nœuds, chacune 1 − (1 − 1/(2B+1)²)³,
soit 6,00 % avec B = 3 et 11,53 % avec B = 2 ; PTBN et PSBN de la face « stimulus absent »
8,49 % et 2,49 % avec B = 3, 9,30 % et 2,99 % avec B = 2 (lois exactes déjà calculées pour
un cerveau de 3 nœuds).

**Deux choix tranchés par Quentin le 19 décembre :**

1. **Borne des poids B = 2** (donc E = 7). [−3, 3] venait de B₄ (réseau capteur + cerveau
   de 4 nœuds) ; le réseau a maintenant 3 nœuds, et B₃ = 2 réalise déjà toutes les
   fonctions à seuil de 3 entrées. L'espace des génotypes passe de 7²⁴ à 5²⁴, et les poids
   nuls deviennent plus fréquents.
2. **k = 3 pas d'agent par pas du monde.** Le capteur étant un vrai nœud, le stimulus met
   un pas d'agent à l'allumer, puis un autre à atteindre c1 et c2 ; avec k = 2, l'agent ne
   pourrait réagir au pas suivant que par un réflexe capteur → moteur. Quentin note qu'un
   temps de réponse court pourrait donner un sens à une notion de réflexe, à explorer plus
   tard.

**Trois types de nœuds et durée du forçage** (Quentin, 19 décembre après-midi ;
`journal/2026-12-19_perception-impulsion.md`). Le stimulus est porté par un **nœud de
perception** e, distinct du cerveau :

| type | nœuds | état | règles de poids |
|---|---|---|---|
| perception | e | écrit par le monde : 1 si l'énergie a monté au dernier pas du monde | aucun arc entrant ; un seul arc e → s, de poids fixe E = 3B + 1 = 7 (hors de la borne, ne mute pas) |
| cerveau | s, c1, c2 | mis à jour par le réseau | 9 poids qui évoluent dans [−B, B] |
| moteurs | les cinq moteurs | lisent le cerveau, avec un pas interne de retard | 15 poids qui évoluent dans [−B, B] ; le cerveau ne les lit pas |

Le monde réécrit l'état de e (c'est un nœud d'interface) ; il ne réécrit jamais l'état d'un
nœud du cerveau : le stimulus agit comme un biais sur s, ce qui reste dans le formalisme des
SBN. Changer les règles de poids de e (plusieurs arcs, un poids non dominant, qui évolue)
mettrait une plus grande partie du cerveau sous influence ; c'est laissé pour plus tard.

**Durée du forçage** (`Corps(..., forcage=d)`) : quand le stimulus est présent, e reste
allumé pendant les d premiers des k pas internes.
- d = k (par défaut) : **contrôle**, la règle décrite plus haut ; récepteur tonique.
- d = 1 : **impulsion** ; récepteur phasique. Le capteur est allumé à la fin du premier pas
  interne, puis le cerveau évolue seul (face « stimulus absent ») pendant les k − 1 pas
  suivants. Avec k = 1, les deux règles se confondent.

**Imagination** (mesure ajoutée) : part des agents dont c1 ou c2 a un poids positif vers le
capteur, c'est-à-dire dont le cerveau peut allumer le capteur sans stimulus. Loi uniforme
(B = 2) : 1 − (3/5)² = 64 %.

**Contexte des mesures de comportement** : le stimulus (ce que le monde donne), pas l'état
du capteur.

**Mutation par poids** (décisions de Quentin, 19 décembre ; `Vie(..., par_poids=True)`) :
une division crée deux enfants, le parent et l'enfant. Chacun mute poids par poids : chaque
poids qui évolue change avec la probabilité 1/96 et prend alors une autre valeur de la borne,
tirée au hasard. Avec 24 poids, cela fait 0,25 mutation par génération le long d'une
lignée, comme l'ancienne règle (« avec la probabilité 0,5, l'enfant seul mute d'un poids »),
qui reste celle par défaut. Premier témoin : `journal/2026-12-19_mutation-par-poids.md`.
Avec cette règle, **une division est la fin de l'agent** : les deux filles reçoivent un
nouveau numéro (`Vie.divided` donne les numéros des agents qui se sont divisés au dernier
pas) ; la lignée (numéro de l'ancêtre du pas 0) est inchangée. Ce n'est qu'une étiquette :
la simulation reste identique. Chaque agent porte aussi son pas de naissance
(`Vie.born_at`) ; `Vie.ended_ages` donne l'âge des agents finis au dernier pas (morts, et
divisés avec cette règle), et `stats()["longevite"]` leur âge moyen sur la fenêtre de
relevé.

**Conséquences.** Les résultats passés ne sont plus directement comparables : le témoin
de la nouvelle version sera à refaire. Le témoin artificiel (avantage donné aux agents à
partie contrôle) sera défini sur ces nouvelles mesures.


## 16. Saisons : nourriture périssable, hiver vide, seuil de division

Trois options du monde, ajoutées le 19 décembre pour que manger cesse d'être rentable en
hiver (aux résultats 4, 13 et 20, le stock d'été nourrissait l'hiver).

- **Nourriture périssable** (`Monde(pourriture=ρ)`) : chaque unité posée disparaît avec la
  probabilité ρ à chaque pas, toute l'année. Piste abandonnée : à ρ = 0,05 l'hiver reste
  rentable, au-delà la population s'éteint (`journal/2026-12-19_nourriture-perissable.md`).
- **Hiver vide** (`Monde(hiver_vide=True)`, décision de Quentin) : à chaque pas d'hiver,
  avant les arrivées, la nourriture des cases disparaît (perdue, comptée dans le bilan).
  Une tentative de manger en hiver coûte 1, plus le risque de poison, et ne rapporte rien.
  Sans effet en régime neutre (l'hiver n'y apporte déjà rien).
- **Seuil de division** (`divide_at`, 40 dans la référence) : avec un hiver vide et un
  seuil de 40, toute population s'éteint au premier hiver, même de 10 pas (réserve de 20 en
  moyenne, dépense de 3 par pas pour un agent actif). Le seuil plafonne la réserve ; un
  nouveau-né, comme un agent du départ, a la moitié du seuil.

Réglage retenu par une règle fixée d'avance (`journal/2026-12-19_hiver-vide.md`) : **été de
80 pas, hiver vide de 14 pas, seuil de division 100**, dans les trois régimes (saisons,
sans saisons, neutre à saisons). C'est la limite : avec un hiver plus long, ou un seuil de
80, des populations s'éteignent.

Options ajoutées ensuite, toutes nulles par défaut (résultats 26 à 35) : coûts de manger et
de bouger (`eat_cost`, `move_cost`), limite de nourriture par case (`food_cap`), apport
d'été (`inflow`), durée de l'été et de l'hiver, premier été plus long (`premier_ete`),
hivers progressifs (`hiver_rampe` : l'hiver de l'année k dure min(hiver, départ +
hiver_rampe × k), avec `hiver_depart` pour le départ, égal à `hiver_rampe` par défaut).
Réglage le plus récent (résultat 35) : été 300, hiver vide de 20 pas la première année puis
+1 par an jusqu'à 25, apport 800, seuil de division 100, perception en impulsion.

## 17. Temps interne et attracteurs : ce qu'un cerveau peut faire sans stimulus

Analyse du 19 décembre (idée de Quentin, précisée par Claude ;
`journal/2026-12-19_attracteurs.md`). Elle vaut pour le capteur interne (section 15), cerveau
de 3 nœuds, et pour toute période où le stimulus reste éteint, comme l'hiver vide.

**Le cerveau tourne seul.** Sans stimulus, le cerveau suit sa face « stimulus absent », un
SBN ordinaire de dimension 3 (le nœud de perception est éteint ; les moteurs lisent le
cerveau sans rien lui renvoyer ; l'énergie n'y entre pas). Les moteurs lisent le cerveau
avec un pas interne de retard, et l'action est lue à la fin des k pas internes : l'agent
voit donc la trajectoire de cette face **échantillonnée tous les k pas internes**.

**Conséquences** (vraies pour tout cerveau de 3 nœuds) :

1. *Transitoire borné.* Depuis n'importe quel état, la face atteint un attracteur en au plus
   2³ − 1 = 7 pas internes, soit au plus ⌈7 / k⌉ pas du milieu. Ensuite, tant que le
   stimulus reste éteint, le comportement est périodique et ne dépend que de l'attracteur
   atteint. Une oscillation qui dure demande un cycle.
2. *Repliement.* Un cycle de L pas internes se répète tous les L / pgcd(L, k) pas du milieu.
   S'il est de longueur divisant k, l'agent ne voit rien osciller ; on dit qu'un cycle est
   *visible* au rythme k si cette période vaut au moins 2.
3. *Comptage borné.* Cesser de manger après N échecs est un transitoire suivi d'un point
   fixe : N ne peut pas dépasser ⌈7 / k⌉. À k = 3, aucun cerveau de 3 nœuds ne peut cesser
   de manger après 4 échecs. Une baisse plus tardive de la part qui mange, dans une
   population, ne peut venir que de sa composition (morts, mélange de génotypes). Pour
   compter plus loin : un k plus petit, ou un cerveau plus grand (avec 4 nœuds, le
   transitoire peut aller jusqu'à 15 pas internes).
4. *Mémoire par plusieurs attracteurs.* Un comportement qui dépend du passé peut aussi venir
   de plusieurs points fixes, entre lesquels le stimulus fait passer le cerveau. L'état nul
   est toujours un point fixe d'un SBN.

**Loi exacte** (`simsbn.attracteurs.null_law`, sur les 5⁹ = 1 953 125 cerveaux de poids
dans [−2, 2]) : plus long transitoire 7 pas internes, au plus 3 pour 94 % des cerveaux ;
plus long cycle 1 (72,4 %), 2 (24,3 %), 3 (2,5 %), 4 (0,7 %), 5 (0,1 %), 6 (0,01 %),
jamais 7 ni 8 ; au moins un cycle 27,6 % ; au moins deux attracteurs 78,4 %. Part des
cerveaux ayant un cycle visible : 27,6 % à k = 1 ; 3,3 % à k = 2 ; 25,2 % à k = 3 ; 2,6 % à
k = 4 ; 27,5 % à k = 5. À k = 4, un rythme de période 2 en pas du milieu est impossible (il
faudrait un cycle de 8).

**Mesures** (`simsbn.attracteurs`, relevées chaque année à la fin de l'hiver par
`experiments/saisons_interne/run.py`) : `cycle_absent` (la face a un cycle),
`cycle_visible` (un cycle visible au k de l'expérience), `multi_attracteurs` (au moins deux
attracteurs), et `oscille` (l'état actuel du cerveau mène à un cycle visible : l'agent
oscille tant que le stimulus reste éteint). Elles ne tirent aucun nombre au hasard. Elles
répondent en partie au point ouvert « quelle mesure capterait un comportement point fixe
ici, cycle là » : les attracteurs de chaque face.

**Vérifications** (résultats 36 et 37) : dans les deux régimes spatiaux, 87 à 98 % des
cerveaux évolués ont un cycle visible (25 % au neutre), et tout rythme de période 2 net
s'accompagne d'agents sur un cycle visible. En changeant k, la période observée suit
L / pgcd(L, k) : période 2 à k = 3 et 5, jamais à k = 4 ; période 3 à k = 4 et 5, jamais à
k = 3. À k = 4, 18 populations sur 24 s'éteignent (journaux `2026-12-19_attracteurs.md` et
`2026-12-19_rythme-k.md`).

**Coût minimal d'une attente** (journal `2026-12-20_convergence.md`). Le stimulus n'arrive
qu'après un repas réussi : pour savoir que la nourriture est revenue, l'agent doit essayer de
manger au moins une fois par période de son attracteur. À 3 nœuds (B = 2) et k = 3, avec la
lecture des moteurs (poids dans [−2, 2], sans biais), la plus petite part de pas à manger qui
respecte cette condition est 1/5 (période 5). Un pas d'hiver coûte donc au moins 1,2 (1,25 en
période 4, 1,5 en période 2 sans bouger). Les agents évolués de la rampe lente paient
environ 2,0.

## 18. Cerveau de n nœuds (20 décembre)

Avec le capteur interne, `Corps(cerveau=n)` donne un cerveau de n nœuds (s, c1, …,
c(n−1)) ; les cinq moteurs lisent les n nœuds ; le poids du stimulus vaut n × B + 1 (9 à 4
nœuds, 11 à 5 nœuds avec B = 2), toujours plus que tout ce que le cerveau peut ajouter au
capteur. La version de référence (n = 3) est inchangée : une empreinte d'une courte
simulation, relevée avant la généralisation, est vérifiée par un test
(`tests/test_cerveau_n.py`). Options : `run.py --cerveau n`, `rythme.py --cerveau n`,
`voir.py --cerveau n` (la page dessine un cube par valeur de c3, et de c4).

Choix de Claude pour les premières simulations (résultat 39), à rediscuter : B = 2 pour
toutes les tailles (et non B_d du stage) ; taux de mutation par poids inchangé (1/96), donc
0,375 mutation par génération à 4 nœuds et 0,52 à 5 nœuds.

Mesures pour n ≥ 4 (`simsbn.structure.CerveauClassifierN`) : `controle_cerveau` (PTBN),
`psbn_cerveau`, `pc_poids` (une partie contrôle quelconque lue sur les poids) et `pc{s}_poids`
(une partie contrôle de s nœuds, s = 1 … n − 1). Lois uniformes estimées sur 200 000
cerveaux (`sampled_brain_law`, `simsbn.attracteurs.sampled_law`,
`experiments/attracteurs/loi_n.py`). Mesure ajoutée pour toutes les tailles :
`multi_non_nul`, au moins deux attracteurs autres que l'état nul.

## 19. Arcs de perception (20 décembre)

Décision de Quentin : le nœud de perception e est hors du cerveau, et ses arcs figurent dans la
matrice, au lieu de la règle implicite « le stimulus entre dans s avec le poids E ».
`Corps(perception_arcs=True)` (`run.py --perception`, `rythme.py --perception`,
`voir.py --perception`) :

- e est le nœud d'entrée 0 de la matrice ; le cerveau a n nœuds sans étiquette (c1 … cn), les
  moteurs suivent. e n'a aucun arc entrant ni d'arc vers les moteurs.
- Arc e → cj dans {−E, 0, +E}, avec E = n × B + 1 (7 à 3 nœuds), toujours plus que ce que le
  cerveau peut ajouter. Stimulus présent : +E allume le nœud, −E l'éteint, 0 le laisse au
  cerveau. Stimulus absent : face « stimulus absent » inchangée.
- Population de départ : chaque arc tiré parmi les trois valeurs. Mutation par poids, au même
  taux que les autres poids, vers une autre des trois valeurs (`mutate_choices`).
- L'ancienne règle (arc unique e → s, fixe) est le cas (+E, 0, 0) : même cerveau, mêmes
  moteurs (testé).
- Les mesures du cerveau portent sur le bloc cerveau et moteurs (sans la ligne et la colonne
  de e). Mesures des arcs : `arcs_controles`, `arcs_aucun`, `arcs_tous`, `arcs_positifs`
  (loi exacte : 2/3, (1/3)^n, (2/3)^n, 1/2). « Imagination » n'a plus de sens et n'est plus
  affichée dans la page.

Premier résultat (résultat 40, journal `2026-12-20_perception-arcs.md`) : comportement d'hiver
inchangé ; la sélection élimine les arcs inutiles (aucun arc) et mortels (trois arcs à −E,
qui envoient le cerveau dans l'état nul, un piège).

## 20. Moteurs relatifs : avancer, tourner à droite, tourner à gauche (20 décembre)

Décision de Quentin : un moteur pour avancer, un pour tourner à droite et un pour tourner à
gauche, pour garder la symétrie sans aléatoire ; coût de 1 par moteur allumé.
`Corps(motors=("ingérer", "avancer", "droite", "gauche"))` (`run.py --relatif`,
`rythme.py --relatif`, `voir.py --relatif`) ; on ne les mélange pas aux directions absolues,
qui restent l'option par défaut et inchangée (empreinte testée).

- L'agent a un **cap** (nord, est, sud, ouest), état du corps hors du SBN, que le cerveau ne
  voit pas. Il est tiré au hasard à la naissance : agents de départ, et enfant à chaque
  division (le parent garde le sien). Ce hasard n'est tiré qu'avec ces moteurs.
- À chaque pas, les moteurs allumés au pas précédent agissent : **d'abord les virages**
  (droite : un quart de tour dans le sens horaire ; gauche : dans l'autre sens ; les deux
  ensemble s'annulent), **puis l'avance** d'une case dans le cap. Demi-tour en deux pas.
- Coût : entretien 1, plus 1 par moteur allumé (ingérer, avancer, droite, gauche), même si
  les deux virages s'annulent.
- Mesures : « bouger » est « avancer allumé » ; `dependance` est l'avance après un échec
  moins après un repas ; nouvelles mesures `tourner_ete`, `tourner_hiver`,
  `dependance_virage` et `chiralite` ((D − G) / (D + G) sur les virages nets).
- Génome : 24 poids qui évoluent avec les arcs de perception (3 arcs, 9 du cerveau, 12
  lectures), contre 27 avec les directions absolues.

Premier résultat (résultat 42, journal `2026-12-20_moteurs-relatifs.md`) : les virages
disparaissent (1 % des pas), les agents vont tout droit, et la moitié des populations reste
longtemps sur une stratégie aveugle qui perd beaucoup en hiver.

## 21. Sources fixes, diffusion, tout manger (20 décembre)

Décisions de Quentin : donner un intérêt au changement de direction en changeant d'abord la
répartition de la nourriture (une ou plusieurs sources fixes, une nourriture qui diffuse,
peut-être un déchet qui diffuse) ; puis « tout manger » : un agent qui mange prend toute la
nourriture de sa case. Options de `Monde`, nulles par défaut (empreintes testées) ; scripts :
`--sources --rayon --diffusion --pourriture --dechet --tout-manger`.

- `sources` (1, 4, 9… en grille régulière sur le tore) et `rayon_source` : l'apport d'été
  n'arrive que sur les cases à distance au plus `rayon_source` (distance euclidienne sur le
  tore) du centre d'une source. `part_sources` < 1 envoie le reste de l'apport partout (non
  retenu).
- `diffusion` : chaque unité de nourriture passe sur une case voisine avec cette probabilité,
  sans dépasser le plafond de la case d'arrivée ; `pourriture` : chaque unité disparaît avec
  cette probabilité à chaque pas. Il faut les deux pour un gradient de longueur finie.
- `diffusion_dechet` : le déchet diffuse de même, sans plafond, total conservé.
- `tout_manger` : un agent qui mange prend toute la nourriture de sa case, partagée à parts
  égales entre ceux qui y mangent au même pas (en énergie ; le reste de la division au
  hasard) ; une unité de déchet par unité mangée. Sans effet dans le neutre.
- Mesure par année : `distance_source`, distance moyenne des agents à la source la plus proche
  en fin d'été (au hasard : 6,14 avec 4 sources sur la grille de 32). `rythme.py --regime`
  lit aussi le régime sans saisons et donne les virages selon les pas depuis le dernier
  stimulus.

Monde retenu après calibrage (journal `2026-12-20_sources-diffusion.md`) : 4 sources de rayon 4,
apport 400, diffusion 0,5, pourriture 0,03, déchet 0,5, tout manger. Sans « tout manger » et
avec des sources petites et pleines, le monde n'est pas viable (départ meurtrier, capacité
limitée par le poison) ; avec un apport trop fort, les agents restent assis sur les sources.

Premier résultat (résultat 44) : sans hiver, avec les moteurs relatifs, les agents restent
près des sources et y tournent en rond (persistance 0,16) : ils tournent et avancent un pas
sur deux après un échec, presque jamais après un repas ; 85 % des cerveaux ont un cycle
visible. Avec l'hiver, 5 à 6 populations sur 24 s'éteignent.

## 22. Monde simplifié (20 décembre)

Décisions de Quentin (journaux `2026-12-20_calibrage-court.md`, `2026-12-20_source-unique.md`,
`2026-12-20_role-dechet.md`, `2026-12-20_monde-simplifie.md`) : **une seule source** de rayon 8
au centre (apport d'été 400, tout manger, diffusion 0,5, pourriture 0,03), **sans déchet ni
poison** (`Monde(dechet=False)`, `--sans-dechet`), **coût d'une tentative de manger 5**
(`--manger 5`), **division à 100**, **hiver vide de 15 pas** (rampe de 10 pas, +1 par an),
**30 ans**, neutre réduit à 8 populations (`--rep-neutre 8`). Moteurs relatifs (section 20),
arcs de perception (section 19), k = 3, 3 nœuds, B = 2, mutation par poids 1/96.

Pourquoi ces choix :
- une seule source fait évoluer les populations 3 à 4 fois plus vite que quatre (une seule
  population bien mélangée) ;
- sur la source, le déchet empoisonnait 95 % des tentatives de manger : il ne disait plus où
  aller et n'agissait que comme un coût fixe d'environ 4 par tentative ; un coût de manger de 5
  sans déchet donne le même comportement, été et hiver. Ce coût fait qu'un petit repas ne fait
  plus monter l'énergie : le capteur signale alors une case riche ;
- avec la division à 50, l'hiver tuait toutes les populations ; la division à 100 laisse des
  réserves pour un hiver de 15 pas.

Le neutre, nul de la dérive, garde le coût de manger de référence (1) quand « tout manger »
est actif : avec 5, il s'éteindrait (un repas y vaut une seule unité).

Premier résultat (résultat 48) : 0 et 1 extinction sur 24 ; repas rythmés l'hiver 88 % ; virages
après un échec et cycles visibles (90 %) l'été ; les directions absolues ne survivent pas.

**Arrêt à la convergence** (journal `2026-12-20_arret-convergence.md`) : `run.py --arret`
(`--annees-max`, `--tranche 5`, `--fenetre 10`, `--seuil 0,02`). Les populations avancent par
tranches et reprennent exactement là où elles s'étaient arrêtées (testé). Après chaque tranche,
pour chaque régime non neutre et chaque mesure de `STOP_MEASURES` : écart, par population, entre
les 10 dernières années et les 10 d'avant ; moyenne et intervalle à 95 % sur les populations ;
tolérance ± 2 points (parts), ± 5 % (effectif) ; convergée si l'intervalle tient dans la
tolérance, ou si l'écart moyen y tient sans tendance nette. Arrêt quand tout a convergé, ou à
la durée maximale. Vérifications imprimées et gardées dans `<nom>_convergence.csv` ; la page
affiche un panneau « Convergence de l'expérience » (courbes et verdict, recalculé même pour
une simulation de durée fixe). Monde simplifié : arrêt à 60 ans (résultat 49).

## 23. Signal d'hiver (20 décembre)

Décision de Quentin (journal `2026-12-20_signal-hiver.md`) : chercher le contexte minimal qui
fait émerger la pluripotence, en commençant par **un seul signal, au premier pas de l'hiver**.
`Corps(signal_hiver=True)` (`run.py --signal`, `voir.py --signal`) : un second nœud de
perception h, hors du cerveau (lignes 0 = e, 1 = h ; le cerveau commence à la ligne 2), reçoit
une impulsion au premier pas de chaque hiver, pour tous les agents, au même pas interne que le
stimulus. Ses arcs h → cerveau valent −E, 0 ou +E et mutent comme ceux de e. Le calendrier est
celui du régime saisons pour tous les régimes (`Vie.cue_world`) : dans le régime sans saisons, le
signal arrive aux mêmes pas sans rien annoncer. La fin de l'hiver n'est pas signalée : l'agent la
découvre par un repas réussi (e). Un seul signal, parce qu'avec deux (début et fin de l'hiver)
le cerveau pourrait hiberner dans l'état nul sans aucune partie contrôle.

Mesures (`run.py`) : `signal_arcs` (part des arcs h → cerveau non nuls) ; `verrou` (un nœud de
contrôle du cerveau, qui garde sa valeur dans tous les états sans entrée, que h et e poussent en
sens contraires) ; `verrou_lu` (un verrou qui agit sur un autre nœud ou sur un moteur) ;
`verrou_h` (un nœud de contrôle que h force). Loi (200 000 génotypes au hasard, 3 nœuds) : 66,6 %,
2,14 %, 2,14 %, 6,28 %. Avec le signal, l'arrêt à la convergence suit aussi `bouger_hiver` et
`verrou_lu`.

Tests du plafond (`experiments/signal/plafond.py`, `greffe.py`, sans mutation) : un agent
pluripotent construit à la main (une PC d'un nœud f, verrou allumé par h et éteint par un repas,
qui retient le mouvement ; une PO de deux nœuds en battement) bat le même agent sans PC en
compétition, mais perd contre les évolués du résultat 49, meilleurs l'été. Greffé sur les
évolués comme quatrième nœud, le même verrou coupe le mouvement d'hiver (0,26 → 0,02), baisse la
perte d'hiver (80 → 73 %) et l'emporte faiblement en compétition (68 % des agents après 10 ans,
5 populations sur 6). Évolution avec le signal : résultat 50 (journal).

**Signal au début de l'été** (Quentin, 20 décembre, 19 h 39) : `Corps(moment_signal="printemps")`
(`run.py --signal-printemps`, `voir.py --signal-printemps`) : la même impulsion arrive au
premier pas de chaque été ; le début de l'hiver n'est plus annoncé. Mesure de l'hibernation
(`memoire.py --printemps`) : l'agent dort s'il n'allume aucun moteur pendant les 5 derniers pas
d'un hiver sans repas, et le signal le réveille s'il tente alors de manger dans les 3 pas qui
suivent, et pas sans lui. Résultat : le signal d'été ne sert pas (résultat 50, journal).

## 24. Grille uniforme sans déchet, avec le signal d'hiver (20 décembre)

Décision de Quentin (journal `2026-12-20_grille-uniforme.md`) : la source complexifie le
contexte ; revenir à une grille uniforme sans déchet pour avoir deux comportements gagnants
clairs. Monde simplifié (section 22) sans la source : l'apport d'été tombe sur des cases au
hasard dans toute la grille, sans diffusion ni pourriture (choix de Claude), plafond 5, tout
manger, manger coûte 5, division à 100, hiver vide de 15 pas (rampe), moteurs relatifs, arcs de
perception, signal au début de l'hiver (section 23). **Apport 800** : à 400, les populations
meurent au printemps (la grille repart vide et un repas rentable demande 4 à 5 pas) ; 800 est
le plus petit apport qui passe le contrôle de viabilité. Commande : `run.py --vide --hiver 15
--division 100 --impulsion --manger 5 --apport 800 --ete 300 --rampe 1 --depart 10 --perception
--relatif --tout-manger --sans-dechet --signal --rep-neutre 8 --arret`. Résultat 51.

## 25. Relevé des sœurs (20 décembre)

Question de Quentin (journal `2026-12-20_soeurs.md`) : mesurer l'effet des mutations sur les
sœurs. `Vie.record_sisters = True` relève, sans changer le déroulement (testé) : à chaque
division, pour chaque fille, son numéro, celui de sa sœur et de leur parent, le pas, les poids
mutés et le génotype du parent (`Vie.sister_births`) ; à chaque fin, le numéro, le pas et la
cause (`Vie.sister_ends`). `experiments/signal/soeurs.py` rejoue les populations à l'identique
et compare, dans chaque paire, la sœur mutée à la sœur intacte : R, se divise avant de mourir
(nées l'été) ; W, lignée vivante à la fin de l'hiver (nées dans les 60 derniers pas de l'été) ;
les paires sans mutation donnent le bruit. Résultat 52.

## 26. Un pas d'agent par action, perceptions commandées par le cerveau (23 décembre)

Décisions de Quentin (journal `2026-12-23_perception-commandee.md`) : la dépendance des
comportements à k et à d (k pair ou impair) n'est pas souhaitable ; on revient à **k = 1** (la
latence est acceptée pour l'instant : ce qui arrive au pas t touche le cerveau à t + 1 et les
moteurs à t + 2). **Le cerveau commande ses perceptions** : `Corps(perception_commandee=True)`
(`run.py --commandee`, qui fixe k = 1). À chaque pas du milieu, mise à jour synchrone :

- un nœud du cerveau j s'allume si Σ_cerveau w_ij·x_i + Σ_perception w_pj·x_p·m_p > 0, où m_p est
  la mesure du milieu (e : 1 si l'énergie vient de monter ; h : voir plus bas) ;
- un nœud de perception p s'allume si Σ_cerveau w_ip·x_i > 0 (il ne lit que le cerveau) ;
- les moteurs lisent le cerveau d'avant la mise à jour, l'action se fait au pas suivant.

Tous les arcs qui évoluent (cerveau → cerveau, cerveau → perception, perception → cerveau,
cerveau → moteurs) sont dans [−2, 2] et mutent de même : plus de poids dominant. Pas d'arc
perception → moteur (réflexes : plus tard), ni perception → perception. L'état de départ de
chaque nœud est tiré au hasard ; une fille hérite de l'état de son parent. Pas de règle
particulière pour l'état nul : un cerveau éteint n'ouvre plus ses perceptions.

Le monde monté pour l'étape 1 est la grille uniforme (section 24). Avec le signal d'hiver en
impulsion, il n'est pas viable (les agents bougent tout l'hiver : une impulsion d'un pas, de
poids au plus 2, ne fait pas sortir le cerveau de l'été). **Mesure continue de la saison**
(décision de Quentin, `--saison-continue`, `Corps(moment_signal="continu")`) : m_h = 1 à chaque
pas d'hiver, 0 l'été. Mesures : écoute de e et de h (part des agents dont le nœud est allumé),
par saison. Page : `voir.py --commandee` (perceptions ouvertes de l'agent suivi, ce que le
cerveau envoie à chaque perception). Résultat 53.

## 27. Coût par nœud allumé (23 décembre)

Décision de Quentin (journal `2026-12-23_cout-noeuds.md`) : des coûts unifiés. `Monde(node_cost=1)`
(`run.py --cout-noeud 1 --manger 1`) : à chaque pas, un agent paie le métabolisme de base (1),
plus 1 par nœud allumé pendant le pas, perception, cerveau ou moteur ; manger coûte 1, comme
tout moteur. Le reste est la section 26 (perceptions commandées, k = 1, saison mesurée, grille
uniforme, apport 800). Mesure ajoutée : nœuds du cerveau allumés en moyenne, par saison.
Résultat 54 : percevoir ne paie plus ; un seul nœud allumé, manger et avancer toute l'année.

## 28. Un nœud moins cher qu'une action (23 décembre)

Décision de Quentin (journal `2026-12-23_cout-differencie.md`). `run.py --echelle E` multiplie
toutes les énergies (gain, métabolisme, moteurs, poison, seuil de division, donc énergie de
départ) sauf le coût d'un nœud allumé (`--cout-noeud`) : avec `--echelle 10 --cout-noeud 1`, un
nœud du cerveau ou de perception coûte 1/10 d'un moteur (r = 0,1) avec des énergies entières.
Balayage r = 0 (R0), 0,1 (R01), 0,3 (R03), 1 (C2S). `experiments/couts/potentiel_hiver.py` :
survie prévue à l'hiver suivant, active ou en hibernation, à partir de l'énergie au dernier pas
de l'été. Page : énergies sur 16 bits au-delà de 255 ; `voir.py --sans-milieu` retire la scène
du milieu quand la page dépasserait 32 Mio.
Résultat 55 : l'écoute de h remonte quand r baisse (0,8 % à 36 %), mais aucune conduite d'hiver,
même à r = 0 ; une hibernation ferait pourtant survivre 1,5 fois plus d'agents : c'est l'accès
qui manque, pas l'avantage.

## 29. Accès à l'hibernation et hivers longs (23 décembre)

`experiments/couts/hibernation.py` (journaux `2026-12-23_hibernation-acces.md` et
`2026-12-23_hivers-longs.md`) : un agent seul simulé pas à pas (règle des perceptions
commandées, vérifiée contre `Vie`) sur 100 pas d'été, un hiver, 30 pas d'été ; e = « a mangé »
l'été, 0 l'hiver ; h = 1 l'hiver. Un génotype hiberne s'il est actif l'été (manger ≥ 90 %,
avancer ≥ 80 %), garde au plus 0,5 moteur allumé en moyenne l'hiver (dès le 3e pas) et se
réveille. Options : génotypes au hasard et mutants (existence, distance), par agent,
compétition dans le vrai monde, `--part SORTIE` (part des agents finaux qui hibernent et
passage de l'état d'été à l'état d'hiver). Séries H20 et H30 : monde de R01, `--hiver 20` et
`--hiver 30` (rampe gardée).
Résultat 56 : à W = 15, l'hibernation est accessible mais l'été reprend presque tout son gain ;
à W = 30, 83 % des agents de toutes les populations hibernent, le plus souvent par un nœud
porte que h allume.

## 30. Étape 3 : mesure e graduée et signée ; hivers fixes (23 décembre)

Décisions de Quentin (journal `2026-12-23_e-gradue.md`). `Corps(e_gradue=True)`
(`run.py --e-gradue`, avec `--commandee`) : la mesure de e devient m_e = (variation d'énergie
du pas) / (gain × cap de nourriture d'une case), bornée à [−1, 1], négative quand l'énergie
baisse ; elle entre dans le cerveau par poids × x_e × m_e (arithmétique en flottants : avec des
poids entiers et une seule mesure non entière, le signe d'une somme ne dépend pas de l'ordre
des additions). `Vie.level` garde la mesure ; le bit « va bien » ne change pas. Page :
variation par agent et par pas sur 16 bits signés, puce « Mesure e », textes adaptés.
Protocole d'hibernation : mesure graduée simulée (`--e-gradue`). Hivers fixes : `--rampe 0`.
Résultat 58 : l'hiver fixe de 30 pas est viable et fait apparaître l'hibernation dès les
premières années ; e graduée ne change pas la conduite, mais quelques populations s'en servent
l'hiver en plus de h.
