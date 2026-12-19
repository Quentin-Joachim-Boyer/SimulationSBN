# Hiver vide

Écrit avant toute mesure ; « Choix de la durée » et « Résultat » sont remplis après.

## Pourquoi

Les essais de saisons échouent parce que manger reste rentable en hiver : le stock d'été
nourrit l'hiver (gain net d'une tentative +0,9 en fin d'hiver au résultat 20). La
nourriture périssable n'a rien réglé : à ρ = 0,05 la baisse de densité garde l'hiver
rentable, au-delà la population s'éteint (journal/2026-12-19_nourriture-perissable.md).

Proposition de Quentin : un hiver où **toute** la nourriture est supprimée, pour que manger
ne puisse pas y être rentable, en abandonnant le pourrissement, et en ajustant la durée de
l'hiver.

## Règle

`Monde(summer=80, winter=W, hiver_vide=True)` : à chaque pas d'hiver, avant les arrivées,
la nourriture des cases disparaît (perdue, comptée dans le bilan) ; rien n'arrive en
hiver. Une tentative de manger en hiver coûte donc 1, plus le risque de poison du déchet
(4), et ne rapporte rien. L'été est inchangé (80 pas, 200 unités par pas). Pas de
pourriture. Régime neutre : inchangé (l'hiver n'y apporte déjà rien).

Ce que l'agent sent : le capteur dit « mon énergie a monté au dernier pas ». En hiver il
reste à 0 ; en été aussi après chaque échec. Reconnaître l'hiver, c'est reconnaître une
longue suite de 0 : il faut un état interne, un simple réflexe ne suffit pas.

Contrainte connue : un agent se divise à 40, un nouveau-né a 20 ; un agent inactif perd 1
par pas, un agent qui essaie de manger au moins 2. Au-delà d'environ 40 pas d'hiver,
personne ne peut survivre.

## Choix de la durée (critère fixé ici, avant de mesurer)

Candidats : W = 10, 15, 20, 25, 30, 35 pas (été de 80 pas). Pour chacun : 4 populations du
régime saisons, 6 000 pas, flux de nombres aléatoires à part
(`experiments/hiver_vide/choix.py`). **Retenu : le plus long W pour lequel les 4
populations survivent 6 000 pas.** Le plus long, parce que c'est là que la pression de
l'hiver est la plus forte. Si même W = 10 éteint une population, j'arrête et j'en parle
avec Quentin. Mesures rapportées en plus : part des agents qui mangent et qui bougent en
été et en hiver, perte d'hiver (pas 3 000 à 6 000).

Attente (Claude) : survie jusqu'à W = 15 ou 20 ; au-delà, extinctions dans les premiers
hivers, sur une population encore aléatoire. Indice défavorable : dans le petit monde des
tests (ancien agent), un hiver vide de 2 pas sur 10 suffit à éteindre la population.

## Protocole de l'expérience

Comme au résultat 20 (`experiments/saisons_interne/run.py --vide --hiver W`) : régimes
saisons (hiver vide), sans saisons et neutre à saisons ; 24 populations, environ 20 000
pas (années de 80 + W pas), graine 0, flux de nombres aléatoires 17. Mesures du résultat
20 (économie d'hiver = part qui mange en été moins en hiver ; déplacement hiver moins été ;
perte d'hiver ; gain net d'une tentative par saison ; structure). Comparaisons à génération
égale et à pas égal, permutations, p < 0,01.

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction dans les régimes sans saisons et neutre ; neutre à la loi
   uniforme. Gain net d'une tentative en hiver négatif par construction.
2. **L'hiver est reconnu** : économie d'hiver d'au moins 10 points dans le régime saisons,
   plus que dans le neutre (p < 0,01), à génération égale. Plus confiant qu'avant : manger
   sans arrêt n'est plus seulement moins rentable en hiver, c'est une perte sèche.
   Réfutation : moins de 10 points.
3. **On bouge moins en hiver** : déplacement hiver moins été inférieur à −10 points dans le
   régime saisons, plus bas que dans le neutre (p < 0,01).
4. **Structure.** Pas de prédiction de sens contre le neutre ; si l'hypothèse 2 tient, une
   différence de structure devient plausible (il faut un état interne), et je la rapporterai
   quel que soit le sens.
5. **Le signal du résultat 20** (PC de 2 nœuds lue sur les poids, plus fréquente avec
   saisons que sans) réapparaît : p < 0,01 contre sans saisons. Réfutation : p ≥ 0,01.

## Choix de la durée

