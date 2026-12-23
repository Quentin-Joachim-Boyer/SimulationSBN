# 2026-12-23 — Le coût des connexions dans le modèle

Branche `connexions` (depuis `grille-64`). Écrit à 20 h 16, avant les séries.

## Demande de Quentin (20 h 15)

« J'aimerais que les poids des arcs jouent sur la dépense d'énergie. » Le coût existe depuis
le résultat 60 (`Monde.connexion`) mais vaut 0 dans la référence G0.

## Règle (inchangée depuis le résultat 60)

À chaque pas, c × (somme des |w| des arcs qui partent des nœuds allumés, du cerveau et des
perceptions). Avec les réflexes, une perception allumée paie aussi ses arcs vers les moteurs.
Le coût ne dépend pas de la mesure (choix de Claude au résultat 60, gardé). Le protocole
d'hibernation paie le même coût (`cout_du_pas` partagé).

## Séries (écrites avant)

**C01** (c = 0,01) et **C03** (c = 0,03) : le modèle de G0 (réflexes, 64 × 64, apport 800,
été de 60 pas, rampe de 10 à 30) ; 24 populations par régime, `--arret`. Comparées à G0
(c = 0). Modèles nuls : le fantôme (poids) et sans saisons.

**Règle de choix, écrite avant** : le modèle prend le plus grand c des deux qui laisse au plus
1 extinction sur 24 avec l'hiver. Si aucun ne passe, rien n'est adopté et la question revient
à Quentin. (Quentin peut choisir une autre valeur ; la règle ne sert qu'à ne pas choisir après
avoir regardé le reste.)

## Hypothèses

1. **Viabilité** : 0 extinction à c = 0,01 (R01, 32 × 32 sans réflexes : 0 sur 24). À 0,03,
   prédiction : au moins 2 extinctions (R03 : 5 sur 24).
2. **Élagage** : somme des |w| du génotype sous celle de son fantôme d'au moins 2 à c = 0,01 et
   d'au moins 4 à c = 0,03, avec l'hiver (R01 : −2,2 ; R03 : −4,2) ; plus faible sans saisons.
3. **Un coût fonctionnel élague ce qui sert souvent** : comptés sur les populations finales,
   génotype contre fantôme, les arcs qui partent de h (allumé à 98 % des pas) baissent ; ceux
   qui partent de e (allumé à 2 % des pas) ne baissent presque pas (écart au fantôme de moins
   de 0,5). Réfutée si les arcs de e baissent autant que ceux de h.
4. **La conduite d'hiver reste** : hibernants au moins 0,95 et réflexe d'hiver chez au moins
   90 % des génotypes, dans les séries sans extinction ou presque.

## Résultats (séries de 20 h 16 à 20 h 25 ; analyse jusqu'à 20 h 29)

C01 a convergé à 40 ans, C03 à 75 ans. Seconde moitié des années, régime saisons :

| | G0 (c = 0) | C01 (c = 0,01) | C03 (c = 0,03) |
|---|---|---|---|
| extinctions avec l'hiver | 0 / 24 | 0 / 24 | **1 / 24** (population 19, année 20) |
| effectif de fin d'été / de fin d'hiver | 1038 / 726 | 1006 / 604 | 970 / 466 |
| perte d'hiver | 0,30 | 0,40 | **0,52** |
| hibernants (simulation) | 0,977 | 0,978 | 0,974 |
| réflexe d'hiver, génotype / fantôme | 0,96 / 0,25 | 0,88 / 0,26 | 0,94 / 0,16 |
| somme des \|w\|, génotype − fantôme (avec l'hiver) | +0,5 (n.s.) | −0,3 (p = 0,59) | **−5,3** (p < 0,0001) |
| la même, sans saisons | +0,4 (n.s.) | −0,7 (p = 0,002) | −2,6 (p < 0,0001) |
| avancer l'hiver | 7,1 % | 8,2 % | 8,5 % |
| nœuds du cerveau allumés l'hiver | 1,17 | 1,03 | 0,99 |
| même état de cerveau de l'été à l'hiver (hibernants du protocole) | 92 % | 85 % | 94 % |

**Ce qui est élagué** (populations finales, |w| des arcs qui partent de chaque nœud, génotype
− fantôme, test des signes sur les populations) :

| | arcs de e | arcs de h | arcs d'un nœud du cerveau |
|---|---|---|---|
| C03, avec l'hiver | −0,37 (p = 0,08) | **−3,50** (p < 0,0001) | −1,02 (p < 0,0001) |
| C03, sans saisons | +0,04 (n.s.) | −0,07 (n.s.) | −1,14 (p < 0,0001) |
| C01, avec l'hiver | +0,20 (n.s.) | −0,52 (p = 0,04) | −0,18 (n.s.) |

À C03, avec l'hiver, les arcs de h vers le cerveau et vers les virages tombent à |w| 0,3 à 0,5
(fantôme 1,1 à 1,4) ; les deux arcs réflexes h → ingérer et h → avancer restent (|w| 1,3,
négatifs à 95 %). h n'agit plus que sur les moteurs, par le réflexe ; le cerveau ne le lit
presque plus. Sans saisons, h est éteint (écouté à 3 % des pas) : ses arcs ne coûtent rien et
ne sont pas élagués. Les arcs de e, presque toujours éteint, ne le sont pas non plus.

**Plateau d'été** (C03, 4 populations, deux étés après la 70e année) : la population repart de
340 à 500 agents et retrouve 99 % de son plateau aux pas 52 à 54 : l'été de 60 pas suffit
encore.

Hypothèses :
1. Viabilité : **confirmée** à 0,01 (0 extinction) ; à 0,03, la prédiction (au moins 2
   extinctions) est **réfutée** : 1 seule.
2. Élagage : **réfutée à 0,01** (−0,3, n.s. ; à 32 × 32 sans réflexes, −2,2) ; **confirmée à
   0,03** (−5,3 avec l'hiver, −2,6 sans saisons).
3. Le coût élague ce qui sert souvent : **confirmée** (arcs de h −3,5 avec l'hiver, rien sans
   saisons où h est éteint ; arcs de e −0,4, n.s.).
4. La conduite d'hiver reste : **confirmée** à 0,03 (hibernants 0,97, réflexe 0,94) ; à 0,01,
   le réflexe tombe à 0,88 (sous 0,9 ; intervalle 0,77 à 0,98), l'hibernation reste (0,98).

**Choix par la règle écrite avant** : c = 0,03 (1 extinction sur 24) entre dans le modèle,
valeur par défaut de `Monde.connexion`. Les sorties de G0 sont renommées
`modele_ete60_hiver30_rampe1_connexion0_45ans` ; la nouvelle référence est C03
(`modele_ete60_hiver30_rampe1_75ans`, rejouée par la page : effectif final 511, identique).

**Lecture** : avec un coût des connexions, le prix de l'hiver monte (perte 0,52 au lieu de
0,30 : un agent actif paie aussi ses arcs), et la sélection rend le réseau plus clairsemé là où
il sert. La perception de la saison devient un pur réflexe : h coupe ingérer et avancer, sans
passer par le cerveau. C'est une décomposition au sens large (h ne lit rien et agit sur les
moteurs), mais pas une partie de contrôle dans le cerveau.
