# 2026-12-23 — Un monde à énergie constante

Branche `monde-conserve` (depuis `connexions`). Écrit à 20 h 54, avant tout essai.

## Constat et demande de Quentin (20 h 41 et 20 h 51)

Deux sélections jouent à la fois : passer l'hiver, et la compétition l'été. Il faut donc
régler l'hiver à chaque changement pour que les populations ne s'éteignent pas (résultats 21 à
35, 58, 60, 61). Quentin veut un monde à énergie constante, où la seule sélection passe par la
compétition, tout en gardant des variations d'environnement. Décisions :
- l'énergie dépensée par un agent revient sur sa case, puis **diffuse** (plutôt qu'un retour
  sur la case exacte, qui rendait l'immobilité gratuite : voir plus bas) ;
- l'hiver **augmente toutes les dépenses**, dans un premier temps ;
- l'énergie totale est réglée par des essais pour **une densité proche de l'actuelle** (un
  agent pour quatre cases), **sur une grille de 32 × 32** si c'est possible.

## Règle (remplace l'apport d'été, le plafond, le gain de 4 et l'hiver vide)

Le monde contient une énergie totale fixe, partagée entre les agents et les cases (la
nourriture est comptée en énergie, une unité pour une unité). Au départ, 300 agents à 50 ;
le reste de l'énergie est réparti également sur les cases. À chaque pas t :

1. **Diffusion** : chaque case garde 1 − d de ce qu'elle porte et en donne d/4 à chacune de ses
   quatre voisines (grille torique) ;
2. déplacement (virages puis avance), comme avant ;
3. **repas** : un agent qui mange prend toute la case, partagée à parts égales entre ceux qui y
   mangent ; pas de plafond ;
4. **dépense** : le coût du pas (métabolisme 1, moteurs 1 chacun, nœuds allumés 0,1 chacun,
   connexions 0,03 par |w| des arcs qui partent d'un nœud allumé) est multiplié par f l'hiver ;
   il est **déposé sur la case de l'agent** (au plus son énergie : un agent qui meurt dépose ce
   qu'il avait) ; ce dépôt diffuse au pas suivant avant que quiconque puisse le manger ;
5. morts à 0, divisions à 100 (l'énergie est partagée, rien ne se perd).

Le dépôt diffuse avant d'être mangé : sinon un agent immobile qui mange à chaque pas
récupérerait toute sa dépense, plus ce qui arrive de ses voisines, et ne perdrait jamais rien.

Mesure e : variation d'énergie du pas / 20 (la valeur d'avant ; il n'y a plus de « case pleine »
pour la définir), bornée à [−1, 1]. h : 1 l'hiver. Régime **sans saisons** : les coûts ne
changent pas l'hiver, h suit quand même le calendrier (modèle nul de la saison, inchangé).

**Choix de Claude, à discuter** : d = 0,1 ; f = 2 ; grille de 32 × 32 ; hiver fixe de 30 pas
sans rampe si l'essai de viabilité le permet (préférence de Quentin du 23 décembre, 14 h 06 :
pas de rampe si elle n'est pas nécessaire), été de 60 pas inchangé pour l'instant.

**Ce qui disparaît avec l'ancien monde** : le protocole d'hibernation (`simsbn.hibernation` et
les mesures `hiberne_genome` / `hiberne_fantome`), écrit pour des repas d'une case pleine et un
hiver sans nourriture. Le fantôme reste le nul des mesures de génotype (`poids`, `reflexe_h`).
**Mesures ajoutées** : naissances par agent et par an (`naissances` : le renouvellement, pour
voir si le monde gèle) et part de l'énergie posée sur les cases (`energie_cases`).

## Ce que j'attends, avant de coder (raisonnement)

Dans un monde bien mélangé par la diffusion, la nourriture des cases tend vers un niveau u. Un
agent immobile qui mange à chaque pas reçoit, par pas, (1 − d) × sa dépense c plus environ
d × u venu des voisines : il gagne d × (u − c). Un vagabond mange une case neuve par pas : il
gagne u − c′, avec c′ = c + 1 (le moteur avancer). Chaque conduite, si elle domine, fait
descendre u jusqu'à son seuil (u = c pour l'immobile, u = c′ pour le vagabond) ; la conduite
au seuil le plus bas l'emporte (règle du R* en écologie). **Prédiction : l'immobilité gagne**,
et une conduite immobile qui ne mange qu'un pas sur deux (dépense plus faible, la case se
remplit entre deux repas) gagne encore mieux. Multiplier tous les coûts par f l'hiver
multiplie les deux seuils : l'ordre ne change pas. Les vagabonds ne pourraient gagner que par
l'hétérogénéité du monde (cases riches laissées par les morts, groupes), que la diffusion
efface. Si c'est vrai, il n'y aura pas deux conduites selon la saison, donc pas de
pluripotence fonctionnelle à sélectionner : ce serait à corriger avant les séries.

