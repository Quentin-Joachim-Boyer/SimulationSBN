# Nourriture périssable et saisons

Écrit avant toute mesure ; « Choix de ρ » et « Résultat » sont remplis après.

## Pourquoi

Au résultat 20, la saison est ignorée pour la quatrième fois. Quentin : si les agents
mangent tout le temps, été comme hiver, c'est peut-être que manger n'est pas assez coûteux ;
il faudrait que ce soit rentable en moyenne en été, pas en hiver. Une mesure (4 populations
du régime saisons, pas 5 000 à 15 000) montre que manger reste rentable **tout l'hiver** :
gain net moyen d'une tentative +1,7 à +1,9 en été, +1,3 en début d'hiver, +0,9 en fin
d'hiver, parce que le stock accumulé sur les cases en été (2,6 unités par case à l'entrée
de l'hiver, encore 1,6 à la fin) nourrit l'hiver. Les quatre essais de saisons étaient donc
mal posés : rien ne rendait payant un comportement d'hiver.

Quentin préfère une nourriture qui pourrit **toute l'année** (moins d'hypothèses qu'un
pourrissement à l'entrée de l'hiver ou qu'un coût de tentative relevé).

## Règle

Chaque unité de nourriture posée sur une case pourrit et disparaît avec la probabilité ρ à
chaque pas, avant les arrivées du pas (`Monde(pourriture=ρ)`), comme le déchet disparaît
déjà à 5 % par pas. L'énergie perdue est comptée dans le bilan (test : bilan exact à chaque
pas, avec et sans conservation). Une seule valeur ρ pour toute l'année et pour les deux
régimes spatiaux ; sans effet en régime neutre. Pas de transformation en déchet (hypothèse
de plus, gardée pour plus tard).

## Choix de ρ (critère fixé ici, avant de mesurer)

Candidats : 0,05 (le taux du déchet), 0,1 et 0,2 (durées de vie moyennes de 20, 10 et 5
pas). Pour chacun : 4 populations du régime saisons (agent du résultat 20), 6 000 pas ;
mesure sur les pas 3 000 à 6 000 du gain net moyen d'une tentative de manger
(4 × servie − 1 − 4 × empoisonnée), en été et en seconde moitié d'hiver (pas 90 à 99 de
l'année). **Retenu : le plus petit ρ tel que le gain est positif en été et négatif en
seconde moitié d'hiver, sans extinction.** Si aucun ne convient, je le rapporte à Quentin
avant d'aller plus loin. Ce critère porte sur l'économie du monde, pas sur les mesures de
structure.

## Protocole de l'expérience

Comme au résultat 20 (`experiments/saisons_interne/run.py --pourriture ρ`) : régimes
saisons et sans saisons, tous deux avec la nourriture périssable, et neutre à saisons ;
24 populations, 200 années (20 000 pas), graine 0, nouveau flux de nombres aléatoires.
Mesures du résultat 20, plus le gain net d'une tentative en été et en hiver (repas servis
et empoisonnés comptés par saison). Comparaisons à génération égale et à pas égal.

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction ; neutre à la loi uniforme.
2. **L'économie de l'hiver change.** Dans le régime saisons, le gain net d'une tentative est
   négatif en hiver (sur toute la saison) et positif en été, à génération égale.
3. **Une réponse à l'hiver apparaît** : économie d'hiver d'au moins 10 points, et plus que
   dans le neutre (p < 0,01). Pour l'agent, l'hiver ne se voit que comme une suite d'échecs ;
   s'arrêter de manger demande de reconnaître cette suite, donc un état interne. Peu
   confiant (quatre échecs avant) ; réfutation : moins de 10 points.
4. **Structure.** Je ne prédis pas d'enrichissement des parties contrôle contre le neutre
   (p ≥ 0,01), comme dans tous les essais ; si l'hypothèse 3 tient, un enrichissement
   deviendrait plausible, et je le rapporterai quel que soit le sens.