`experiments/hiver_vide/choix.py` (moins d'une seconde) : **toutes les populations
s'éteignent, pour toutes les durées**, au premier hiver ou dans les 30 pas qui suivent
(pas 93 à 116), sauf deux à W = 10 (pas 180 et 277). Même W = 10 éteint tout : arrêt,
comme prévu, pour en parler avec Quentin. Attente réfutée (j'attendais une survie jusqu'à
15 ou 20 pas).

Ce qui se passe (une population, W = 10, description, pas une expérience) :

| pas | saison | effectif | énergie moyenne | mangent | bougent | nourriture par case |
|---|---|---|---|---|---|---|
| 25 | été | 69 | 23,6 | 97 % | 94 % | 4,5 |
| 80 | été | 131 | 20,0 | 94 % | 91 % | 3,8 |
| 85 | hiver | 85 | 9,6 | 94 % | 90 % | 0 |
| 90 | hiver | 18 | 6,1 | 88 % | 77 % | 0 |
| 93 | été | 3 | 11,0 | 71 % | 57 % | 0,6 |
| 112 | été | 0 | | | | 3,5 |

- En 25 pas d'été, la sélection ne garde que des agents qui mangent et bougent sans arrêt
  (le bon comportement quand la nourriture couvre toutes les cases).
- L'hiver arrive au pas 80 sur 131 agents qui ont en moyenne 20 d'énergie (la division à
  40 plafonne la réserve) et qui dépensent 3 par pas (entretien, manger, bouger) : en 10 pas,
  86 % meurent. Aucun ne change de comportement.
- Après l'hiver, les cases repartent de zéro (0,2 unité par case et par pas) : les
  survivants, presque vides, meurent avant de retrouver à manger.

Le premier hiver tombe sur une population qui n'en a jamais vu, et il ne laisse aucun
survivant pour que la sélection agisse. Ce n'est pas un problème de durée : la réserve
(au plus 40, 20 en moyenne) est trop petite devant la dépense d'un agent actif (3 par pas).

### Seuil de division relevé (décision de Quentin : « teste la 1 »)

Écrit avant la mesure. Idée : laisser les agents faire des réserves en été en relevant le
seuil de division (un nouveau-né a la moitié du seuil, la population initiale aussi).
Même critère de durée (le plus long W parmi 10 à 35 que 4 populations sur 4 supportent
6 000 pas), mêmes populations initiales tirées au hasard (même flux), pour un seuil de 80
puis de 100. **Retenu pour l'expérience : le plus petit seuil pour lequel une durée passe
le critère, avec cette durée** (le moins de changement possible au monde de référence).
Si aucun ne passe, arrêt et discussion avec Quentin. Le seuil s'applique aussi aux régimes
sans saisons et neutre de l'expérience.

Attente (Claude) : un agent actif dépense 3 par pas ; avec une réserve moyenne de 40 (seuil
80) il tient environ 13 pas d'hiver, avec 50 (seuil 100) environ 17 ; s'y ajoute la disette
du début d'été. Je m'attends à ce que 80 passe pour W = 10 seulement, et 100 pour W = 10 ou
15. Peu confiant : la sélection a pu produire en été des agents qui ne gardent pas leur
réserve.

Résultat (`choix.py --division 80 100`, 11 s ; pas 3 000 à 6 000) :

| seuil | W = 10 | W = 15 | W = 20 à 35 |
|---|---|---|---|
| 40 | 4 éteintes | 4 éteintes | 4 éteintes |
| 80 | **4 vivantes** (28 à 48 agents) | 4 éteintes (pas 383 à 1 424) | 4 éteintes |
| 100 | **4 vivantes** (45 à 71 agents) | 3 éteintes (pas 2 571 à 3 431), 1 vivante (35 agents) | 4 éteintes |

Comportement des populations vivantes :

| seuil, W | mangent : été | hiver | bougent : été | hiver | perte d'hiver |
|---|---|---|---|---|---|
| 80, 10 | 99,1 % | 96,6 % | 94,9 % | 92,5 % | 1,3 % |
| 100, 10 | 98,7 % | 95,2 % | 90,4 % | 94,4 % | 0,8 % |
| 100, 15 (1 pop.) | 96,2 % | **57,4 %** | 98,7 % | 93,7 % | 0,9 % |

Selon la règle fixée d'avance : **seuil 80, hiver de 10 pas**. Attente confirmée pour 80
(W = 10 seulement), à moitié pour 100 (W = 15 ne passe pas : 3 sur 4 éteintes).

**Mais le critère était mal posé** (erreur de Claude) : il ne demandait que la survie, pas
que l'hiver pèse. À (80, 10), l'hiver ne coûte presque rien : 1,3 % de perte, et 96,6 % des
agents essaient encore de manger. La réserve suffit à passer 10 pas en continuant de
chercher, donc rien ne pousse à reconnaître l'hiver ; l'hypothèse 2 serait très
probablement réfutée. Entre 10 et 15 pas, on passe d'un hiver sans effet à l'extinction.

Le seul signe d'un hiver reconnu, dans tous les essais de saisons : la population qui
survit à (100, 15) ne mange plus qu'à 57 % en hiver contre 96 % en été (39 points
d'économie d'hiver). Une seule population, au bord de l'extinction, qui a survécu peut-être
justement parce qu'elle a appris. Arrêt avant l'expérience, pour décider avec Quentin.

