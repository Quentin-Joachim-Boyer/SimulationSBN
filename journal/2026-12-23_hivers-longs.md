# 2026-12-23 — Des hivers plus longs

Branche `cout-differencie`. Demande de Quentin (13 h 05) : « tester des hivers plus longs ».
Écrit à 13 h 13, avant les séries.

## Pourquoi

À R01 (nœud à 1/10 d'un moteur, hiver de 15 pas), aucune conduite d'hiver ; l'hibernation
existe et rapporte en hiver, mais l'été reprend presque tout le gain (journal
`2026-12-23_hibernation-acces.md`). L'énergie en fin d'été est répartie entre 0,2 et 0,8 du
seuil de division (1000). Rester actif coûte 31 par pas, hiberner 12 : avec un hiver de
W pas, un agent actif survit s'il a plus de 31 W, un hibernant s'il a plus de 12 W. Survie
active prévue d'après la répartition d'énergie : environ 0,58 à W = 15, 0,3 à W = 20, 0,03 à
W = 30 ; en hibernant : 0,9 à W = 15, 0,85 à W = 20, 0,75 à W = 30.

## Séries

Monde de R01 tel quel (`--echelle 10 --cout-noeud 1`), seule la durée maximale de l'hiver change
(`--hiver W`) ; la rampe est gardée : l'hiver commence à 10 pas et s'allonge d'un pas par an
jusqu'à W (W = 30 atteint à l'année 20). 24 populations par régime, 8 au neutre, `--arret`
(au plus 100 ans) :

- **H20** : W = 20 ;
- **H30** : W = 30.

Comparées à R01 (W = 15) ; modèles nuls : sans saisons (h ne dit rien) et le neutre. Mesure
ajoutée après coup, sur les populations finales : la part des agents qui hibernent selon le
protocole de `experiments/couts/hibernation.py`, avec l'hiver de la série.

Hypothèses (régime saisons, seconde moitié des années) :
1. **Une conduite d'hiver** : bouger l'hiver au moins 10 points sous l'été à H20, au moins 30
   points à H30 (R01 : 0,7 point).
2. **Des hibernants** : plus de 20 % des agents finaux hibernent à H30 (R01 : 0,1 %).
3. **h est écouté** : écoute de h l'été au-dessus de R01 (4,6 %) et de sans saisons, à H30.
4. **Viabilité** : au plus 6 extinctions sur 24 à H30 ; au-delà, je le dirai.
5. **Pas de verrou** : h est mesuré pendant tout l'hiver, rien n'est à retenir ; `verrou_lu`
   pas au-dessus de sans saisons. Une hibernation qui passe par un nœud de contrôle allumé par h
   serait une partie de contrôle (pluripotence structurelle) sans mémoire.

## Résultats (séries de 13 h 13 à 13 h 44 ; analyse jusqu'à 13 h 45)

H20 n'a pas convergé en 100 ans (la conduite d'hiver progressait encore : bouger l'hiver −3 à
−5 points par décennie) ; H30 a convergé à 70 ans. 0 extinction partout. Régime saisons,
seconde moitié des années (H20 : années 50 à 99 ; H30 : 35 à 69) :

| | R01 (W = 15) | H20 (W = 20) | H30 (W = 30) | sans saisons |
|---|---|---|---|---|
| bouger été / hiver | 96 / 96 % | 96 / **67 %** | 96 / **22 %** | 97 % |
| manger été / hiver | 99 / 98 % | 98 / 70 % | 98 / 24 % | 99 % |
| écoute de h l'été / l'hiver | 4,6 / 4,2 % | 46 / 40 % | **94 / 88 %** | 3,2 % |
| nœuds du cerveau allumés, été / hiver | 1,04 / 1,04 | 1,05 / 1,25 | 1,05 / **1,53** | 1,02 |
| perte d'hiver | 0,41 | 0,52 | 0,52 | — |
| agents finaux qui hibernent (protocole) | 0,1 % | 36 % (16 populations sur 24 au-dessus de 10 %) | **83 % (24 sur 24, de 70 à 91 %)** | 0 % |
| `verrou_lu` | 5,1 % | 4,6 % | 2,7 % (sans saisons 5,3 %, p < 0,0001) | 5,3 % |
| PTBN (`controle_cerveau`) | 17 % | 15 % | 9,2 % (sans saisons 15,8 %, p < 0,0001) | 15,8 % |
| générations (moyenne) | 151 | 490 | 384 | — |

Neutre : personne n'hiberne (0 %), écoute de h vers 11 %. Sans saisons : personne n'hiberne.

**H20** : les populations se partagent en deux. 16 sur 24 ont basculé (dans les 10 dernières
années : bouger l'hiver 23 à 52 %, h écouté 68 à 95 % des pas d'été, perte 0,29 à 0,45) ; 8 non
(bouger l'hiver 84 à 96 %, h écouté 3 à 21 %, perte 0,61 à 0,67). La part de l'hibernation
monte encore à 100 ans. **H30** : toutes les populations ont basculé entre les années 20 et 35,
juste après que l'hiver a atteint 30 pas (année 20), au prix d'un goulot : pendant les années
10 à 30, la perte d'hiver monte à 0,78 et certaines populations tombent à 30 agents en fin
d'hiver, sans s'éteindre.

**Comment elles hibernent** (état du cerveau à la fin de l'été et à la fin de l'hiver, chez les
hibernants) : à H30, chez 62 % d'entre eux (H20 : 74 %), **l'état d'hiver est l'état d'été plus
au moins un nœud** (en moyenne 1,05 nœud allumé l'été, 1,53 l'hiver) : h allume un nœud qui inhibe « manger » et « avancer », pendant que le nœud d'été
reste allumé et garde h ouvert ; quand h s'éteint, ce nœud s'éteint et les moteurs repartent.
5 % (H20 : 10 %) éteignent au contraire un nœud ; 33 % (15 %) passent par un autre état. Tous
écoutent h à chaque pas de l'été (aucune sentinelle). Exemples (H20, populations 1, 3, 7, 18) :
un nœud d'été qui s'entretient, commande manger et avancer et ouvre h ; un nœud « porte » que h
allume (poids +1 ou +2), qui ne s'entretient pas, et dont les arcs vers manger et avancer sont
négatifs.

Hypothèses :
1. Une conduite d'hiver (−10 points à H20, −30 à H30) : **confirmée** (−29 et −74 points).
2. Plus de 20 % d'hibernants à H30 : **confirmée** (83 %).
3. h écouté à H30, au-dessus de R01 et de sans saisons : **confirmée** (94 % contre 4,6 et
   3,2 %).
4. Au plus 6 extinctions sur 24 à H30 : **confirmée** (0), malgré un goulot à 30 agents.
5. Pas de verrou : **confirmée**, et même l'inverse : `verrou_lu` et le PTBN baissent sous sans
   saisons à H30. Ces deux mesures ne voient pas la porte (un nœud allumé par h, sans mémoire).

**Lecture** : avec un hiver assez long, la pluripotence fonctionnelle apparaît et se généralise :
la même population mange et avance l'été et s'arrête l'hiver, selon h. Elle passe le plus
souvent par une structure simple de partie de contrôle : un nœud d'été (la partie opérative,
qui fait manger et avancer) et un nœud porte que la perception de la saison allume et qui
l'empêche d'agir. C'est la pluripotence structurelle cherchée, sous sa forme la plus simple,
sans mémoire puisque h est mesuré tout l'hiver. Les mesures de structure actuelles (PTBN,
`verrou_lu`) ne la voient pas : il faudra une mesure de la porte.
