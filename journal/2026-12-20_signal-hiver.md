# 2026-12-20 — Quel contexte minimal fait émerger la pluripotence ? Premier palier : un signal au début de l'hiver

Branche `signal-hiver` (depuis `arret-convergence`). Résultat 50 de l'état du projet.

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

### Résultat de la greffe (18 h 40)

| 6 pop. × 300, années 6 à 10 | témoins (f isolé) | greffés (verrou) |
|---|---|---|
| extinctions | 0/6 | 0/6 |
| effectif d'été | 276,8 | 271,2 |
| effectif en fin d'hiver | 56,0 | **72,5** |
| perte d'hiver | 0,80 | **0,73** |
| manger l'été / l'hiver | 0,75 / 0,58 | 0,78 / 0,61 |
| bouger l'été / l'hiver | 0,155 / 0,255 | 0,155 / **0,015** |

Compétition, part des greffés (moyenne des 6 populations) : 0,50 0,51 0,56 0,59 0,56 0,61 0,63
0,64 0,67 0,68 ; à 10 ans, par population : 0,70 0,15 1,00 0,63 0,82 0,79.

Hypothèses confirmées : le poids −2 suffit à retenir le mouvement d'hiver (0,255 → 0,015), l'été
ne change pas, la perte d'hiver baisse (80 → 73 %), et les greffés l'emportent dans 5
populations sur 6 (68 % en moyenne à 10 ans). Mais l'avantage est faible : le logit de la part des
greffés passe de 0 à 0,75 en 10 ans, environ 0,08 par an (un avantage relatif d'environ 8 % par
an), et la dérive peut le défaire (une population sur six va dans l'autre sens).

**Lecture** : le monde récompense un verrou d'hiver posé sur une bonne PO, faiblement. Il ne le
récompense pas s'il coûte un nœud de la PO (A à 3 nœuds contre D). On peut donc lancer
l'évolution, en attendant peu à 3 nœuds et un peu plus à 4.

## Série d'évolution (écrite avant)

Monde simplifié (section 22), commande du résultat 49 plus `--signal`, `--arret` (fenêtre 10,
tranche 5, seuil 0,02, au plus 100 ans) ; 24 populations par régime, 8 au neutre. Ajout décidé
avant la série : avec le signal, l'arrêt suit aussi `bouger_hiver` et `verrou_lu`.

- **S3** : 3 nœuds, signal. Comparaison : résultat 49 (même monde, sans signal), sans saisons
  (même calendrier de signal, inutile), neutre, loi.
- **S4** : 4 nœuds, signal. **S4′** : 4 nœuds, sans signal (le témoin du signal à 4 nœuds).

Hypothèses :
1. S3 : `verrou_lu` n'est pas enrichi avec l'hiver (pas plus de 5 points au-dessus de sans
   saisons ni de la loi, 2,1 %) : à 3 nœuds, un verrou coûte un nœud de la PO.
2. S4 : `verrou_lu` est enrichi avec l'hiver, au-dessus de sans saisons, du neutre et de la loi
   (intervalles disjoints), et `bouger_hiver` est plus bas qu'en S4′.
3. Ouvert : à 3 nœuds, le signal peut servir sans verrou (une impulsion qui fait passer le
   cerveau sur un autre attracteur jusqu'au premier repas : une mémoire dans la dynamique plutôt
   qu'un nœud de contrôle). Indice : `bouger_hiver` de S3 plus bas que celui du résultat 49
   (0,25) sans que `verrou_lu` monte. Si c'est le cas, c'est une pluripotence fonctionnelle sans
   pluripotence structurelle, et on regardera les génotypes un par un.

## Mesure de la mémoire du signal (écrite pendant S3, avant d'en lire les résultats)

`verrou_lu` ne voit qu'une façon de retenir le signal. Pour voir les autres :
`experiments/signal/memoire.py`. Chaque agent part de chacun des 2^n états de son cerveau, vit 30
pas d'un été où un repas réussit au hasard une fois sur deux, puis reçoit ou non le signal, et
vit 15 pas sans repas (un hiver). L'agent **retient le signal** si, pour au moins la moitié des
départs, il bouge au moins 0,2 de moins avec le signal que sans, entre les pas 3 et 14 après le
signal (12 pas, multiple des périodes 2, 3 et 4 : un simple décalage de phase d'un cycle ne
compte pas). On classe ceux qui retiennent : verrou lu, autre nœud de contrôle, aucun nœud de
contrôle (le signal fait passer la dynamique sur un autre attracteur, sans nœud qui garde sa
valeur : mémoire dans la dynamique).

Contrôles : l'agent A construit à la main retient le signal (verrou), B non. Loi (20 000
génotypes au hasard) :

| | retient | dont verrou | autre contrôle | sans nœud de contrôle | nœud de contrôle (tous) |
|---|---|---|---|---|---|
| 3 nœuds | 9,0 % | 0,6 | 0,7 | 7,8 | 9,5 |
| 4 nœuds | 8,8 % | 0,2 | 0,2 | 8,4 | 3,2 |

Au hasard, la mémoire dans la dynamique est 10 fois plus fréquente que le verrou. D'où une
hypothèse de plus, écrite avant de lire S3 :

4. Si le signal est retenu par les évolués (S3 ou S4, saisons, au-dessus de la loi et de sans
   saisons), c'est surtout sans nœud de contrôle : la pluripotence fonctionnelle viendrait
   d'abord sans pluripotence structurelle, parce que c'est la voie la plus fréquente au hasard.

## Résultat S3 : 3 nœuds avec signal (calcul de 18 h 42 à 18 h 47 ; analyse jusqu'à 18 h 49)

**Arrêt à la convergence à 40 ans** (5 min de calcul ; les six mesures suivies ont convergé).
Comparaison avec le résultat 49 (même monde, sans signal) sur les mêmes 40 premières années,
seconde moitié (années 21 à 40), moyenne et intervalle à 95 % sur les populations vivantes,
`experiments/signal/compare_signal.py … --annees 40`.

| régime saisons | avec signal (S3) | sans signal (49) | p |
|---|---|---|---|
| extinctions | 5/24 | 1/24 | 0,19 (Fisher) |
| effectif d'été | 255 [245 ; 266] | 264 [257 ; 272] | |
| effectif de fin d'hiver | 55,5 [51,1 ; 59,8] | 48,6 [44,3 ; 52,8] | 0,02 |
| perte d'hiver | 0,783 [0,768 ; 0,799] | 0,818 [0,807 ; 0,829] | 0,0003 |
| bouger l'hiver | 0,299 [0,255 ; 0,344] | 0,373 [0,335 ; 0,410] | 0,01 |
| manger l'hiver | 0,568 | 0,576 | 0,42 |
| repas rythmés l'hiver | 0,70 [0,67 ; 0,74] | 0,88 [0,87 ; 0,89] | < 0,0001 |
| nœud de contrôle (PTBN) | 6,0 % [−3 ; 15] | 1,6 % | 0,29 |
| `verrou_lu` | 4,0 % [−4 ; 12] | — | |

Sans saisons (même signal, inutile) : `verrou_lu` 0,5 %, PTBN 3,3 % ; neutre : 2,1 % et 7,7 % ;
loi : 2,1 % et 9,3 %. `signal_arcs` : 66,8 % (saisons), 63,9 % (sans saisons), 67,3 % (neutre),
loi 66,6 % : le nombre d'arcs de h ne change pas, c'est leur arrangement qui compte.

**Mémoire du signal** (`memoire.py`, populations finales) : retiennent le signal 18,9 % des
agents en moyenne par population avec l'hiver, contre 8,0 % sans saisons (p = 0,006,
permutation sur les populations), 8,4 % au neutre et 9,0 % au hasard. Parmi ceux qui le
retiennent (19,5 % de tous les agents) : 2,3 points avec un verrou, 0,8 avec un autre nœud de
contrôle, **16,4 sans aucun nœud de contrôle** (loi : 0,6, 0,7, 7,8).

