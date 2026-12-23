# 2026-12-23 — Un nœud moins cher qu'une action

Branche `cout-differencie` (depuis `cout-noeuds`).

## Décision de Quentin (12 h 31)

Suite du résultat 54 (C2S : avec un coût égal pour chaque nœud allumé, percevoir ne paie plus) :
« commençons par la différenciation des coûts entre moteur et cerveau/perception ». Proposition
de Claude reprise : un nœud allumé (perception ou cerveau) coûte 1/10 d'un moteur.

## Règle (`run.py --echelle 10 --cout-noeud 1`)

Pour garder des énergies entières, toutes les énergies sont multipliées par 10 sauf le coût
d'un nœud : gain 40 par unité ingérée, métabolisme de base 10 par pas, chaque moteur 10 (manger,
avancer, droite, gauche), seuil de division 1000 (énergie de départ 500), et 1 par nœud du
cerveau ou de perception allumé. La nourriture (apport 800, cap 5 par case) ne change pas. Le
rapport r = (coût d'un nœud) / (coût d'un moteur) vaut 0,1 ; C2S est r = 1. Le reste est C2S
tel quel (perceptions commandées, k = 1, saison mesurée, grille uniforme, 3 nœuds de cerveau,
hiver vide de 15 pas). Le neutre (dérive) ne paie ni moteurs ni nœuds selon sa conduite, comme
avant ; il est multiplié par 10 lui aussi.

Effet de bord à noter : le capteur e (« mon énergie a monté ») change de sens pour une petite
bouchée : une unité ingérée (40) dépasse maintenant le coût d'un pas où l'on mange et avance
(31 avec un nœud), alors qu'à C2S elle l'égalait (4 contre 4).

## Calcul avant la série

À r = 0,1, avec un nœud du cerveau allumé : manger et avancer coûte 31 par pas ; hiberner en
gardant h ouvert (un nœud du cerveau, h, aucun moteur) coûte 12. Hiberner pendant les 15 pas
d'hiver économise 285, plus de la moitié de l'énergie de départ (500). Écouter h à chaque pas de
l'année coûte 315 ; l'écouter seulement une partie du temps coûte moins. Le gain et le coût sont
du même ordre : r = 0,1 est près du seuil où la perception commence à payer, ce qui rend un
balayage utile.

## Séries (écrites avant)

Viabilité : tous les coûts sont, en proportion du gain, inférieurs ou égaux à ceux de C2S
(0 extinction sur 24) ; pas de contrôle séparé. Si une série perd plus de 6 populations sur 24
au régime saisons, je le dirai et on rediscutera l'apport.

24 populations par régime (saisons, sans saisons), 8 au neutre, `--arret` (au plus 100 ans) :

- **R01** : r = 0,1 (`--echelle 10 --cout-noeud 1`), la série principale ;
- **R0** : r = 0, nœuds gratuits, mais manger coûte 1 comme à C2S (`--cout-noeud 0`) ; elle
  sépare les deux causes avancées au résultat 54 (écouter coûte, et manger est bon marché) ;
- **R03** : r = 0,3 (`--echelle 10 --cout-noeud 3`).

