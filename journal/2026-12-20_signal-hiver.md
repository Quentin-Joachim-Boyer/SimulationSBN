# 2026-12-20 — Quel contexte minimal fait émerger la pluripotence ? Premier palier : un signal au début de l'hiver

Branche `signal-hiver` (depuis `arret-convergence`).

## Contexte et décision de Quentin

Recentrage sur la pluripotence (20 décembre, 16 h 15 à 18 h 33). Hypothèse de Quentin : la
partie contrôle (PC) transforme des perceptions incomplètes et variables en un contrôle précis.
Question : quel contexte minimal fait émerger la pluripotence comme solution naturelle ?
Jusqu'ici, aucune structure n'est enrichie : le contexte utile (« je viens de manger ») est perçu
en continu, et le nœud e, qui agit sur le cerveau sans retour, joue déjà le rôle d'une PC d'un
nœud. Premier palier, choisi par Quentin (18 h 33) : **un seul signal, au premier pas de
l'hiver** ; la fin de l'hiver, l'agent doit la découvrir par un repas réussi.

Pourquoi un seul signal : avec un signal d'hiver et un signal d'été, le cerveau pourrait
hiberner dans l'état nul (signal d'hiver qui éteint tout, signal d'été qui réveille) sans aucune
PC. Avec un seul signal, l'état nul reste un piège, et il faut deux conduites actives face à la
même entrée (des échecs) : l'été, après un échec, tourner et avancer autour de la source ;
l'hiver, rester sur place et tenter de manger un pas sur deux.

## Règle

`Corps(signal_hiver=True)` (`run.py --signal`) : un second nœud de perception h, hors du
cerveau (entrée 1 ; le cerveau commence à la ligne 2), reçoit une impulsion au premier pas de
chaque hiver, pour tous les agents ; ses arcs h → cerveau valent −E, 0 ou +E et évoluent comme
ceux de e (même taux, mêmes valeurs). L'impulsion agit comme le stimulus (premier pas interne).
Le calendrier du signal est celui du régime saisons, pour tous les régimes : dans le régime sans
saisons, le signal arrive aux mêmes pas mais ne sert à rien (contrôle). Testé (place des nœuds,
valeurs des arcs, impulsion au seul premier pas de l'hiver, calendrier d'un autre monde,
mutations) ; empreintes des anciennes configurations inchangées.

Nouvelles mesures par année : `signal_arcs` (part des arcs h → cerveau non nuls) ; **`verrou`**
(part des agents dont le cerveau a un nœud de contrôle, qui garde sa valeur dans tous les états
sans entrée, que h et e poussent en sens contraires) ; `verrou_h` (un nœud de contrôle que h
force).

## Agent construit à la main (une PC d'un nœud, une PO de deux nœuds)

Nœuds du cerveau f, a, b. **f** : boucle sur lui-même (+2), aucune autre entrée du cerveau :
c'est un nœud de contrôle ; h → f = +E (le signal d'hiver l'allume), e → f = −E (un repas
l'éteint). **a, b** : a lit b, b lit a (+1) : un battement de période 2 ; e → a = −E, e → b = +E
(un repas les remet en phase). Moteurs : ingérer lit a (+1) ; avancer et tourner à droite lisent
b (+1) et f (−1). L'été (f éteint) : après un repas, manger ; après un échec, alterner « tourner
et avancer » et « manger ». L'hiver (f allumé) : manger un pas sur deux, sans bouger.

## Test du plafond (écrit avant)

Monde simplifié avec signal, régime saisons, **sans mutation**, 300 agents, 6 populations,
10 ans. Populations comparées : (A) l'agent pluripotent construit à la main ; (B) le même sans f
(les moteurs ne lisent pas f : la conduite d'été toute l'année) ; (D) les génotypes évolués du
résultat 49 (régime saisons, tirés au hasard ; arcs de h nuls : ils ignorent le signal).

Hypothèse : A fait mieux que B et que D (effectif de fin d'hiver plus grand sur les années 6 à
10, aucune extinction). Si A ne fait pas mieux que D, le monde ne récompense pas la PC et il
faut le revoir avant de lancer l'évolution.

### Résultat du test du plafond (18 h 37)

