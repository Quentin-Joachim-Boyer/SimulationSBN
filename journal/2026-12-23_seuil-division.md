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
