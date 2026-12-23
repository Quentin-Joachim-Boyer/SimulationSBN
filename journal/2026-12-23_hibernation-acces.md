# 2026-12-23 — Le réseau d'hibernation existe-t-il, et à quelle distance ?

Branche `cout-differencie`. Suite du résultat 55 : une hibernation ferait survivre 1,5 fois
plus d'agents à chaque hiver (R0 et R01), et aucune population ne la trouve. Demande de
Quentin (13 h 05) : faire rapidement cette vérification, puis tester des hivers plus longs
(journal `2026-12-23_hivers-longs.md`).

## Protocole (écrit à 13 h 07, avant tout calcul)

`experiments/couts/hibernation.py`. Un agent seul, simulé pas à pas avec la règle des
perceptions commandées (k = 1, latence de 2 pas) sur un calendrier fixe : 100 pas d'été, un
hiver de 15 pas, 30 pas d'été. Mesures : h vaut 1 l'hiver ; e vaut 1 l'été quand l'agent a
mangé au pas (de la nourriture partout l'été, assez pour que manger fasse toujours monter
l'énergie), 0 l'hiver (rien à manger). Le simulateur est vérifié contre `Vie` sur des
génotypes au hasard, dans un monde où chaque case est pleine l'été, sans mutation.

Un génotype **hiberne** s'il remplit les trois conditions :
- actif l'été : sur les 20 derniers pas d'été, manger à au moins 90 % des pas et avancer à au
  moins 80 % ;
- économe l'hiver : du 3e au dernier pas d'hiver, au plus 0,5 moteur allumé en moyenne (un
  agent actif en a 2 : manger et avancer) ;
- réveillé : du 10e au 30e pas de l'été suivant, de nouveau actif (mêmes seuils).

État de départ : celui de l'agent (fin de série, donc fin d'hiver), perceptions fermées ; les
100 pas d'été le mènent à son attracteur d'été. Un mutant part de l'état de son parent.

Mesures :
1. **Existence** : part des génotypes au hasard (poids uniformes dans [−2, 2], 200 000
   génotypes, états de départ au hasard) qui hibernent. C'est aussi le modèle nul pour 2.
2. **Distance** : pour le génotype le plus fréquent de chaque population (régime saisons, R0 et
   R01, 24 populations chacune), part des mutants à 1 poids changé (33 poids × 4 valeurs) et à
   2 poids changés (8 448) qui hibernent ; à 3 poids si aucun mutant à 2 n'hiberne.

Probabilités d'apparition, pour situer : une division donne un mutant simple précis avec la
probabilité 1/96 × 1/4 ≈ 1/384, donc environ 2 fois par génération dans une population de
1000 ; un mutant double précis, environ 7 × 10⁻⁶ par division, une fois en 150 générations.

Hypothèses :
1. Des réseaux d'hibernation existent à 3 nœuds : la part des génotypes au hasard qui hibernent
   est non nulle.
