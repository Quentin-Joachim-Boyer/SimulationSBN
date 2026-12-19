# Hivers progressifs : 5 pas la première année, +5 par an jusqu'à 25 (été 300)

Écrit avant l'exécution ; « Résultat » est rempli après.

## Pourquoi

Aux résultats 31 à 33, le premier hiver de 25 pas tue environ 90 % des agents, que le
premier été dure 300 ou 1 000 pas : l'été sélectionne des agents qui mangent et bougent sans
arrêt, le pire comportement l'hiver, et le premier hiver est un filtre que l'été ne prépare
pas. Décision de Quentin : essayer des hivers qui commencent courts et s'allongent, pour que
la sélection construise un comportement d'hiver avant que l'hiver devienne mortel.

## Règle

`Monde(hiver_rampe=5)` : l'hiver de l'année k (k = 0, 1, …) dure min(25, 5 (k + 1)) pas :
5, 10, 15, 20, puis 25 à partir de la cinquième année. L'été dure toujours 300 pas. Le
régime neutre à saisons suit le même calendrier ; le régime sans saisons n'est pas touché.
Test : calendrier vérifié pas à pas.

## Protocole

Le résultat 31 (été 300, hiver vide 25, apport 800, coûts de 1, limite 5, division à 100,
impulsion, mutation 1/96, mêmes populations au départ, 24 populations, trois régimes, 62
années), avec les hivers progressifs (62 années, soit 20 100 pas).
`run.py --vide --ete 300 --hiver 25 --division 100 --impulsion --apport 800 --rampe 5`.
Comparaison avec le résultat 31 (`compare_rampe.py`) : extinctions et leur date, perte à
chacun des cinq premiers hivers, cycle établi (seconde moitié des années), diversité,
comportement, structure ; rythme pas à pas avec les lectures fixées d'avance.

