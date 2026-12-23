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