**Une population sur 19 a construit un verrou** (réplicat 18) : `verrou_lu` 19 % dès la fin de
la première année, 70 % dès la huitième, stable ensuite (71 à 76 %) ; PC1/PO2 par les poids
79 % (années 31 à 40). C'est la meilleure population l'hiver (bouger 0,12 à 0,15, perte 70 à
72 %), mais l'avant-dernière l'été (effectif 217 à 220, contre 255 en moyenne). Son génotype le
plus fréquent : c3 s'entretient (+2) et ne lit rien d'autre ; h l'allume (+E), un repas l'éteint
(−E) ; c3 freine les trois moteurs de mouvement (−1, −2, −1) et change la dynamique de c1 et c2
(c3 → c1 +2, c3 → c2 −2) : l'été, c1 et c2 alternent 10 ↔ 01 ; l'hiver, 00 ↔ 10. Une PC d'un
nœud qui commande une PO de deux nœuds, utilisée : **la première pluripotence structurelle
fonctionnelle apparue dans ce projet**.

Ailleurs (réplicat 9, 60 % des agents retiennent le signal, aucun verrou) : le génotype le plus
fréquent n'a aucun nœud de contrôle ; h allume c1 et éteint c3, et cela fait passer la
dynamique sur un autre attracteur, où l'agent ne bouge plus, jusqu'au premier repas (e remet
l'état 010). Même effet que le verrou (bouger 0,5 de moins pendant 15 pas), sans PC.

Hypothèses :
1. `verrou_lu` non enrichi à 3 nœuds : **confirmée** en moyenne (4,0 %, p = 0,42 contre sans
   saisons), mais une population sur 19 l'a construit et gardé, avec le meilleur hiver.
3. Le signal sert sans verrou : **confirmée**. Le mouvement d'hiver baisse (0,37 → 0,30), aussi
   sans la population à verrou (0,31, p = 0,03), comme la perte d'hiver (0,79 contre 0,82,
   p = 0,001 sans elle).
