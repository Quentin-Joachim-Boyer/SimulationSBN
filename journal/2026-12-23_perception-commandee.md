# 2026-12-23 — Un pas d'agent par action, perceptions commandées par le cerveau (étape 1)

Branche `perception-commandee` (depuis `soeurs`).

## Décisions de Quentin (23 décembre, 10 h 47 à 11 h 14)

- La forte dépendance des comportements à k et à d (k pair ou impair) n'est pas souhaitable :
  revenir à **un pas d'agent par action** (k = 1). La latence qui en découle (ce qui arrive au
  pas t touche le cerveau à t + 1, les moteurs à t + 2) est acceptée pour l'instant ; un lien
  direct perception → moteur (réflexes) sera à penser plus tard.
- **Le cerveau boucle sur ses perceptions** : les nœuds de perception sont allumés ou éteints
  par le cerveau, et leurs arcs vers le cerveau sont **pondérés par la mesure du milieu**. Ce
  n'est pas réintégrer le capteur dans le cerveau : le monde n'écrit l'état d'aucun nœud, il
  module des poids. La mesure graduée viendra à l'étape 3 ; la fonction qui transforme une
  mesure en poids doit faire le moins d'hypothèses possible (proposition de Claude : linéaire,
  normalisée par le maximum que le monde donne).
- **Pas de règle particulière pour l'état nul** : l'asymétrie entre allumé et éteint est gardée
  (un cerveau éteint ne peut pas ouvrir ses perceptions, le monde ne peut pas le réveiller).
- Plus tard, des coûts plus unifiés (un coût par nœud allumé, peut-être selon les poids) :
  étape 2.
- Ordre convenu : (1) k = 1 et perceptions commandées, mesure binaire, coûts actuels ; (2) coût
  par nœud allumé ; (3) mesure graduée ; (4) coût des connexions, arcs réflexes. Le signal
  d'hiver est gardé en impulsion à l'étape 1 (il change de sens : l'agent ne le capte que si
  son nœud h est allumé au bon pas) ; à l'étape 2, une mesure continue de la saison sera
  proposée.

## Règle de l'étape 1 (`Corps(perception_commandee=True)`, `run.py --commandee`)

Nœuds : perceptions e (et h), cerveau c1 … cn, moteurs. À chaque pas du milieu (k = 1) :

- mesures m_e (1 si l'énergie a monté au pas précédent, sinon 0) et m_h (1 au premier pas de
  l'hiver, sinon 0) ;
- mise à jour synchrone : chaque nœud du cerveau j s'allume si
  Σ_cerveau w_ij·x_i + Σ_perception w_pj·x_p·m_p > 0 ; chaque nœud de perception p s'allume si
  Σ_cerveau w_ip·x_i > 0 (il ne lit que le cerveau) ; les moteurs lisent le cerveau d'avant la
  mise à jour (lecture retardée) et l'action se fait au pas suivant ;
- tous les arcs qui évoluent (cerveau → cerveau, cerveau → perception, perception → cerveau,
  cerveau → moteurs) sont dans [−2, 2] et mutent de même (1/96 par poids) : plus de poids
  dominant E ; aucun arc perception → moteur, perception → perception, ni vers lui-même ;
- au départ, l'état de chaque nœud (perceptions comprises) est tiré au hasard ; une fille
  hérite de l'état de son parent.

Monde : la grille uniforme du résultat 51 (apport 800, sans déchet, manger coûte 5, division à
100, hiver vide de 15 pas avec la rampe), moteurs relatifs, 3 nœuds de cerveau.

Mesures ajoutées : **écoute** (part des agents dont le nœud e, ou h, est allumé, été et hiver)
et **écoute du signal** (part des agents dont h est allumé au pas où le signal arrive).

## Contrôle de viabilité (écrit avant)

Avec signal, 4 populations par régime, 10 ans : viable si au moins 3 populations sur 4 du régime
saisons et toutes celles de sans saisons sont vivantes. Sinon, on ajuste l'apport (seul
paramètre touché), en le disant.

## Séries (écrites avant)

**C1S** (avec signal) et **C1** (sans signal) : 24 populations par régime, 8 au neutre,
`--arret` (au plus 100 ans). Comparaison avec U3S et U3 (même monde, k = 3, perception qui
force).

Hypothèses :
1. **On écoute** : e est allumé dans au moins 80 % des pas-agents d'été (saisons et sans
   saisons), contre environ la moitié au hasard ; h est allumé au pas du signal chez au moins
   70 % des agents avec l'hiver, et pas plus qu'au hasard sans saisons (où h ne sert à rien).
2. **Le signal sauve encore des populations** : moins d'extinctions avec signal que sans
   (C1S contre C1, Fisher p < 0,05), comme à k = 3 (8 contre 20 sur 24).
3. **Les rythmes restent** : repas rythmés l'hiver dans au moins la moitié des agents (U3S :
   64 %) ; à k = 1, tout cycle du cerveau se voit, donc les cycles visibles suivent la loi des
   cycles du cerveau, sans effet de parité.