## Essais prévus

1. **Bilan** (test) : l'énergie totale (agents et cases) reste constante à l'arrondi près, pas
   après pas, avec morts et divisions.
2. **Énergie totale** (génotypes au hasard, 8 populations, 40 ans, d = 0,1, f = 2, sans rampe) :
   la plus petite énergie totale, parmi quelques valeurs, qui donne en moyenne au moins 250
   agents en fin d'été (un pour quatre cases) ; viable si aucune population ne s'éteint ; si des
   populations s'éteignent sans rampe, on remet la rampe et on recommence.
3. **Agents construits à la main**, sans mutation, à parts égales au départ, 20 ans, d = 0,1 et
   d = 0,5, avec et sans saisons :
   - **S**, sédentaire : un nœud qui s'entretient commande « ingérer » ;
   - **V**, vagabond : le même commande « ingérer » et « avancer » ;
   - **X**, vagabond l'été, sédentaire l'hiver : V, qui ouvre h, et h → avancer à −2 ;
   - **Y**, sédentaire l'été, vagabond l'hiver : S, qui ouvre h, et h → avancer à +2 ;
   - **P**, sédentaire qui mange un pas sur deux : deux nœuds en cycle, l'un commande
     « ingérer ».
   Mesures : part de chaque type à la fin, naissances par agent et par an.

## Hypothèses

1. Le bilan est exact.
2. Une énergie totale donne environ 250 agents sans extinction et sans rampe.
3. (Prédiction du raisonnement ci-dessus) sans saisons, S et P battent V, et P bat S ; avec
   l'hiver (f = 2), le même ordre, et X ne fait pas mieux que S.
4. Le monde ne gèle pas : il naît au moins 0,05 agent par agent et par an après la 10e année
   (mesure du renouvellement), avec les génotypes au hasard comme avec les types construits.

Si l'hypothèse 3 est confirmée, ce monde n'offre pas de conduite saisonnière à sélectionner : je
ne lancerai pas de série d'évolution complète avant d'en parler avec Quentin.

## Résultats des essais (20 h 54 à 21 h 00)

**1. Bilan** : exact (test `test_bilan_d_energie_exact` : 300 pas, morts et divisions, énergie
du monde constante à 10⁻¹² près) ; dépôt puis diffusion avant le repas vérifiés sur un
sédentaire seul (`test_depot_puis_diffusion_avant_le_repas`). Le protocole d'hibernation et ses
tests sont retirés (66 tests en 4 s).

**2. Énergie totale** (8 populations par régime, 40 ans, d = 0,1, f = 2, hiver fixe de 30 pas,
moyennes des années 20 à 39) :

| énergie totale | fin d'été (saisons) | fin d'hiver | sans saisons | naissances par agent et par an | énergie sur les cases | avancer été / hiver |
|---|---|---|---|---|---|---|
| 17 000 | 236 | 219 | 249 | 0,11 | 37 % | 44 / 32 % |
| **19 000** | **274** | 252 | 287 | 0,12 | 36 % | 41 / 34 % |
| 21 000 | 311 | 290 | 323 | 0,12 | 33 % | 39 / 28 % |