| 6 pop. × 300, années 6 à 10 | A pluripotent | B sans PC | D évolués (49) |
|---|---|---|---|
| extinctions | 0/6 | 0/6 | 0/6 |
| effectif en fin d'hiver | **94,8** | 50,7 | 59,1 |
| perte d'hiver | **0,64** | 0,80 | 0,79 |
| effectif d'été | 260,1 | 257,5 | **279,5** |
| bouger l'hiver / l'été | 0,03 / 0,33 | 0,48 / 0,33 | 0,25 / 0,15 |

Hypothèse confirmée : avec la PC, l'effectif de fin d'hiver est 1,6 fois celui des évolués du
résultat 49 et 1,9 fois celui du même agent sans PC. Mais les évolués font mieux l'été (279 contre
260) : ils tournent moins (0,12 contre 0,33). Le monde récompense la PC l'hiver, mais rien ne dit
encore que la sélection la préfère au total.

Défaut de la mesure `verrou` vu sur B : elle vaut 1 alors que les moteurs de B ne lisent pas f.
Ajout de **`verrou_lu`** (le verrou agit sur un autre nœud du cerveau ou sur un moteur). Loi des
mesures du signal (200 000 génotypes tirés au hasard) : `signal_arcs` 66,6 %, `verrou` 2,14 %,
`verrou_lu` 2,14 %, `verrou_h` 6,28 %.

## Compétition (écrite avant)

Même monde, sans mutation, 6 populations de 300 : (1) 150 A + 150 D ; (2) 150 A + 150 B. Part
des descendants de A à la fin de chaque année (sans mutation, le génotype désigne la lignée).

Hypothèses : A l'emporte sur B (plus de 50 % après 10 ans dans les 6 populations), puisque A et B
ne diffèrent que par la lecture de f ; contre D, le résultat est ouvert (A gagne l'hiver, D
l'été) : si D l'emporte, la PC est utile mais pas sélectionnée face à une bonne conduite d'été,
et il faudra le savoir avant de lire la série d'évolution.

### Résultat de la compétition (18 h 38)

| part de A (moyenne des 6 pop.) | an 1 | an 2 | an 3 | an 5 | an 10 | fin, par population |
|---|---|---|---|---|---|---|
| A contre B | 0,59 | 0,65 | 0,71 | 0,84 | 0,97 | 1,00 1,00 0,90 1,00 0,98 0,94 |
| A contre D | 0,38 | 0,18 | 0,11 | 0,03 | 0,00 | 0 dans les 6 |

A l'emporte sur B (hypothèse confirmée) : à conduite d'été égale, la PC est sélectionnée. Mais D
élimine A en 5 à 8 ans, dès la première année (38 % de A après un an). La conduite d'été de A
(tourner et avancer un pas sur deux après un échec) est bien moins bonne que celle des évolués, et
l'été pèse plus que l'hiver : la PC de A ne rattrape pas ce qu'elle perd l'été. Le test du plafond
était donc mal posé : il comparait une bonne PC sur une mauvaise PO à une bonne PO sans PC.

## Greffe d'un verrou sur les évolués (écrite avant)

Question : un verrou ajouté à une bonne PO est-il sélectionné ? Les génotypes D du résultat 49
reçoivent un **quatrième nœud f** (cerveau de 4 nœuds) : f s'entretient (+2), h → f = +E, e → f =
−E, et f → avancer, droite, gauche = −2 (le plus fort poids permis ; il peut ne pas suffire à
couper un moteur qu'un autre nœud pousse de plus de 2). Témoin : les mêmes génotypes avec un f
isolé (aucun arc). Sans mutation, 6 populations de 300.

1. Seuls : effectif de fin d'hiver, perte d'hiver et mouvement d'hiver, années 6 à 10.
2. Compétition : 150 génotypes D tirés au hasard, chacun présent en deux copies, l'une greffée,
   l'autre témoin ; part des greffés à la fin de chaque année.

Hypothèses : le verrou réduit le mouvement d'hiver et la perte d'hiver, sans rien changer à l'été
(f est éteint l'été, sauf du premier pas de l'hiver au premier repas réussi) ; en compétition,
les greffés l'emportent (plus de 50 % après 10 ans). Si les greffés ne l'emportent pas, le monde
ne récompense pas un verrou d'hiver même sur une bonne PO, et c'est le monde qu'il faut revoir
avant de lancer l'évolution.