5. **Le signal du résultat 20** (PC de 2 nœuds lue sur les poids, plus fréquente avec
   saisons que sans) : s'il était réel, il devrait réapparaître ici (p < 0,01 contre sans
   saisons). Réfutation : p ≥ 0,01.

## Choix de ρ

`experiments/nourriture_perissable/choix.py` (4 populations du régime saisons par valeur,
6 000 pas, mesure sur les pas 3 000 à 6 000) :

| ρ | effectif final | gain net d'une tentative : été | hiver, 1re moitié | hiver, 2e moitié |
|---|---|---|---|---|
| 0,05 | 31 à 52 | +2,32 | +1,75 | +0,79 |
| 0,1 | éteintes (4 sur 4) | | | |
| 0,2 | éteintes (4 sur 4) | | | |

**Aucune valeur ne remplit le critère** : à ρ = 0,05, manger reste rentable en fin d'hiver ;
à 0,1 et 0,2, la population s'éteint. Lecture : la pourriture fait chuter l'effectif (31 à
52 agents contre environ 175 sans pourriture), donc la concurrence ; chaque agent trouve
encore à manger en hiver. La densité compense la pourriture jusqu'à ce que la population ne
puisse plus se maintenir. Arrêt ici, comme prévu, pour décider avec Quentin.

### Valeurs intermédiaires (décision de Quentin : « teste 1 »)

Écrit avant la mesure. Même critère, même protocole (4 populations, 6 000 pas, mesure sur
les pas 3 000 à 6 000), ρ ∈ {0,06 ; 0,07 ; 0,08 ; 0,09}, flux de nombres aléatoires
distincts de ceux de la première mesure. Je note aussi le pas d'extinction.

Attente (Claude) : passage direct de « rentable en fin d'hiver » à « extinction », sans
valeur qui remplisse le critère ; le gain de fin d'hiver baisse avec ρ (+0,79 à 0,05) mais
reste positif tant que la population survit, parce que la densité baisse avec lui.
Réfutation : un ρ qui survit avec un gain négatif en fin d'hiver.

Résultat (`choix.py --rho 0.06 0.07 0.08 0.09`) :