Aucune extinction, sans rampe. Par la règle écrite avant : **19 000** (la plus petite qui donne
au moins 250 agents en fin d'été) ; **hiver fixe** de 30 pas (la rampe n'est pas nécessaire).
Le renouvellement est lent : environ 0,12 division par agent et par an, 22 à 25 générations en
40 ans (G0 : 72 générations en 45 ans).

**3. Agents construits à la main** (`experiments/conserve/a_la_main.py` ; 4 populations, 60 ans,
sans mutation ; part de chaque type) :

| | année 10 | année 30 | année 60 | naissances |
|---|---|---|---|---|
| d = 0,1, sans saisons | S 0,38, Y 0,31, P 0,20 | S 0,36, Y 0,59 | **Y 0,83**, S 0,17 | 0,041 |
| d = 0,1, saisons | S 0,43, X 0,47 | X 0,74, S 0,26 | **X 0,93**, S 0,07 | 0,071 |
| d = 0,5, sans saisons | Y 0,65 | Y 1,00 | **Y 1,00** | 0,076 |
| d = 0,5, saisons | X 0,80 | X 1,00 | **X 1,00** | 0,090 |

V (toujours en mouvement) et P (un repas sur deux) disparaissent partout.

Hypothèses :
1. Bilan exact : **confirmée**.
2. Environ 250 agents sans extinction ni rampe : **confirmée** (19 000).
3. **Réfutée** : l'immobilité ne gagne pas, et P perd. Avec l'hiver, **X** (vagabond l'été,
   immobile l'hiver) l'emporte : ce monde sélectionne une conduite qui change avec la saison.
   Sans saisons, **Y** gagne : h suit toujours le calendrier, et Y s'en sert comme d'une horloge
   pour bouger un tiers du temps ; bouger une partie du temps bat l'immobilité comme le
   mouvement permanent.
4. Pas de gel : **confirmée** pour les génotypes au hasard (0,12) et pour trois essais sur
   quatre des types construits ; d = 0,1 sans saisons donne 0,041, sous le seuil de 0,05.

**Pourquoi le raisonnement était faux** : il supposait un monde bien mélangé, où un immobile
reçoit de ses voisines le niveau moyen u. Mais un immobile qui vide sa case à chaque pas en fait
un puits : la diffusion vide les cases autour de lui, et ce qui lui arrive est bien plus bas que
la moyenne. Un agent qui bouge de temps en temps quitte la zone qu'il a vidée et retrouve des
cases au niveau moyen. L'hiver, tout coûte deux fois plus, y compris avancer, et rester devient
meilleur ; d'où X. Le raisonnement en champ moyen ne vaut pas ici : c'est l'appauvrissement
local qui donne une raison de bouger.

**Conséquence pour le modèle nul** : sans saisons, h n'est plus inutile, il sert d'horloge.
« Sans saisons » reste le nul de la **direction** de la conduite (s'arrêter l'hiver), pas de
l'écoute de h. Un nul où h ne dit rien du tout (h toujours à 0, ou au hasard) serait à discuter
avec Quentin.

**Mesure ajustée** : `reflexe_h` devient la part des génotypes dont l'arc h → avancer est
négatif (au hasard : 2/5) ; la conduite d'hiver attendue est de rester sur place, pas
d'arrêter de manger.

## Série E0 (écrite avant, 21 h 00)

Le monde à énergie constante (énergie totale 19 000, d = 0,1, f = 2, hiver fixe de 30 pas, été
de 60 pas, 32 × 32), réflexes et coût des connexions 0,03 ; 24 populations par régime,
`--arret` (au plus 100 ans). Modèles nuls : sans saisons (direction de la conduite), fantôme
(poids, arc h → avancer).

Hypothèses :
1. **Viabilité** : au plus 1 extinction sur 24 avec l'hiver.
2. **Conduite saisonnière** : avancer l'été − avancer l'hiver d'au moins 10 points avec l'hiver,
   et plus grand que sans saisons (p < 0,01).
3. **Par h** : l'arc h → avancer est négatif chez une part des génotypes plus grande que chez
   le fantôme (p < 0,01) avec l'hiver ; sans saisons, pas de sens préféré (horloge utilisable
   dans les deux sens).
