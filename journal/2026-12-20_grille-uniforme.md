# 2026-12-20 — Grille uniforme sans déchet, avec le signal d'hiver

Branche `grille-uniforme` (depuis `signal-hiver`).

## Décision de Quentin (20 h 21, accord 20 h 24)

La source complexifie le contexte : revenir à une grille où la nourriture arrive uniformément,
sans déchet, pour avoir deux comportements gagnants clairs et simples. Proposition de Claude
acceptée : le monde simplifié (section 22) sans la source, avec le signal au début de l'hiver
(section 23) ; un contrôle de viabilité ; puis deux séries, avec et sans signal.

## Règle

Monde simplifié moins la source : l'apport d'été (400 unités par pas) tombe sur des cases au
hasard dans toute la grille (32 × 32), comme dans le monde d'origine ; **sans diffusion ni
pourriture** (choix de Claude : elles ne servaient qu'à faire un halo autour de la source) ;
plafond de 5 par case, tout manger, pas de déchet ni de poison, manger coûte 5, division à 100,
hiver vide de 15 pas (rampe de 10 pas, +1 par an), moteurs relatifs, arcs de perception, 3
nœuds, k = 3, impulsion. Le neutre garde le coût de manger 1 (sinon il s'éteint).

Raisonnement : une case mangée est vide, la suivante a eu le temps de se remplir (0,39 unité
par case et par pas) : l'été, le comportement gagnant devrait être d'avancer et de manger,
presque sans regarder le capteur ; l'hiver, bouger ne rapporte rien : rester sur place et
tenter de manger de temps en temps (pour voir revenir le printemps). Face à un échec, avancer
l'été et rester l'hiver : seule la saison, annoncée par le signal, départage. L'été demandant
presque une sortie constante, une PO de deux nœuds devrait suffire, et un verrou d'un nœud ne
coûterait presque rien (au contraire du monde à source, où une PO de deux nœuds ne refait que
18,5 % des étés évolués).

## Contrôle de viabilité (écrit avant)

Avec signal, 4 populations par régime, 10 ans. Viable si au moins 3 populations sur 4 du régime
saisons et toutes celles de sans saisons sont vivantes à 10 ans. Sinon, on ajuste l'apport
(seul paramètre touché), en le disant.

## Séries (écrites avant)

**U3S** (avec signal) et **U3** (sans signal) : 24 populations par régime (saisons, sans
saisons), 8 au neutre, `--arret` (au plus 100 ans).

Hypothèses :
1. L'été est simple : peu de virages (tourner l'été sous 5 % des pas, régime saisons de U3) ; une
   PO de deux nœuds refait le comportement d'au moins la moitié des agents évolués de U3
   (`po2.py`), contre 18,5 % dans le monde à source.
2. Le signal sert : avec le signal, mouvement d'hiver et perte d'hiver plus bas que sans
   (p < 0,05).
3. **La PC apparaît plus souvent qu'autour de la source** : `verrou_lu` du régime saisons de U3S
   au-dessus de sans saisons, du neutre et de la loi (intervalles disjoints), et au-dessus de
   S3 (4,0 %).
4. Parmi les agents qui retiennent le signal (`memoire.py`), la part portée par un verrou est
   plus grande que dans S3 (4,3 points sur 30,4, soit 14 %).

Ce qui réfuterait l'idée : un verrou pas plus fréquent que dans S3, la mémoire du signal encore
portée surtout par la dynamique.

## Contrôle de viabilité (20 h 25 à 20 h 27)

Avec signal, 4 populations par régime, 10 ans :

| apport | saisons vivantes à 10 ans | sans saisons vivantes | effectif d'été (saisons) |
|---|---|---|---|
| 400 | 1 sur 4 | 4 sur 4 | 206 |
| 800 | **3 sur 4** | 4 sur 4 | 430 à 560 |
| 1200 | 3 sur 4 | 4 sur 4 | 645 |

À 400, les populations meurent au printemps qui suit les hivers de 13 et 14 pas (années 4 et
5) : 20 à 35 agents sortent de l'hiver, et tous meurent avant l'hiver suivant. Lecture : au
printemps, la grille repart vide et ne se remplit que de 0,39 unité par case et par pas ; un
agent qui avance et mange paie 7 par pas et ne trouve de repas rentable (au moins 2 unités,
8 d'énergie) qu'au bout de 4 à 5 pas, trop tard pour des agents épuisés. Autour de la source,
l'apport arrivait à 2 unités par case et par pas, et les repas rentables dès le premier pas.

Sans saisons, comme prévu : les agents avancent à 98 % des pas, mangent à 97 %, tournent à 1 %
(persistance 0,99) : avancer et manger.

**Apport retenu : 800**, le plus petit qui passe le critère (choix de Claude : le critère ne
disait pas lequel prendre ; le plus petit change le moins le monde). Réserve : au résultat 28,
un été faste avait effacé l'économie d'hiver dans l'ancien monde uniforme ; ici, à 10 ans, perte
d'hiver 72 % et repas rythmés 64 %, l'hiver sélectionne encore.

Séries lancées à 20 h 27 : U3S puis U3, apport 800, le reste comme écrit plus haut.