### La limite : hivers de 11 à 14 pas (décision de Quentin : « va pour la 2 »)

Écrit avant la mesure. W = 11, 12, 13, 14 aux seuils 80 et 100, mêmes 4 populations par
couple, 6 000 pas, même flux. **Retenu : le couple (seuil, W) au W le plus long que les 4
populations supportent ; à W égal, le seuil le plus bas.** W = 10 passe déjà aux deux
seuils. Garde-fou contre l'erreur précédente : si, au couple retenu, plus de 90 % des
agents essaient encore de manger en hiver, je le rapporte à Quentin au lieu de lancer
l'expérience. Sinon je lance l'expérience (protocole ci-dessus, avec ce seuil dans les
trois régimes) et je compte les extinctions : au bord de l'extinction, les populations
qui restent peuvent être celles qui ont appris, ce qui gonflerait l'effet.

Attente (Claude) : seuil 100 jusqu'à W = 12 ou 13, seuil 80 jusqu'à 11 ou 12 ; au couple
retenu, une économie d'hiver de quelques points seulement (la pression monte vite près de
la limite, mais 6 000 pas laissent peu de temps).

Résultat (`choix.py --division 80 100 --hiver 11 12 13 14`, 17 s) :

| W | seuil 80 : extinctions | seuil 100 : extinctions | seuil 100 : effectif final | mangent été / hiver (seuil 100) |
|---|---|---|---|---|
| 11 | 2 sur 4 | 0 | 16 à 107 | 97,7 % / 91,3 % |
| 12 | 3 sur 4 | 0 | 9 à 68 | 98,1 % / 88,7 % |
| 13 | 3 sur 4 | 0 | 5 à 7 | 99,0 % / 93,5 % |
| 14 | 2 sur 4 | 0 | 1 à 29 | 96,8 % / **74,7 %** |

Au seuil 80, les populations qui survivent réduisent déjà leur repas d'hiver (de 97 % à
89 % pour W = 11, de 95 % à 54 % pour W = 13), mais la moitié ou plus s'éteignent.
**Retenu selon la règle : seuil 100, hiver de 14 pas.** Garde-fou : 74,7 % des agents
mangent en hiver (moins de 90 %), donc l'expérience est lancée. Attente à moitié
confirmée : le seuil 100 va plus loin que prévu (W = 14), le seuil 80 moins loin (rien
au-delà de 10).

Avertissement, écrit avant l'expérience : à ce couple, les populations sont minuscules (1 à
29 agents au pas 6 000). Je m'attends à des extinctions dans le régime saisons ; si plus de
la moitié des 24 populations s'éteignent, les comparaisons ne porteront que sur les
survivantes, avec le biais dit plus haut, et je le rapporterai en tête du résultat. Les
générations sont plus lentes qu'au seuil 40 ; les comparaisons à génération égale en
tiennent compte.

## Résultat

(à compléter ; l'analyse complémentaire ci-dessous est écrite avant d'être lancée)

### Analyse complémentaire : réflexe ou mémoire ?

Écrit avant l'analyse, après avoir vu que 10 populations survivantes sur 14 mangent nettement
moins en hiver (18 à 39 points). L'agent ne perçoit pas la saison : pour lui, l'hiver n'est
qu'une longue suite de stimulus à 0 (« mon énergie n'a pas monté »). Question : mange-t-il
moins parce que le stimulus du pas d'avant est 0 (réflexe), ou parce qu'il a vu **plusieurs**
0 de suite (état interne qui compte) ?

Mesure (`experiments/hiver_vide/memoire.py`) : chaque population survivante est rejouée
jusqu'au bout (même graine ; effectif final vérifié) ; sur les 2 000 derniers pas, part des
agents qui mangent selon le nombre de pas depuis leur dernier stimulus à 1 (0 : le dernier
stimulus est 1 ; 1 à 2 ; 3 à 5 ; 6 à 10 ; plus de 10), toutes saisons confondues.
Lecture fixée d'avance : **réflexe** si la part qui mange à « 1 à 2 » et à « plus de 10 »
diffère de moins de 10 points ; **compte** si elle baisse d'au moins 10 points de « 1 à 2 »
à « plus de 10 ».

Attente (Claude) : « compte » pour la plupart des 10 populations qui économisent ; un pur
réflexe (« stimulus à 0 → ne pas manger ») arrêterait aussi de manger en été après chaque
échec, et l'agent ne pourrait plus repartir. Pour les 4 qui n'économisent pas : courbe plate
et haute.