Visualisation (choix fixé d'avance) : la première population vivante ; scènes calées sur
l'hiver : départ, premier hiver de 25 pas (hiver 5), un hiver vers le pas 2 000 après lui,
dernier hiver.

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction dans les régimes sans saisons et neutre.
2. **Moins d'extinctions** qu'au résultat 31 : au plus 5 sur 24 (10 au résultat 31).
3. **Premier hiver de 25 pas moins meurtrier** : perte à l'hiver 5 d'au plus 75 % (sur les
   populations encore vivantes à ce moment), contre 90 % au premier hiver du résultat 31.
4. **Cycle établi inchangé** : effectif de fin d'été et perte d'hiver sans différence nette
   avec le résultat 31 (p ≥ 0,01).
5. **Pas de comptage** (« compte » ou « compte tard » dans moins d'un quart des populations
   vivantes).
6. **Structure.** Pas de prédiction de sens.

## Résultat

Exécution : 19 décembre, environ 6 minutes (`compare_rampe.py`, `rythme.py --rampe 5`).

**Correction (19 décembre, 22 h 15, pendant le résultat 35).** Le tableau des hivers courts
avait été calculé à la main sur les fractions brutes du fichier, affichées au dixième près :
une économie de 0,03 s'affichait « 0,0 », lue « 0 point ». Valeurs exactes, recalculées par
`compare_rampe_lente.py` : économie d'hiver de 3 à 5 points (et non nulle), part de repas
en hiver de 93 à 97 % (et non 90 à 100 %). Les extinctions ont lieu pendant l'été qui suit
les hivers 5, 6, 7 et 29, qui laissaient 8, 2, 2 et 2 agents. Enfin, un test par population
fait au résultat 35 montre que la rampe réduit un peu, mais nettement, la perte du premier
hiver de 25 pas (86 % contre 91 %, p = 0,0008). Le texte ci-dessous est corrigé.

**Extinctions** : 4 sur 24 avec les hivers progressifs, contre 10 sur 24 au résultat 31.
L'écart n'est pas net (test exact de Fisher, p = 0,11). Les quatre extinctions ont lieu aux
pendant l'été qui suit les hivers 5, 6, 7 (les trois premiers hivers de 25 pas) et 29, qui
laissaient 8, 2, 2 et 2 agents. Aucune après les hivers courts. Témoins : 0 sur 24 sans saisons, 0 sur 24 dans le régime neutre à saisons.

**Hivers courts** (moyenne sur les 24 populations) :

| année | hiver | fin d'été | fin d'hiver | perte | économie d'hiver | manger en hiver |
|---|---|---|---|---|---|---|
| 1 | 5 pas | 118 | 108 | 8 % | −21 points (*) | 97 % |
| 2 | 10 pas | 140 | 108 | 23 % | 3 | 95 % |
| 3 | 15 pas | 170 | 91 | 46 % | 4 | 95 % |
| 4 | 20 pas | 183 | 50 | 73 % | 4 | 94 % |
| 5 | 25 pas | 168 | 24 | **86 %** | 5 | 93 % |

(*) La première année, l'été compte les premiers pas, où des agents encore aléatoires mangent
peu : l'économie y est négative dans toutes les expériences (−20 au résultat 31).

Au résultat 31, le premier hiver (25 pas) part de 118 agents et en laisse 10 (perte de 91 %).
Les hivers de 5 à 15 pas sélectionnent très peu : les agents y mangent presque à chaque pas
(économie de 3 à 4 points, contre 10 à 17 aux mêmes années du résultat 31 ; bouger hiver −
été entre −0,8 et −0,1 point).

**En alignant les hivers de 25 pas** (le n-ième hiver de 25 pas des deux expériences), la
perte est de 86, 75, 73, 74 % avec la rampe, contre 91, 77, 67, 68 % au résultat 31. La
rampe réduit un peu la perte du premier hiver de 25 pas (par population : 86 % contre 91 %,
p = 0,0008 ; test fait au résultat 35). Les pertes un peu plus
fortes ensuite tiennent sans doute à ce que le résultat 31 a déjà perdu ses populations les
plus fragiles.

**Cycle établi** (pas égal, seconde moitié ; aucune différence avec le résultat 31,
p ≥ 0,46) :

| mesure | hivers de 25 (résultat 31) | progressifs |
|---|---|---|
| fin d'été (part de la limite) | 291 (93 %) | 298 (95 %) |
| fin d'hiver | 95 | 99 |
| perte d'hiver | 67 % | 67 % |
| diversité | 0,60 | 0,59 |
| économie d'hiver (points) | 18,8 | 20,3 |
| bouger, hiver − été (points) | −7,9 | −7,4 |
| PTBN, PSBN, boucles | | aucune différence (p ≥ 0,54) |

**Rythme pas à pas en hiver** (20 populations vivantes) :
- période 2 nette dans 7 (8, 9, 10, 13, 16, 18, 23 ; amplitude de 41 à 86 points) ;
- période 4 dans 3 (0, 12, 19) ;
- période 5 dans 3 (3, 7, 20). Dans la population 7, l'agent mange deux pas, puis s'arrête
  trois pas, en boucle (99, 98, 12, 9, 10, 98, 99…). Le résultat 31 avait des motifs sur
  quatre pas, mais pas de période 5 ;
- part à peu près constante, autour de 55 %, dans 3 (5, 6, 14) ;
- presque sans arrêt dans 4 (1, 4, 17, 22).

« Compte » : **0 sur 20**. « Compte tard » : **2 sur 20** (9 et 16 : pas pairs à 99 %, pas
impairs qui baissent lentement de 61 à 9 %, comme la population 23 du résultat 31 ; c'est
une baisse lente, pas un compteur).

**Hypothèses** :
1. **Contrôle : confirmée.**
2. **Au plus 5 extinctions : confirmée** (4), mais l'écart avec le résultat 31 n'est pas net
   (p = 0,11).
3. **Perte d'au plus 75 % à l'hiver 5 : réfutée** (86 %).
4. **Cycle établi inchangé : confirmée.**
5. **Pas de comptage : confirmée.**
6. **Structure** : rien.

**Lecture** : les hivers courts coûtent trop peu pour sélectionner beaucoup (3 à 4 points
d'économie ; comme au résultat 28 : quand l'hiver est bon marché, manger sans arrêt gagne). La sélection d'hiver ne
commence que vers 20 pas, quand l'hiver tue déjà les trois quarts des agents. La rampe ne
prépare donc presque pas l'hiver. Elle donne surtout quatre étés de plus pour grandir : le premier
hiver de 25 pas part de 168 agents au lieu de 118 et en laisse 24 en moyenne au lieu de 10.
C'est sans doute pour cela qu'il y a moins d'extinctions (écart non net). Le filtre reste
presque aussi dur (86 % de pertes contre 91 %), et le cycle établi ne garde aucune trace de la rampe.
