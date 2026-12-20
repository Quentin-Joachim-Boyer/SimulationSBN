# 2026-12-20 — Grille uniforme sans déchet, avec le signal d'hiver

Branche `grille-uniforme` (depuis `signal-hiver`). Résultat 51 de l'état du projet.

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

## Résultats (calcul de 20 h 27 à 20 h 39 ; analyse jusqu'à 20 h 43)

**U3S (avec signal) : arrêt à la convergence à 70 ans (8 min). U3 (sans signal) : à 30 ans
(3 min).**

**Le signal sauve les populations** : sans signal, 20 populations sur 24 s'éteignent (années 5
à 7, hivers de 14 à 15 pas) ; avec, 8 sur 24 (années 6 à 8) ; Fisher p = 0,001. Sans saisons,
aucune extinction dans les deux séries.

Sur les 30 premières années, seconde moitié, régime saisons (populations vivantes : 16 avec
signal, 4 sans) :

| | U3S (signal) | U3 (sans signal) | p |
|---|---|---|---|
| effectif d'été | 450 | 539 | |
| perte d'hiver | 0,715 | 0,747 | 0,12 |
| manger / bouger l'été | 0,88 / 0,88 | 0,67 / 0,68 | |
| bouger l'hiver | 0,51 | 0,57 | 0,22 |
| repas rythmés l'hiver | 0,64 | 0,93 | 0,0002 |
| tourner l'été | 1,9 % | 2,0 % | |

**L'été est simple** (hypothèse 1 confirmée) : tourner 2 % des pas ; une PO de deux nœuds refait
le comportement de 71,5 % des agents de U3 (13 comportements sur 15) et de 63,5 % de ceux de
U3S (26 sur 32 ; presque tous ceux dont le comportement est défini). Le comportement le plus
fréquent avec le signal : manger et avancer à chaque pas (1 028 agents sur 2 166) ; sans
signal, chez les 4 survivantes : manger et avancer un pas sur deux après un échec (366 sur
582). Sans signal, seules survivent les populations qui ralentissent dès le premier échec,
l'été comme l'hiver ; avec le signal, l'été peut rester à pleine vitesse.

Hypothèse 2 (mouvement et perte d'hiver plus bas avec le signal, p < 0,05) : **réfutée telle
qu'écrite** sur les survivantes (p = 0,22 et 0,12), mais la comparaison est biaisée par la
survie (4 populations sans signal, qui ont toutes adopté le ralentissement) ; l'effet du signal
est sur la survie elle-même.

**Mémoire du signal** (`memoire.py`, populations finales de U3S) : **77 % des agents
économisent après le signal** (sans saisons 5 %, neutre 11 %, hasard 11 % ; p < 0,0001),
économie moyenne +3,1 par pas (S3 : 32 % et +1,05). Parmi eux : 11,8 points avec un verrou,
1,1 avec un autre nœud de contrôle, **64,5 sans nœud de contrôle**.

**Verrou** (U3S, 70 ans, seconde moitié) : `verrou_lu` 9,4 % [0,2 ; 18,6] contre 1,3 % sans
saisons (p = 0,02), 1,8 % au neutre (p = 0,29), 2,1 % au hasard ; **4 populations sur 16 ont
construit un verrou** (23 à 60 % des agents ; S3 : 1 sur 19). Exemple (réplicat 10, génotype le
plus fréquent) : c2 s'entretient (+2, et c3 → c2 −1 ne peut pas l'allumer), **un repas
l'allume, le signal l'éteint** (un drapeau « été ») ; c2 → avancer +2 : l'agent n'avance que
l'été. Les populations à verrou ne sont pas les meilleures l'hiver (perte 63 à 71 %, contre 55 à
78 % sans verrou).

Hypothèse 3 : **non confirmée telle qu'écrite** (au-dessus de sans saisons, mais l'intervalle
recoupe le neutre et la loi) ; tendance : 4 populations à verrou sur 16 contre 1 sur 19 dans S3
(Fisher p = 0,16, non significatif). Hypothèse 4 : **réfutée** : la part du verrou dans la
mémoire est la même qu'autour de la source (15 % contre 14 %).

**Lecture** : dans la grille uniforme, les deux conduites sont nettes (l'été, manger et avancer
à chaque pas ; l'hiver, ralentir), et le signal devient vital : sans lui, 20 populations sur 24
meurent. La pluripotence fonctionnelle concerne presque tous les agents (77 %). Mais elle reste
surtout portée par la dynamique (85 % des agents qui économisent) ; le verrou apparaît plus
souvent qu'autour de la source, sans devenir la solution majoritaire. Même quand l'été ne
demande presque rien à la PO, l'évolution prend d'abord la mémoire dans la dynamique, la plus
fréquente au hasard.