Modèles nuls : le neutre (dérive, rien n'est sélectionné) et sans saisons (h, constant, ne dit
rien ; l'écouter n'est qu'un coût).

Hypothèses (régime saisons, seconde moitié des années, moyennes sur les populations vivantes) :
1. **La saison est écoutée** : à R01, écoute de h l'été au-dessus de 10 % (C2S : 0,8 %) et
   au-dessus de sans saisons (permutation, p < 0,05).
2. **Une conduite d'hiver revient** : à R01, bouger l'hiver au moins 20 points sous bouger l'été
   (C2S : 98 contre 98 ; C1S : 46 contre 97).
3. **L'hiver tue moins** : à R01, perte d'hiver sous 0,55 (C2S : 0,66).
4. **Écoute partielle** : à R01, écoute de h l'été sous 70 % (C1S, nœuds gratuits : 94 %), le
   cerveau n'ouvrant h qu'une partie du temps (une sentinelle).
5. Pas de verrou enrichi : `verrou_lu` pas au-dessus du neutre ni de sans saisons.
6. **Balayage** : l'écoute de h l'été et l'écart bouger été − hiver décroissent quand r croît
   (R0 ≥ R01 ≥ R03 ≥ C2S) ; à R0, une conduite d'hiver comme en 2. Si R0 n'a pas de conduite
   d'hiver, la cause du résultat 54 est le coût de manger, pas celui des nœuds.

## Mesure ajoutée avant de la lancer (12 h 53) : ce que rapporterait une hibernation

Les trois séries sont finies et aucune n'a de conduite d'hiver, même R0 (détail plus bas). Pour
savoir si c'est faute d'avantage ou faute d'accès, je mesure sur les populations évoluées
(saisons, populations 0 à 7, rejouées jusqu'à la dernière année) l'énergie de chaque agent au
dernier pas de l'été, et j'en déduis la survie à un hiver de 15 pas sans nourriture pour deux
conduites : rester actif (manger et avancer, un nœud du cerveau : 3 par pas à R0, 31 à R01) et
hiberner (aucun moteur, un nœud du cerveau et h ouverts : 1 à R0, 12 à R01). Contrôle : la
survie active prévue doit être proche de la survie observée l'hiver suivant.

Hypothèse : si l'hibernation fait survivre au moins 1,2 fois plus d'agents, l'avantage existe
et l'absence de conduite d'hiver vient de l'accès (l'évolution ne trouve pas le réseau) ; sinon
la sélection est trop faible.

## Résultats (séries de 12 h 36 à 12 h 52 ; analyse jusqu'à 12 h 58)

R01 et R03 se sont arrêtées à la convergence à 35 ans (6 min chacune), R0 à 20 ans ; C2S à
20 ans. 0 extinction partout. Régime saisons, seconde moitié des années, moyennes sur les 24
populations (entre parenthèses : sans saisons, où h ne dit rien) :

| | R0 (r = 0) | R01 (r = 0,1) | R03 (r = 0,3) | C2S (r = 1) |
|---|---|---|---|---|
| écoute de h l'été | 36,0 % (23,8 %, p = 0,0002) | 4,6 % (3,8 %, p = 0,015) | 1,8 % (1,3 %, p < 0,0001) | 0,8 % (0,5 %) |
| écoute de e l'été | 32,2 % | 3,0 % | 1,1 % | 0,5 % |
| nœuds du cerveau allumés | 1,55 | 1,04 | 1,00 | 1,00 |
| bouger été / hiver | 95,4 / 92,9 % | 96,4 / 95,7 % | 97,2 / 97,0 % | 98,0 / 98,4 % |
| manger été / hiver | 98,9 / 95,7 % | 98,8 / 98,4 % | 98,8 / 98,7 % | 98,7 / 98,9 % |
| perte d'hiver | 0,39 | 0,41 | 0,47 | 0,66 |
| `verrou_lu` (neutre ; sans saisons) | 5,5 % (3,0 %, p = 0,09 ; 4,3 %) | 5,1 % (2,2 %, p = 0,004 ; 4,8 %, p = 0,59) | 5,5 % (2,2 %, p = 0,001 ; 6,2 %, p = 0,47) | 4,1 % (3,0 %, p = 0,27) |

Neutre de R01 et de R03 : identique à la décimale près (il ne paie pas les nœuds), écoute de e
et de h vers 14 %, 0,71 nœud allumé. C1S (nœuds gratuits, manger à 5, même monde) : manger /
bouger l'hiver 29 / 46 %.

Hypothèses :
1. La saison est écoutée (h > 10 % l'été à R01) : **réfutée** (4,6 %, à peine au-dessus de sans
   saisons).
2. Une conduite d'hiver revient à R01 : **réfutée** (bouger 95,7 % l'hiver contre 96,4 % l'été).
3. L'hiver tue moins à R01 (perte < 0,55) : **confirmée, mais sans changement de conduite** :
   rester actif coûte 31 × 15 = 465 sur un seuil de 1000, contre 4 × 15 = 60 sur 100 à C2S ;
   la perte suit le coût de l'hiver actif (R0 0,39 ; R01 0,41 ; R03 0,47 ; C2S 0,66).
4. Écoute partielle (< 70 %) : **sans objet** (h n'est presque pas écouté, pas de sentinelle).
5. Pas de verrou enrichi : **en partie réfutée** : `verrou_lu` est au-dessus du neutre à R01 et
   R03, mais égal à sans saisons ; comme le PTBN, c'est un nœud qui s'entretient et commande les
   moteurs, sans rapport avec les saisons.
6. Balayage : l'écoute de h décroît bien quand r croît (36 ; 4,6 ; 1,8 ; 0,8 %), l'écart bouger
   été − hiver aussi (2,5 ; 0,7 ; 0,2 ; −0,4 points), mais il reste minuscule partout. **R0 n'a
   pas de conduite d'hiver** : selon la règle écrite avant, la cause du résultat 54 n'est pas le
   coût des nœuds. Avec des nœuds gratuits, manger à 5 (C1S) donne une conduite d'hiver, manger
   à 1 (R0) n'en donne pas.

## Ce que rapporterait une hibernation (calcul de 12 h 54 à 12 h 57)

| | survie observée | prévue, actif | prévue, hibernant | rapport |
|---|---|---|---|---|
| R0 (8 populations, année 20) | 0,625 | 0,599 | 0,921 | 1,54 |
| R01 (8 populations, année 35) | 0,588 | 0,578 | 0,906 | 1,57 |

Le contrôle passe (prévue active proche de l'observée). L'énergie au dernier pas de l'été est
répartie de 0,2 à 0,8 du seuil de division (10e et 90e centiles), médiane 0,51. **Hypothèse
confirmée : une hibernation ferait survivre 1,5 fois plus d'agents à chaque hiver**, à R0 comme
à R01, et aucune population ne la trouve. À R0 elle ne coûterait rien l'été (nœuds gratuits) ;
à R01, écouter h à chaque pas d'été coûterait 1 sur 31, et une sentinelle moins.

**Lecture** : ce n'est pas l'avantage qui manque, c'est l'accès. Différencier les coûts rend
l'écoute moins chère et l'écoute remonte, mais elle ne se branche pas sur les moteurs : le
réseau qui arrête les moteurs quand h est allumé, garde un nœud et h allumés pendant l'hiver,
puis repart au printemps, n'est pas trouvé en 82 générations (R0) ou 151 (R01), alors qu'il serait très
sélectionné. Avec manger à 5 (C1S), l'arrêt de manger l'hiver rapportait 5 par pas et était
trouvé (en partie) ; à 1, il rapporte autant en survie mais l'évolution ne s'y rend pas.
Questions ouvertes : ce réseau existe-t-il à 3 nœuds avec la latence de 2 pas, et à combien de
mutations des génotypes évolués ? les séries s'arrêtent-elles trop tôt (convergence à 20 ou 35
ans, soit 82 à 165 générations) ?