4. Écouter ne coûtant rien à cette étape, **pas de porte saisonnière** : l'écoute de e ne
   diffère pas de plus de 5 points entre l'été et l'hiver.

Ce qui changerait la suite : si la latence de deux pas rend le monde non viable, ou si
personne n'écoute h au bon pas, le signal en impulsion n'a plus de sens dès l'étape 1.

## Contrôle de viabilité (11 h 19 à 11 h 23) : négatif avec le signal en impulsion

Avec signal en impulsion, 4 populations par régime, 10 ans :

| apport | saisons vivantes à 10 ans | sans saisons |
|---|---|---|
| 800 | 1 sur 4 | 4 sur 4 |
| 1 200 | 2 sur 4 | 4 sur 4 |
| 1 600 | 2 sur 4 | 4 sur 4 |

Le critère n'est atteint pour aucun apport : **le monde de l'étape 1 n'est pas viable** avec le
signal en impulsion. Ce n'est pas la nourriture : les populations atteignent la limite chaque
été (420 à 830 agents) et meurent l'hiver, de plus en plus à mesure que l'hiver s'allonge
(rampe de 10 à 15 pas). Les agents **continuent de bouger tout l'hiver** (90 à 99 % des pas) :
l'été, l'état « manger et avancer à chaque pas » est un point fixe du cerveau qui n'a pas besoin
de e (l'écoute de e tombe à quelques pour cent), et une impulsion d'un seul pas, de poids au
plus 2, seulement si h est ouvert, le fait rarement sortir de ce point fixe (à k = 3, elle
forçait les nœuds avec ±7). Ce n'est donc pas la latence (l'entrée d'hiver est constante),
mais la perte de la dominance, avec un signal d'un pas. Les populations qui survivent ont appris
à écouter h (88 à 95 % des agents au pas du signal) et ralentissent peu à peu.

Deux essais de plus, à titre d'information (apport 800, mêmes 10 ans ; décision à prendre par
Quentin) :
- **rampe d'hiver partant de 5 pas** au lieu de 10 : 4 populations sur 4 vivantes à 10 ans, mais
  4 à 46 agents en fin d'hiver (perte 88 %) : à la limite ;
