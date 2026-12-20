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
