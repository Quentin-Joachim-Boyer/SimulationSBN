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