4. **Renouvellement** : au moins 0,05 division par agent et par an.
5. **Convergence** : la série peut ne pas converger en 100 ans (évolution lente, environ 0,6
   génération par an) ; noté sans être une réfutation.

## Résultats de E0 (série de 21 h 00 à 21 h 03 ; analyse jusqu'à 21 h 05)

E0 a convergé à 60 ans (24 générations en moyenne). Seconde moitié des années :

| | saisons | sans saisons | p |
|---|---|---|---|
| extinctions | 0 / 24 | 0 / 24 | |
| effectif de fin d'été / de fin d'hiver | 276 / 260 | 287 / 287 | |
| naissances (divisions par agent et par an) | 0,091 | 0,071 | |
| énergie posée sur les cases | 34 % | 18 % | |
| manger, été / hiver | 96 / 96 % | 96 / 96 % | |
| **avancer, été / hiver** | **36,6 / 30,0 %** | 38,0 / 37,2 % | hiver : 0,0024 |
| avancer été − hiver, par population | **+6,5 points** (de −13,9 à +32,4) | +0,8 | 0,0077 |
| arc h → avancer négatif, génotype / fantôme | 0,42 / 0,41 | 0,41 / 0,40 | n.s. |
| arc e → avancer négatif, génotype / fantôme | 0,27 / 0,31 | 0,27 / 0,28 | |
| h écouté l'été | 19 % | 11 % | 0,075 |
| e écouté l'été | 25 % | 31 % | n.s. |
| somme des \|w\|, génotype − fantôme | −2,2 (p = 0,0005) | −0,4 (n.s.) | |

Avec l'hiver, les populations se partagent : 9 sur 24 avancent de 11 à 32 points de moins
l'hiver, les 15 autres à peu près autant (de −14 à +6). *(Corrigé à 21 h 17 : j'avais écrit 10 et
14, une erreur de compte.)*

**X contre les évolués** (8 populations finales de E0, 10 % d'agents X ajoutés, sans mutation,
30 ans ; témoin : 10 % de copies du génotype dominant de la population) : X finit à 0,105 en
moyenne (0 dans 5 populations, 0,39 et 0,44 dans 2), le témoin à 0,10 (de 0 à 0,42). X ne fait
pas mieux que les évolués : ils ont trouvé au moins aussi bien, en bougeant un tiers du temps
l'été au lieu de tout le temps. La dérive est forte (le témoin, neutre, va de 0 à 0,42 en 30 ans) :
avec 270 agents, le hasard pèse beaucoup.

Hypothèses :
1. Viabilité : **confirmée** (0 extinction).
2. Conduite saisonnière d'au moins 10 points : **réfutée** (6,5 points en moyenne), mais
   l'écart avec sans saisons est net (p = 0,008) et 9 populations sur 24 dépassent 10 points.
3. Par h : **réfutée** (arc h → avancer négatif chez 42 % des génotypes, comme le fantôme ; h
   écouté 19 % des pas). La baisse de mouvement l'hiver ne passe pas par le réflexe de h.
4. Renouvellement : **confirmée** (0,09 division par agent et par an).
5. Convergence : à 60 ans.

**Lecture** : le monde à énergie constante est viable sans réglage de l'hiver, et il sélectionne
une conduite saisonnière, plus faible et moins générale que celle du monde à apport (avancer
l'hiver 30 % au lieu de 7 %). La conduite d'été n'est plus « tout faire tout le temps » mais
bouger environ un tiers du temps, en mangeant presque toujours : un compromis entre rester et
chercher, qui vient de l'appauvrissement des cases autour de chacun. h n'est pas l'information
qui sert : soit l'hiver se lit autrement (la baisse d'énergie, e, ou l'état du cerveau), soit
l'écart d'hiver de ces populations passe par une conduite qui ne dépend d'aucune perception
(un rythme). À examiner avant d'aller plus loin.