4. Mémoire surtout sans nœud de contrôle : **confirmée** à 3 nœuds (16,4 points sur 19,5).

**Lecture** : avec un signal unique au début de l'hiver, la pluripotence fonctionnelle apparaît
(le même cerveau, face aux mêmes échecs, bouge l'été et reste sur place l'hiver), d'abord sans
pluripotence structurelle : la mémoire du signal est portée par la dynamique (changement
d'attracteur), et une seule population sur 19 l'a portée par un nœud de contrôle. La voie sans
PC est la plus fréquente au hasard (10 fois plus que le verrou), et l'évolution prend ce qui est
le plus près. Ce qui reste à voir : laquelle des deux mémoires résiste le mieux aux mutations
(l'idée de dormance de Quentin), et si 4 nœuds changent la proportion (S4).

Les extinctions (5 contre 1) ne sont pas significatives ; à surveiller dans S4.

## Changement de mesure après la lecture de S4 (19 h 06)

Au premier regard sur S4 (4 nœuds) contre S4′ : avec le signal, les agents mangent moins l'hiver
(0,566 contre 0,591, p = 0,002) sans bouger nettement moins (0,237 contre 0,253, p = 0,13).
`memoire.py` ne regardait que le mouvement. Ajout, déclaré ici avant de le calculer : la même
lecture sur **le coût d'un pas** (manger 5, chaque moteur de mouvement 1) ; un agent
**économise** si, pour la moitié des départs au moins, un pas lui coûte au moins 0,5 de moins
avec le signal, entre les pas 3 et 14 ; et l'économie moyenne par pas, sans seuil. Appliqué à S3
et S4 ; la lecture par le mouvement est gardée.

## Résultats S4 et S4′ : 4 nœuds, avec et sans signal (calcul de 18 h 47 à 19 h 04 ; analyse jusqu'à 19 h 07)

**Arrêt à la convergence : S4 à 65 ans (9 min), S4′ à 60 ans (8 min).** Comparaison sur les 60
premières années, seconde moitié (années 31 à 60).

| régime saisons, 4 nœuds | avec signal (S4) | sans signal (S4′) | p |
|---|---|---|---|
| extinctions | 1/24 | 0/24 | |
| effectif d'été | 281 [274 ; 289] | 277 [274 ; 281] | |
| effectif de fin d'hiver | 64,7 [58,7 ; 70,8] | 55,7 [52,6 ; 58,8] | 0,003 |
| perte d'hiver | 0,772 [0,758 ; 0,787] | 0,800 [0,791 ; 0,809] | 0,0004 |
| bouger l'hiver | 0,237 [0,222 ; 0,252] | 0,253 [0,238 ; 0,268] | 0,13 |
| manger l'hiver | 0,566 [0,552 ; 0,580] | 0,591 [0,583 ; 0,600] | 0,002 |
| repas rythmés l'hiver | 0,77 [0,74 ; 0,79] | 0,86 [0,85 ; 0,87] | < 0,0001 |
| nœud de contrôle (PTBN) | 0,4 % [0,0 ; 0,9] | 0,0 % | 0,003 |
| `verrou_lu` | 0,1 % [0,0 ; 0,2] | — | |

S4 sur ses 65 ans (seconde moitié), sans saisons : `verrou_lu` 0,2 %, PTBN 1,5 % ; neutre : 0,3 % et 2,2 % ; loi à 4 nœuds :
0,8 % et 3,2 %. **Aucune population n'a de verrou** (au plus 1 % des agents).

**Mémoire du signal** (populations finales ; mouvement, puis coût d'un pas, voir le changement de
mesure ci-dessus) :

| | S3 saisons | S3 sans saisons | S3 neutre | S4 saisons | S4 sans saisons | S4 neutre |
|---|---|---|---|---|---|---|
| retient (mouvement), moyenne des pop. | 18,9 % | 8,0 | 8,4 | 8,2 % | 4,8 | 8,6 |
| économise (coût), moyenne des pop. | **31,8 %** | 8,6 | 10,3 | 12,5 % | 5,8 | 11,5 |
| économie moyenne par pas | **+1,05** | +0,21 | −0,06 | +0,37 | +0,14 | −0,05 |
| part des agents qui économisent sans nœud de contrôle | 25,0 sur 30,4 | | | 12,2 sur 12,3 | | |

Loi : économisent 11,0 % (3 nœuds) et 11,7 % (4 nœuds), dont 9,3 et 11,0 sans nœud de contrôle.
Tests (permutation sur les populations) : S3, économise, saisons contre sans saisons
p < 0,0001, contre neutre p = 0,05 ; économie moyenne contre neutre p = 0,007. S4, économise,
contre sans saisons p = 0,005, contre neutre p = 0,80 ; économie moyenne contre neutre
p = 0,002.

Hypothèses :
2. `verrou_lu` enrichi à 4 nœuds, et moins de mouvement d'hiver qu'en S4′ : **réfutée**. Les
   nœuds de contrôle sont même appauvris (0,4 % contre 2,2 % au neutre, p = 0,0008), et le
   mouvement d'hiver ne baisse pas nettement (p = 0,13) ; le signal fait surtout manger moins
   l'hiver.
4. Mémoire surtout sans nœud de contrôle : **confirmée** à 4 nœuds (toute la mémoire).

**Lecture** : à 4 nœuds aussi, le signal sert (perte d'hiver 77 contre 80 %, effectif de fin
d'hiver +16 %), autant qu'à 3 nœuds (78 contre 82 %), mais **par la dynamique seule** : aucune
population n'a construit de verrou, et les nœuds de contrôle restent purgés. Un cerveau plus
grand ne rend pas la PC plus probable : le verrou est plus rare au hasard à 4 nœuds (0,8 contre
2,1 %), la mémoire dans la dynamique aussi fréquente (environ 11 %). L'économie mesurée hors du
monde est plus faible à 4 nœuds (+0,37 contre +1,05 par pas) pour un même gain dans le monde :
la mesure ne capte pas tout (4 nœuds économisent peut-être autrement, par exemple sur les repas
déjà rythmés), non vérifié.

## Bilan de l'expérience (19 h 07)

Le signal d'hiver unique est le premier contexte de ce projet où **la pluripotence
fonctionnelle évolue de façon nette** : face aux mêmes échecs, le même cerveau cherche l'été et
économise l'hiver, après une impulsion qu'il doit retenir jusqu'au premier repas. Elle est
portée surtout par **une mémoire dans la dynamique** (le signal fait changer d'attracteur), et
rarement par une **partie contrôle** : une population sur 19 à 3 nœuds (un verrou PC1/PO2 qui
donne le meilleur hiver et un été moins bon), aucune à 4 nœuds. Sur la question centrale, ce
contexte ne fait donc pas de la pluripotence structurelle la solution naturelle : il fait
apparaître la fonction, et l'évolution la loge là où elle est la plus fréquente au hasard.

Pistes, à discuter avec Quentin : (a) robustesse comparée des deux mémoires aux mutations (sa
remarque sur la dormance : une PC garde-t-elle mieux la fonction d'hiver qu'une mémoire dans la
dynamique ?), mesurable maintenant que les deux existent, par exemple par la perte d'économie
des mutants à un poids ; (b) ce qui pourrait favoriser le verrou : un hiver de longueur variable
(une mémoire dynamique peut se défaire au bout de quelques pas, un verrou non), ou un signal
bruité ; (c) le compromis été / hiver vu deux fois (A contre D, réplicat 18) : un verrou coûte à
l'été dans un petit cerveau.

## Une PO de deux nœuds qui refait l'été des évolués (demande de Quentin, 19 h 21 ; écrit avant)

Quentin trouve les tests du plafond trop alambiqués et demande une PO de deux nœuds qui refasse
le comportement des agents évolués l'été. Méthode (`experiments/signal/po2.py`) : le
comportement d'un cerveau est ce que décident ses moteurs à chaque pas après un repas, pour
toutes les suites de repas et d'échecs des 7 pas suivants (128 suites), calculé avec les
fonctions de la simulation (contrôlé contre la simulation pas à pas) ; il n'est défini que si
la réponse ne dépend pas de l'état d'avant le repas. On groupe les agents évolués du résultat 49
(régime saisons) par comportement, et on cherche, pour chacun, une PO de deux nœuds a, b (poids
dans [−2, 2], arcs de e −E, 0 ou +E, moteurs lisant a et b) qui donne exactement le même.

Attendu : une PO de deux nœuds refait le comportement le plus fréquent (les évolués ont surtout
des cycles de période 2, qu'un battement de deux nœuds peut porter).

Puis, sans mutation, dans le monde avec signal : l'agent A′ (cette PO + le verrou f de A : h
l'allume, un repas l'éteint, il retient les trois moteurs de mouvement) contre les évolués qui
ont ce comportement (D*), et le témoin B′ (la même PO sans verrou) contre D*. Attendu : B′ contre
D* reste vers 50 % (même comportement : la copie est fidèle dans le monde) ; A′ l'emporte sur D*
(même été, meilleur hiver). Si A′ ne l'emporte pas, un verrou d'hiver ne paie pas à 3 nœuds,
même sans rien coûter à l'été.

### Résultat de la recherche (calcul de 19 h 23 ; noté à 19 h 28)

Note : cette section devait être écrite avant la compétition ; la commande qui l'écrivait a été
arrêtée par une erreur de style, et la compétition est partie quand même (19 h 27). Les
hypothèses de la compétition, elles, étaient écrites avant (section précédente, 19 h 23).

Sur 1 197 agents évolués, 73,7 % ont un comportement défini après un repas ; 174 comportements
distincts. **Une PO de deux nœuds en refait 27, portés par 18,5 % des agents évolués.** Les plus
fréquents (lettres : I ingérer, A avancer, D droite, G gauche, – rien ; après un repas puis des
échecs ; tous mangent à chaque pas tant que les repas réussissent) :

| rang | agents (populations) | repas puis échecs | PO de deux nœuds |
|---|---|---|---|
| 1 | 90 (8) | I I AD I AD I AD I | non (au mieux 90 % d'accord) |
| 2 | 67 (13) | I AD I AD I AD I AD | oui (240 PO) |
| 3 | 62 (7) | I – I AD I – I AD | non (97,6 %) |
| 4 | 57 (6) | I – I AG I – I AG | non (97,6 %) |
| 5 | 46 (5) | I IA D IA D IA D IA | non (93,4 %) |

**L'agent A construit à la main a exactement le comportement 2** (sans l'avoir cherché) ; B
aussi. A avait donc l'été d'une partie des évolués, mais pas celui des plus économes (rangs 1,
3, 4 : un pas de plus avant de bouger, ou un mouvement sur quatre pas), qu'une PO de deux nœuds
ne sait pas faire. C'est pour cela que le mélange D l'éliminait.

Hypothèse « une PO de deux nœuds refait le comportement le plus fréquent » : **réfutée** (elle
refait le deuxième). Comme A a déjà ce comportement, A′ = A et B′ = B ; D* : les 67 évolués du
comportement 2 (13 populations).

### Résultat de la compétition contre les évolués du même été (19 h 27)

| part (moyenne des 6 pop.) | an 1 | an 2 | an 5 | an 10 | fin, par population |
|---|---|---|---|---|---|
| B (sans verrou) contre D* | 0,48 | 0,45 | 0,47 | 0,39 | 0,44 0,57 0,00 0,15 0,64 0,57 |
| A (verrou) contre D* | 0,62 | 0,73 | 0,83 | **0,98** | 0,99 0,98 0,97 0,98 0,98 1,00 |

Les deux hypothèses sont **confirmées** : B, qui fait la même chose que D*, reste autour de la
moitié (dérive, une population à 0) ; **A élimine D* dans les 6 populations** (98 % après 10
ans).

**Lecture** : à été égal, une PC d'un nœud qui retient le mouvement d'hiver l'emporte nettement
à 3 nœuds, bien plus que la greffe à 4 nœuds (68 %). Le monde récompense donc bien la PC. Ce qui
la freine dans l'évolution à 3 nœuds, c'est son prix : elle prend un nœud, et les deux qui
restent ne savent faire que 27 des 174 comportements d'été évolués (18,5 % des agents), pas les
plus économes. La population 18 du résultat 50 est dans ce cas : meilleur hiver, été moins bon.

## Signal au début de l'été (demande de Quentin, 19 h 39 ; écrit avant)

Même monde, même nœud h, mais l'impulsion arrive **au premier pas de chaque été** (le printemps)
au lieu du premier pas de l'hiver (`Corps(moment_signal="printemps")`, `run.py
--signal-printemps`). Série **P3** : 3 nœuds, `--arret`, comme S3 ; comparaison avec le
résultat 49 (sans signal) et S3 (signal d'hiver), sur les mêmes 40 premières années.

Ce qui change pour l'agent : le début de l'hiver n'est plus annoncé, il doit le deviner aux
échecs, comme sans signal ; le signal peut seulement finir un mode d'hiver. Une voie sans PC
s'ouvre : se taire (aucun moteur, l'état nul par exemple, qui ne coûte que l'entretien) après
des échecs, et laisser le signal réveiller le cerveau. Mais à 3 nœuds, un cerveau sans stimulus
arrive sur son attracteur en au plus 3 pas : se taire après 3 échecs tuerait aussi l'été, où le
réveil n'arrive qu'au printemps suivant.

Mesure ajoutée (`memoire.py --printemps`) : chaque agent vit 30 pas d'un été à repas au hasard,
15 pas d'hiver sans repas ni signal, puis reçoit ou non le signal, sans repas ensuite. Il
**dort** si aucun moteur ne s'allume pendant les 5 derniers pas d'hiver ; **le signal le
réveille** s'il dort et qu'il tente de manger dans les 3 pas après le signal, et pas sans le
signal ; un agent hiberne si c'est vrai pour la moitié des départs au moins.

Hypothèses :
1. Le signal de printemps sert moins que celui d'hiver : perte d'hiver de P3 au moins 80 %
   (49 : 82 % ; S3 : 78 %), mouvement d'hiver au niveau du résultat 49.
2. Hibernation réveillée par le signal rare : pas plus de 5 points au-dessus de sans saisons
   et du hasard.
3. Pas de PC : `verrou_h` et PTBN non enrichis par rapport à sans saisons et au neutre.

Contrôle de la mesure (19 h 41, avant les résultats de P3) : un agent construit pour dormir
dans l'état nul et que h rallume est compté comme hibernant ; le même sans arc de h, non. Loi
(20 000 génotypes au hasard) : 50,8 % dorment (un cerveau au hasard tombe souvent dans l'état
nul), 8,8 % hibernent (réveillés par le signal).

### Résultat P3 : signal au début de l'été (calcul de 19 h 40 à 19 h 52 ; analyse jusqu'à 19 h 53)

**Arrêt à la convergence à 100 ans, la durée maximale** (12 min) : le mouvement d'hiver baissait
encore lentement jusqu'à 85 ans. Comparaison sur les 40 premières années, seconde moitié :

| régime saisons | P3 (signal d'été) | 49 (sans signal) | p | S3 (signal d'hiver) |
|---|---|---|---|---|
| extinctions | 6/24 | 1/24 | 0,10 (Fisher) | 5/24 |
| effectif de fin d'hiver | 46,0 [41,4 ; 50,6] | 48,6 [44,3 ; 52,8] | 0,39 | 55,5 |
| perte d'hiver | 0,823 [0,811 ; 0,836] | 0,818 [0,807 ; 0,829] | 0,50 | 0,783 |
| bouger l'hiver | 0,373 [0,323 ; 0,422] | 0,373 [0,335 ; 0,410] | 0,99 | 0,299 |
| manger l'hiver | 0,594 | 0,576 | 0,03 | 0,568 |
| repas rythmés l'hiver | 0,884 | 0,881 | 0,60 | 0,70 |
| `verrou_h` | 1,6 % (sans saisons 2,5 ; neutre 5,7 ; loi 6,3) | — | | |

Décennie par décennie, P3 suit le résultat 49 sur ses 60 ans (mouvement d'hiver 0,55, 0,42,
0,39, 0,36, 0,35, 0,33 contre 0,54, 0,43, 0,39, 0,36, 0,32, 0,31 ; perte 86 → 82 % contre
84 → 82 %), puis continue de baisser lentement (0,28 et 80 % à 100 ans), sans témoin au-delà de
60 ans.

Hibernation (populations finales, 100 ans) : dorment 8,2 % des agents (sans saisons 5,5 ;
neutre 48,9 ; hasard 50,8 : le silence est purgé) ; hibernent, réveillés par le signal, 4,1 %
(sans saisons 3,5, p = 0,79 ; neutre 8,3, p = 0,01 ; hasard 8,8).

Hypothèses 1, 2 et 3 **confirmées** : le signal de printemps ne sert pas (rien ne diffère du
résultat 49, sauf un peu plus de tentatives de manger l'hiver, p = 0,03, isolé), pas
d'hibernation, pas de PC.

Extinctions : toutes entre les années 4 et 7 (hivers de 13 à 16 pas), dans les trois séries.
Avec un signal (S3 et P3 ensemble), 11 sur 48 contre 1 sur 24 sans (Fisher p = 0,05). Piste non
testée : au départ, des arcs de h tirés au hasard bousculent le cerveau à chaque changement de
saison.

**Lecture** : annoncer l'été ne sert à rien ici ; annoncer l'hiver sert. L'agent sait déjà que
l'été revient : le premier repas réussi le lui dit, au même pas que le signal (la source se
remplit dès le premier pas d'été). Ce qu'il ne peut pas savoir seul, c'est que l'hiver commence
(un échec d'hiver ressemble à un échec d'été), et c'est cette information qui fait évoluer une
mémoire. La voie de l'hibernation sans PC (se taire, être réveillé par le signal) n'est pas
prise : se taire après quelques échecs tuerait l'été.

## Question de Quentin : enlever le plafond de nourriture par case ? (20 h 04 ; relevé, pas d'expérience)

Retour au signal d'hiver décidé par Quentin. Il remarque que la source ne donne pas vraiment de
gradient de nourriture et demande s'il serait intéressant d'enlever le plafond de 5 unités par
case. Relevé du paysage (`experiments/signal/paysage.py` ; un long été sans saisons, monde vide
au départ, nourriture moyenne par case selon la distance au centre, pas 300 à 600 ; agents :
300 génotypes évolués de S3, sans mutation) :

| distance au centre | 0-4 | 4-8 | 8-10 | 10-12 | 12-16 | 16 et plus |
|---|---|---|---|---|---|---|
| plafond 5, sans agents | 4,97 | 4,94 | 2,91 | 1,09 | 0,24 | 0,03 |
| plafond 5, avec agents (231 vivants) | 1,06 | 1,13 | 0,71 | 0,26 | 0,06 | 0,01 |
| sans plafond, sans agents | 62,6 | 48,1 | 17,8 | 6,1 | 1,4 | 0,26 |
| sans plafond, avec agents (261 vivants) | 1,02 | 1,27 | 0,64 | 0,22 | 0,05 | 0,01 |

Erreur trouvée en route (20 h 05) : un premier relevé gardait le stock de départ du monde, plein
au plafond ; sans plafond, cela mettait un million d'unités par case au départ, et la
simulation avec agents a été tuée faute de mémoire. Corrigé en partant d'un monde vide.

**Lecture** : sans agents, enlever le plafond donne un vrai gradient (62 unités au centre, 6 à
2 cases du bord, presque rien au-delà de 8 cases). Mais **avec les agents, le plafond ne joue
plus** : ils broutent la source jusqu'à environ une unité par case, bien sous le plafond, et le
paysage est le même avec ou sans (intérieur plat vers 1, bord à 0,7, puis presque rien).
L'intérieur est plat parce que l'apport tombe uniformément sur le disque et que les agents
broutent partout ; ce qui ferait un gradient vécu par les agents, c'est un apport plus dense au
centre. Une différence possible sans plafond, non mesurée : au printemps, quand il reste peu
d'agents, la nourriture s'accumulerait au centre (de gros repas à la sortie de l'hiver).