- **mesure continue de la saison** (h mesure 1 à chaque pas d'hiver, `--saison-continue`) : 4
  sur 4, 175 à 255 agents en fin d'hiver, **perte 48 %** ; h écouté par 86 % des agents l'hiver ;
  manger 31 % et bouger 54 % des pas d'hiver.

## Décision de Quentin (11 h 31) : mesure continue de la saison

Pour l'étape 1, h mesure la saison : m_h = 1 à chaque pas d'hiver, 0 l'été (`--saison-continue`).
Idée de Quentin pour plus tard : introduire une complexité du monde que la pluripotence pourrait
transformer en une décision simple, par exemple une fonction de température au cours du temps à
laquelle on lie la production de nourriture (et peut-être d'autres choses) ; on complexifie le
monde en complexifiant cette fonction.

Les hypothèses 1 à 4 ci-dessus sont gardées telles quelles (l'« écoute du signal » devient la
part des agents dont h est allumé aux pas d'hiver). Elles ont été écrites avant le contrôle de
viabilité, dont on connaît maintenant les chiffres sur 4 populations et 10 ans (écoute de e :
33 % des pas d'été ; h : 86 % des pas d'hiver) : l'hypothèse 1 sur e sera probablement fausse.
Ajout, écrit avant la série :

5. La saison étant perçue en continu, rien n'est à retenir : `verrou_lu` n'est pas enrichi
   (pas au-dessus du neutre ni de sans saisons), et le mode d'hiver est commandé directement
   par h.

Séries lancées à 11 h 32 : **C1S** (perceptions commandées, saison continue) puis **C1**
(perceptions commandées, sans h), apport 800.

## Résultats (calcul de 11 h 32 à 11 h 40 ; analyse jusqu'à 11 h 43)

**C1S (saison continue) : arrêt à la convergence à 50 ans (5 min). C1 (sans h) : à 35 ans
(3 min).** Seconde moitié des 35 premières années, régime saisons :

| | C1S (saison mesurée) | C1 (sans h) | p | U3S (k = 3, impulsion) |
|---|---|---|---|---|
| extinctions | **4/24** | **21/24** | < 0,0001 (Fisher) | 8/24 |
| effectif de fin d'hiver | 240 | 86 (3 survivantes) | 0,0005 | 134 |
| perte d'hiver | **0,43** | 0,84 | 0,0004 | 0,70 |
| manger / bouger l'été | 0,96 / 0,97 | 0,67 / 0,68 | | 0,88 / 0,89 |
| manger / bouger l'hiver | 0,29 / 0,39 | 0,68 / 0,69 | 0,0006 / 0,0003 | 0,53 / 0,49 |
| repas rythmés l'hiver | **0,01** | 0,88 | 0,0002 | 0,63 |
| cycles visibles | 0,05 | 0,93 | | 0,82 |

(U3S : mêmes 50 premières années que C1S, seconde moitié ; extinctions sur 70 ans.)

Écoute (C1S, 50 ans, seconde moitié) : e allumé 22 % des pas d'été et 30 % des pas d'hiver ; h
allumé **94 % des pas d'été et 88 % des pas d'hiver**. Sans saisons : e 27 %, h 24 % ; neutre :
e 12 %, h 13 %.

Structure : `verrou_lu` 3,4 % (sans saisons 5,0 %, p = 0,03 ; neutre 2,6 %, p = 0,41) ; PTBN
13,4 % (sans saisons 16,9 % ; neutre 8,7 %, p = 0,08).

Exemple (C1S, population 0, agent suivi sur la page) : h ouvert, l'hiver ; sans h, son état 011
(« tourner à droite » seul, sans avancer) passe à 101 (manger et avancer) ; avec h, il reste en
011 : la mesure de la saison tient le cerveau sur un état d'hiver bon marché, et le lâche dès
que la mesure tombe.

Hypothèses :
1. On écoute : **réfutée pour e** (22 % des pas d'été, pas 80 %), **confirmée pour h** (88 % des
   pas d'hiver) ; mais sans saisons h est écouté par 24 % des agents, plus qu'au neutre (13 %).
2. Le signal sauve des populations : **confirmée** (4 extinctions contre 21).
3. Les rythmes restent : **réfutée** avec la saison mesurée (1 % de repas rythmés, 5 % de cycles) ;
   sans h, les 3 survivantes sont rythmées (88 %).
4. Pas de porte saisonnière sur e : **réfutée de peu** (22 contre 30 %, 8 points), sans effet :
   l'hiver, la mesure de e vaut toujours 0.
5. Pas de verrou, mode d'hiver commandé par h : **confirmée**.

**Lecture** : avec k = 1 et des perceptions commandées, la saison mesurée en continu suffit : les
agents gardent h ouvert toute l'année (il ne coûte rien) et la mesure les met directement en mode
d'hiver. Ils n'ont plus besoin ni de cycles, ni de mémoire, ni de e (l'été est « manger et avancer
à chaque pas ») ; la perte d'hiver tombe à 43 %. C'est la pluripotence fonctionnelle la plus
simple, portée par une perception, sans PC, comme prévu quand la perception est complète. Sans
h, presque tout meurt. L'étape 2 (un coût pour chaque nœud allumé) dira si fermer h et retenir
la saison devient intéressant.

## Page adaptée aux perceptions commandées (remarque de Quentin, 12 h 00)

La page ne montrait pas correctement les poids : le tableau gardait l'ancienne disposition (sans
les arcs cerveau → perception). Changements, pour les perceptions commandées :
- **tableau de tous les arcs** : lignes e, h, c1 … cn ; colonnes e, h, c1 … cn, moteurs ;
  colonnes e et h : ce que le cerveau envoie à chaque perception ; « · » où aucun arc n'existe
  (une perception ne lit que le cerveau et n'agit pas sur les moteurs) ;
- **graphe du réseau sous les mesures du pas affiché** : une perception de mesure nulle ne pèse
  rien, donc sous des mesures nulles le graphe est celui du cerveau seul (3 nœuds) ; quand une
  mesure vaut 1 (l'hiver pour h, un repas pour e), le nœud de perception entre dans le graphe
  (4 nœuds, un cube par valeur de ce nœud), et la transition du pas y est tracée en gras ; plus
  de flèche en tirets ;
- **lectures de population** : part des agents qui écoutent e et h, pas à pas ; la lecture
  « Déchet par case » est masquée quand il n'y a pas de déchet ;
- textes : l'introduction, le déroulé du pas, la note sur la saison et la note du graphe
  décrivent la nouvelle règle (ils décrivaient encore une perception qui force le cerveau).

Erreur corrigée en route : dans les pages à signal (k = 3), la note du graphe lisait les états
dans le désordre (« h c1 c2 » au lieu de « c1 c2 c3 »). Vérifié dans un navigateur (pas d'erreur,
un pas d'hiver et un pas d'été) ; une page de l'ancienne règle régénérée reste correcte.

Correction demandée par Quentin (12 h 11) : garder le graphe du cerveau seul ; les flèches en
tirets (blanches en mode sombre) disent ce qui se passe au pas affiché, et elles ne suivent pas
forcément le graphe quand une perception pèse, ce qui est normal. Le graphe à 4 nœuds sous la
mesure de l'hiver est retiré : le graphe est toujours celui du cerveau seul (3 nœuds) ; un pas où
une perception allumée de mesure 1 pèse est tracé en tirets avec le nom de la perception
(boucle à droite de l'état quand il reste sur place) ; seules les flèches suivies restent vives.
Le tableau de tous les arcs et les lectures d'écoute sont gardés.