| ρ | extinctions | pas d'extinction (phase dans l'année de 100 pas) |
|---|---|---|
| 0,05 | 0 sur 4 | |
| 0,06 | 3 sur 4 | 501, 604, 1302 (phases 1, 4, 2) |
| 0,07 | 4 sur 4 | 205, 207, 607, 703 (5, 7, 7, 3) |
| 0,08 | 4 sur 4 | 115, 402, 412, 594 (15, 2, 12, 94) |
| 0,09 | 4 sur 4 | 192, 197, 209, 298 (92, 97, 9, 98) |
| 0,1 | 4 sur 4 | 199, 199, 203, 298 (99, 99, 3, 98) |
| 0,2 | 4 sur 4 | 84, 88, 89, 90 (première fin d'hiver) |

La seule population qui survit à 0,06 (24 agents) mange encore avec profit en fin d'hiver :
gain net +2,32 en été, +1,77 en début d'hiver, **+0,70** en fin d'hiver. **Attente
confirmée** : aucune valeur ne remplit le critère ; on passe de « rentable en fin d'hiver »
à « extinction » entre 0,05 et 0,06.

Ce qui n'était pas prévu : **toutes les extinctions tombent en fin d'hiver ou dans les
quinze pas qui suivent**, et dans les premières années (avant le pas 1 302), donc sur une
population encore proche de la population initiale aléatoire. Deux lectures, que cette
mesure ne départage pas : la population meurt parce qu'elle n'a pas eu le temps de
s'adapter (problème de démarrage), ou parce qu'une population qui ne mange pas en hiver ne
peut pas tenir (problème de structure du monde). Rappel : l'apport d'été est celui du monde
sans saisons (200 par pas), l'hiver n'apporte rien.

### Diagnostic : rodage sans saisons (décision de Quentin : « fais le test »)

Écrit avant la mesure. Question : les extinctions viennent-elles d'une population pas
encore adaptée (démarrage) ou du monde lui-même (structure) ?

Protocole (`experiments/nourriture_perissable/rodage.py`) : ρ = 0,1 ; 4 populations par
régime, flux de nombres aléatoires à part.
- **rodage puis saisons** : 3 000 pas sans saisons (nourriture périssable), puis on allume
  les saisons (le pas 3 000 est le début d'un été) pour 6 000 pas, soit 60 années ;
- **contrôle sans saisons** : 9 000 pas sans saisons, même ρ.
Mesures : extinctions (pas et phase dans l'année), effectif à la fin du rodage et à la fin,
gain net d'une tentative de manger sur les pas 6 000 à 9 000 (été, 1re et 2e moitié
d'hiver ; contrôle : sur tous les pas).

Lecture fixée d'avance :
- contrôle éteint : la pourriture à 0,1 est trop forte même sans hiver ; le diagnostic ne
  conclut pas ;
- **démarrage** : contrôle vivant, au moins 3 populations sur 4 survivent aux 60 années de
  saisons, gain positif en été et négatif en 2e moitié d'hiver. Je proposerai alors à
  Quentin de garder ρ = 0,1 avec ce rodage pour l'expérience des saisons ;
- **la densité compense encore** : survie, mais gain positif en fin d'hiver ;
- **structure** : au moins 2 populations sur 4 éteintes après le rodage ; on passe à
  l'option 2 (été plus abondant), à décider avec Quentin.

Attente (Claude), peu confiante : le contrôle survit ; après le rodage, la population
s'éteint quand même dans les premiers hivers (lecture « structure »). Un rodage sans
saisons sélectionne des agents qui mangent sans arrêt, ce qui est le pire comportement
quand l'hiver arrive ; et un agent qui vient de se diviser n'a que 20 d'énergie, juste de
quoi tenir 20 pas d'hiver sans rien faire.

Résultat (`rodage.py`, 7 s) :

| population | effectif à la fin du rodage | issue |
|---|---|---|
| rodage 0 | 40 | éteinte au pas 3 097 : fin du 1er hiver (phase 97) |
| rodage 1 | 2 | éteinte au pas 3 121 : été (phase 21), déjà presque éteinte |
| rodage 2 | 40 | éteinte au pas 3 203 : juste après le 2e hiver (phase 3) |
| rodage 3 | | éteinte **pendant le rodage**, sans saisons (pas 1 982) |
| contrôle 0 à 3 | 27 à 36 | vivantes à 9 000 pas (30 à 38 agents) ; gain net +2,00 |

Lecture fixée d'avance : contrôle vivant, et les 3 populations qui ont atteint les saisons
sont éteintes, dont 2 de 40 agents au 1er ou au 2e hiver : **lecture « structure »,
attente confirmée**. Le rodage ne sauve pas la population : ce n'est pas un problème de
démarrage.

Réserve : à ρ = 0,1, le monde ne nourrit que 30 à 40 agents même sans hiver (une
population sur huit sans saisons s'est éteinte pendant le rodage). Avec si peu d'agents,
le hasard démographique pèse ; cela va dans le sens de l'option 2, qui augmente
l'effectif.

Mécanisme probable (non mesuré) : la réserve d'un agent est plafonnée par le seuil de
division (40) ; un nouveau-né part de 20, soit tout juste 20 pas d'hiver sans rien faire
(entretien 1 par pas), et un agent qui continue d'essayer de manger en dépense 2 par pas.
Passer l'hiver demande donc des agents gros au bon moment et qui cessent de manger ; la
sélection n'a pas le temps de les produire avant que l'hiver tue tout le monde.

## Résultat

**Piste abandonnée** (décision de Quentin, 19 décembre) : aucune pourriture ne rend manger
coûteux en hiver sans éteindre la population, et un rodage sans saisons n'y change rien.
L'expérience des saisons avec nourriture périssable n'a pas été lancée. La règle
(`Monde(pourriture=ρ)`) et ses tests restent dans le code. Suite : un hiver qui vide les
cases (journal/2026-12-19_hiver-vide.md).
