# 2026-12-23 — Un seuil de division plus bas

Branche `division` (depuis `monde-conserve`). Écrit à 21 h 16, avant la calibration et la série.

## Proposition de Quentin (21 h 14)

« Abaisser le seuil de division n'est pas inintéressant. » Dans E0 (résultat 65), le
renouvellement est lent : 0,09 division par agent et par an, 24 générations en 60 ans.

## Ce qui change

Le seuil passe de 100 à **50** (énergie de départ et énergie d'une fille : 25). Un agent doit
gagner deux fois moins pour se diviser, mais il a deux fois moins de réserve. L'énergie totale
étant fixe, un agent portant en moyenne deux fois moins d'énergie, l'effectif monterait ; on
**recalibre l'énergie totale** pour garder la même densité (un agent pour quatre cases). Le
reste du monde est celui de E0. Option `run.py --division` (le temps de l'essai).

Essai de cadrage (2 populations, 20 ans, énergie 12 000) : 291 agents en fin d'été, 0,23
division par agent et par an, 54 % de l'énergie sur les cases.

## Calibration (règle écrite avant)

8 populations par régime, 40 ans ; énergies totales 10 000, 11 000 et 12 000 ; on prend la plus
petite qui donne en moyenne au moins 250 agents en fin d'été (années 20 à 39), sans
extinction.

## Série D50 (écrite avant)

Le monde de E0 avec le seuil 50 et l'énergie calibrée ; 24 populations par régime, `--arret`.
Comparée à E0.

Hypothèses :
1. **Renouvellement** : au moins deux fois plus de divisions par agent et par an que E0 (0,09),
   et plus de générations à la fin.
2. **Viabilité** : au plus 1 extinction sur 24.
3. **Conduite saisonnière plus nette** (prédiction incertaine) : avec deux fois moins de
   réserve, l'hiver à dépenses doublées pèse plus ; avancer l'été − avancer l'hiver plus grand
   que dans E0 (6,5 points), p < 0,05.
4. **h** : pas d'avis tranché ; on regarde si l'arc h → avancer devient plus souvent négatif que
   chez le fantôme.

## Calibration (21 h 15)

| énergie totale | fin d'été (saisons) | sans saisons | divisions par agent et par an | énergie sur les cases | avancer été / hiver |
|---|---|---|---|---|---|
| 10 000 | 223 | 251 | 0,22 | 58 % | 42 / 27 % |
| **11 000** | **258** | 289 | 0,21 | 54 % | 40 / 22 % |
| 12 000 | 296 | 323 | 0,23 | 54 % | 36 / 28 % |

Aucune extinction. Par la règle : **11 000**.

## Résultats de D50 (série de 21 h 15 à 21 h 17)

D50 a convergé à 90 ans (E0 : 60). Seconde moitié des années :

| | D50 saisons | D50 sans saisons | E0 saisons | D50 contre E0 |
|---|---|---|---|---|
| extinctions | 0 / 24 | 0 / 24 | 0 / 24 | |
| effectif de fin d'été / de fin d'hiver | 264 / 239 | 295 / 294 | 276 / 260 | |
| divisions par agent et par an | **0,153** | 0,102 | 0,091 | ×1,7 |
| générations à la fin | 43 (90 ans) | 35 | 24 (60 ans) | |
| énergie posée sur les cases | 52 % | 28 % | 34 % | |
| avancer, été / hiver | 34,9 / **20,8 %** | 32,3 / 36,0 % | 36,6 / 30,0 % | hiver : p = 0,017 |
| avancer été − hiver, par population | **+14,1 points** | −3,7 | +6,5 | p = 0,047 |
| populations à plus de 10 points | 11 sur 24 | | 9 sur 24 | |
| arc h → avancer négatif, génotype / fantôme | **0,69 / 0,46** (p = 0,018) | 0,39 / 0,37 | 0,42 / 0,41 | |
| h écouté l'été | 32 % | 10 % (p = 0,005) | 19 % | p = 0,10 |
| somme des \|w\|, génotype − fantôme | −1,4 (p = 0,05) | −1,7 (p = 0,02) | −2,2 | |

Écart d'avancer entre saisons et sans saisons dans D50 : p < 0,0001. Par population (points) :
de −3,6 à +42,8 ; 11 populations au-dessus de 10, les autres vers 0.

Hypothèses :
1. Renouvellement au moins doublé : **réfutée de peu** (×1,7 : 0,153 contre 0,091) ; plus de
   générations, oui (43 contre 24, mais sur 90 ans au lieu de 60).
2. Viabilité : **confirmée** (0 extinction).
3. Conduite saisonnière plus nette : **confirmée** (14,1 points contre 6,5, p = 0,047).
4. h : l'arc h → avancer devient plus souvent négatif que chez le fantôme (0,69 contre 0,46,
   p = 0,018) et h est plus écouté l'été qu'en l'absence de saisons (32 contre 10 %,
   p = 0,005) : **h commence à servir**, par le réflexe, dans une partie des populations.

**Lecture** : avec deux fois moins de réserve, l'hiver pèse davantage, et la conduite
saisonnière double ; le réflexe de h réapparaît en partie. La série a mis plus d'années à
converger (90 contre 60) malgré plus de divisions. Les populations restent partagées en deux
groupes (celles qui changent de conduite l'hiver, celles qui ne changent pas), comme dans E0.
