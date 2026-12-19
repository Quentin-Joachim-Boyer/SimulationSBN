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

## Résultat (résultat 21)

`experiments/saisons_interne/run.py --vide --hiver 14 --division 100` (24 populations par
régime, 213 années de 94 pas = 20 022 pas ; sorties `out/hiver_vide_14_division_100.*`).

**Extinctions : 10 populations sur 24 dans le régime saisons** (moins de la moitié : les
comparaisons portent sur les 14 survivantes, avec le biais annoncé) ; aucune dans les
régimes sans saisons et neutre. Les 10 éteintes l'ont été entre les pas 2 256 et 14 664
(générations 6 à 49), sans avoir appris à économiser en hiver (économie ≈ 0 dans leurs
20 dernières années).

**Deux groupes nets parmi les survivantes** (économie d'hiver de la dernière année) :

| groupe | populations | économie d'hiver | effectif final |
|---|---|---|---|
| économisent | 1, 4, 5, 7, 12, 13, 14, 20, 22 (et 11) | 18 à 42 points (11 : 9) | 51 à 100 |
| n'économisent pas | 8, 15, 16, 17 | 0 à 3,5 points | 16 à 47 |

Moyennes (saisons / sans saisons / neutre ; permutation saisons contre sans saisons, contre
neutre). Génération égale : fenêtre [13,6 ; 27,3], courte et précoce parce que le neutre
n'atteint que 29 générations au seuil 100 (sans saisons 95, survivantes du régime saisons
45 à 104).

| mesure | génération égale | p (neutre) | pas égal, 2e moitié | p (neutre) |
|---|---|---|---|---|
| économie d'hiver (points) | 13,4 ± 16,1 / — / 6,9 ± 3,3 | 0,064 | 20,1 ± 17,0 / — / 7,1 ± 3,4 | **0,0012** |
| bouger, hiver − été (points) | −11,4 / — / −14,4 | 0,41 | −11,1 / — / −14,5 | 0,30 |
| gain net d'une tentative en hiver | −1,07 / — / −1,00 | | −1,09 / — / −1,00 | |
| PSBN (%) | 0,06 / 0,90 / 3,48 | < 0,0001 (sans : 0,0039) | 0,07 / 1,11 / 3,53 | < 0,0001 |
| PC dynamique de 2 nœuds (%) | 17,4 / 14,0 / 34,5 | 0,012 | 14,5 / 20,3 / 34,7 | **0,0027** |
| PC dynamique de 1 nœud (%) | 40,0 / 33,7 / 58,2 | 0,025 | 39,8 / 28,8 / 58,4 | 0,019 |
| PTBN (%) | 12,1 / 7,7 / 8,7 | 0,51 | 12,3 / 5,2 / 8,8 | 0,57 |
| PC de 2 nœuds, poids (%) | 8,5 / 8,0 / 11,2 | 0,55 (sans : 0,92) | 9,1 / 6,4 / 11,2 | 0,71 |

Hypothèses :
1. **Contrôle : confirmée.** Aucune extinction hors du régime saisons ; neutre à la loi
   uniforme (écarts ≤ 1,8 point) ; gain d'hiver négatif.
2. **L'hiver est reconnu : à moitié.** À génération égale (le critère écrit), 13,4 points
   mais p = 0,064 : non confirmée. À pas égal, 20 points contre 7, p = 0,0012. L'économie
   monte régulièrement avec les générations (figure) jusqu'à environ 22 points ; la fenêtre
   à génération égale s'arrête avant. **Premier essai de saisons où une réponse à l'hiver
   apparaît**, dans 10 populations sur 24, avec le biais de survie : les populations qui
   n'apprennent pas meurent ou restent petites. L'économie du neutre (7 points) vient de ce
   que le stimulus y est toujours à 0 en hiver, pas d'une sélection.