2. Ils sont loin des génotypes évolués : pour au moins 20 génotypes dominants sur 24 (R0 comme
   R01), aucun mutant simple n'hiberne. Sinon (un mutant simple suffit souvent), l'absence
   d'hibernation ne s'expliquerait pas par la distance et il faudrait chercher ailleurs (par
   exemple un coût caché, l'été, de ces mutants).

## Premiers résultats (13 h 07 à 13 h 09)

Vérification : le simulateur redonne les moteurs de `Vie` pas à pas pour 100 génotypes au
hasard sur 100 (monde plein l'été, sans mutation, 145 pas).

1. **Existence : confirmée.** 24 génotypes au hasard sur 200 000 hibernent (1,2 × 10⁻⁴).
2. **Distance, génotype dominant** : R0, aucun mutant simple n'hiberne pour 22 dominants sur 24
   (populations 4 et 12 : 4 et 2 mutants simples sur 132 ; mutants doubles : 4 populations sur
   24) ; R01, aucun pour 24 sur 24 (mutants doubles : 2 populations sur 24, 3 et 4 sur 8 448).
   Hypothèse 2 confirmée à la lettre, **mais le protocole était mal choisi** : le génotype
   dominant ne pèse que 1 % de sa population, les populations sont très diverses (les arcs
   inutilisés dérivent), et un seul génotype par population ne dit pas ce que la population
   produit.

## Mesures ajoutées avant de les lancer (13 h 09)

3. **Distance, par agent** : 50 agents tirés au hasard par population (24 populations, R0 et
   R01), tous leurs mutants simples ; 5 agents par population, tous leurs mutants doubles. On
   en déduit le nombre de mutants hibernants qui naissent par génération : une fille porte
   exactement une mutation avec la probabilité (33/96) e^(−33/96) ≈ 0,24, répartie sur les 132
   mutants simples ; environ 1000 naissances par génération.
4. **Compétition dans le vrai monde** (R0, populations 4 et 12, rejouées jusqu'à la fin de
   l'année 19) : 10 % des agents, tirés au hasard, reçoivent le génotype d'un mutant simple
   hibernant du dominant (en gardant leur état et leur place) ; témoin : 10 % reçoivent le
   dominant lui-même. On suit la part de leurs descendants pendant 5 ans.

Hypothèses :
3. Des mutants hibernants naissent régulièrement à R0 (au moins un par génération en moyenne),
   moins à R01.
4. Dans le vrai monde, la lignée du mutant hibernant gagne sur celle du témoin (part au moins
   doublée à 5 ans par rapport au témoin). Si elle ne gagne pas, le protocole (e = « a mangé »,
   nourriture partout l'été) cache un coût d'été de ces mutants, et le résultat 55 se lit
   autrement.

## Résultats des mesures 3 et 4 (13 h 09 à 13 h 13)

3. **Par agent** (1200 agents par série ; mutants doubles de 120) :

| | hibernent déjà | agents avec un mutant simple hibernant | part des mutants simples | hibernants simples nés par génération | agents avec un mutant double hibernant |
|---|---|---|---|---|---|
| R0 | 8 (0,7 %) | 5 % | 5,1 × 10⁻³ | ≈ 1,2 | 17 % |
| R01 | 1 (0,1 %) | 1 % | 6,8 × 10⁻⁴ | ≈ 0,16 | 7 % |

   Hypothèse 3 confirmée : à R0, un mutant hibernant naît environ une fois par génération et
   quelques agents hibernent déjà ; à R01, sept fois moins.

4. **Compétition dans le vrai monde** (R0), part des descendants des 10 % modifiés à la fin de
   chacune des 5 années :

| | témoin (dominant) | mutants hibernants |
|---|---|---|
| population 4 | 0,05 0,04 0,02 0,02 0,00 | 0,05 0,09 0,07 0,06 0,06 (mutant 0) ; 0,07 0,07 0,04 0,04 0,07 (mutants 1 à 3, identiques) |
| population 12 | 0,10 0,10 0,10 0,06 0,11 | 0,12 0,12 0,11 0,12 0,13 ; 0,12 0,14 0,14 0,12 0,15 |

   Diagnostic sur un an (population 12, mutant 1) : l'été, mêmes moteurs que les autres (2,0
   contre 1,96 par pas) et même énergie en fin d'été ; l'hiver, 0,09 moteur allumé par pas
   contre 1,7 : **il hiberne vraiment, et survit à 0,90 contre 0,65 pour les autres agents
   (0,74 pour son témoin)**. Mais sa lignée perd une partie de sa part pendant l'été (de 10 % à
   8,7 % ; le témoin aussi, de 10 % à 9,2 %), et l'hiver ne fait que la rattraper. Population 4 :
   le dominant lui-même économise déjà un peu l'hiver (0,87 moteur, survie 0,78) ; sa lignée,
   petite, se perd l'été.

   **Hypothèse 4 réfutée** : la lignée hibernante gagne sur le témoin, mais peu (population 12 :
   13 à 15 % contre 11 % au bout de 5 ans, environ +5 % par an ; population 4 : le témoin
   s'éteint, le mutant reste à 6 à 7 %), loin du facteur 1,5 par hiver.

## Lecture (corrige celle du résultat 55)

À R0, **l'accès n'est pas le problème** : le réseau d'hibernation est à une mutation pour 5 %
des agents, un mutant hibernant naît environ une fois par génération, et il hiberne vraiment
dans le vrai monde. Le calcul du résultat 55 surestimait l'avantage : il comparait l'hibernation
à la conduite active toutes choses égales d'ailleurs, sur un seul hiver. Dans le vrai monde, le
gain d'hiver (survie 0,90 contre 0,74 pour le même fond génétique) est en grande partie repris
l'été : l'avantage net est de l'ordre de quelques pour cent par an, assez faible pour que la
dérive et les mutations (qui cassent un réseau précis) l'emportent dans des lignées de quelques
dizaines d'agents. À R01, l'accès est sept fois plus rare, et écouter h a un coût d'été en plus.
Un hiver plus long devrait changer le rapport : la survie active tombe vite avec la durée de
l'hiver (énergie de fin d'été entre 0,2 et 0,8 du seuil), la survie en hibernation beaucoup
moins.