3. **On bouge moins en hiver : réfutée** (−11 points, comme le neutre, p ≥ 0,30).
4. **Structure.** Contre le neutre : PSBN et PC dynamiques appauvries (p < 0,01 pour la PSBN
   et, à pas égal, pour la PC dynamique de 2 nœuds), comme dans le régime sans saisons et
   comme au résultat 17 : un effet de la sélection en général, pas de l'hiver. Contre sans
   saisons : seule la PSBN diffère (0,06 contre 0,90 %, p = 0,0039). Le PTBN est plus haut
   avec l'hiver vide (12 % contre 5 à 9 %), mais avec une dispersion énorme (± 22 à 27) et
   p ≥ 0,29. Aucune mesure de structure ne distingue les populations qui économisent.
5. **Signal du résultat 20 : réfutée** (PC de 2 nœuds par les poids, 8,5 contre 8,0 %,
   p = 0,92).

Visualisation : population 1, la première qui survit (la population 0 s'est éteinte au pas
3 760) ; c'est aussi l'une de celles qui économisent (38 points). Rejouée à l'identique
(effectif final 70, comme mesuré).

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


Résultat (`memoire.py`, 40 s ; 14 populations rejouées, effectifs finaux vérifiés) :

| pop. | économie | 0 | 1 à 2 | 3 à 5 | 6 à 10 | > 10 | lecture (toutes saisons) | 1 à 2 → > 10, **hiver seul** |
|---|---|---|---|---|---|---|---|---|
| 1 | 38 | 100 | 52 | 40 | 62 | 51 | réflexe | 53 → 38 (compte) |
| 4 | 34 | 100 | 79 | 51 | 52 | 51 | compte | 73 → 58 (compte) |
| 5 | 40 | 100 | 75 | 67 | 44 | 54 | compte | 50 → 59 |
| 7 | 18 | 100 | 76 | 98 | 61 | 79 | réflexe | 52 → 96 (oscille) |
| 11 | 9 | 100 | 90 | 83 | 84 | 79 | compte | 89 → 82 |
| 12 | 34 | 100 | 74 | 70 | 41 | 54 | compte | 51 → 64 (oscille) |
| 13 | 35 | 100 | 73 | 70 | 42 | 55 | compte | 51 → 65 (oscille) |
| 14 | 36 | 100 | 76 | 70 | 43 | 53 | compte | 51 → 60 |
| 20 | 29 | 100 | 61 | 62 | 47 | 54 | réflexe | 52 → 63 (oscille) |
| 22 | 42 | 100 | 74 | 57 | 57 | 51 | compte | 54 → 42 (compte) |
| 8, 15, 16, 17 | 0 à 3 | 100 | 100 | 99 à 100 | 99 à 100 | 95 à 99 | réflexe (plat) | plat, 98 à 100 |

Selon la lecture fixée d'avance (toutes saisons) : « compte » pour 7 des 10 populations qui
économisent, plat pour les 4 autres ; attente confirmée en apparence.

**Mais cette lecture est biaisée** (vu après coup) : en été, un agent qui ne mange pas
accumule de longues suites de 0 ; les classes longues sont donc peuplées d'agents qui
mangent peu, sans que personne ne compte. Vérification décidée après coup : la même mesure
en hiver seulement, où tous les agents voient la même suite de 0 et où presque aucun ne
meurt (les mêmes agents d'une classe à l'autre). En hiver, la part qui mange tombe **d'un
coup** de 100 % à environ 50 % dès le premier 0, puis **oscille** d'une classe à l'autre
(51, 67, 41, 64 % pour les populations 12 et 13) au lieu de baisser ; seules 1, 4 et 22
baissent encore de 12 à 16 points.

Lecture : l'économie d'hiver est surtout un **réflexe sur le dernier stimulus**
(« énergie montée → manger ; sinon, manger une fois sur deux à peu près »), porté par une
dynamique du cerveau qui oscille. Ce réflexe suffit : en été, l'agent qui vient d'échouer
remange vite ; en hiver, il dépense moitié moins. Il demande un état interne (une
oscillation), mais pas de compter les échecs. Preuve d'un comptage : au plus 3 populations,
à confirmer par une épreuve contrôlée (donner à chaque génotype la suite de stimulus 1, 0,
0, 0… et lire son moteur « ingérer »).