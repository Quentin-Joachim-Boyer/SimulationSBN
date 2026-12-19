# Hiver vide, perception en impulsion

Écrit avant l'exécution ; « Résultat » est rempli après.

## Pourquoi

Troisième étape du plan décidé avec Quentin après la discussion sur la perception
(journal 2026-12-19_perception-impulsion.md) : le monde de l'hiver vide, avec un stimulus
qui n'agit qu'au premier des trois pas internes. Question : l'impulsion, qui oblige le
réseau à retenir ce qu'il perçoit, permet-elle de reconnaître l'hiver autrement que par le
réflexe oscillant des résultats 21 et 22 (« après un gain, manger ; après un échec, manger
une fois sur deux »), par exemple en comptant les échecs ?

## Protocole

Le résultat 21 en ne changeant que la durée du forçage (`--impulsion`, d = 1) : été 80 pas,
hiver vide de 14 pas, division à 100, mutation par poids 1/96 (au taux ×4, l'usage du
stimulus n'apparaît pas : résultat 24), régimes saisons, sans saisons et neutre à saisons,
24 populations, 213 années de 94 pas (20 022 pas), **mêmes flux de nombres aléatoires**
(mêmes populations au départ). `experiments/saisons_interne/run.py --vide --hiver 14
--division 100 --impulsion`.

Le résultat 21 est relancé à l'identique pour ajouter la mesure « boucles » (contrôle :
mêmes effectifs que la version de décembre, comparés colonne par colonne).

Comparaison impulsion contre contrôle (`experiments/hiver_vide/compare_impulsion.py`), sur
les populations vivantes du régime saisons, à pas égal et à génération égale ; puis
l'analyse réflexe ou mémoire en hiver seulement (`memoire.py --impulsion`, même règle de
lecture). Visualisation : la première population vivante du régime saisons (choix fixé
d'avance, comme au résultat 21).

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction dans les régimes sans saisons et neutre ; neutre à la loi
   uniforme ; résultat 21 relancé identique.
2. **Viabilité.** Au moins autant d'extinctions qu'en contrôle (10 sur 24) : le réflexe qui
   sauve les populations dépend du dernier stimulus, que l'impulsion rend plus difficile à
   lire (dépendance trois fois plus faible au résultat 23). Peu confiant.
3. **Économie d'hiver plus faible qu'en contrôle** à pas égal (20 points au résultat 21) :
   moins de 20 points et p < 0,01 contre le contrôle. Moyennement confiant.
4. **Comptage.** En hiver seulement, « compte » pour au moins la moitié des populations qui
   économisent (3 sur 10 en contrôle au pas 20 022). Peu confiant.
5. **Boucles positives plus fréquentes qu'en contrôle** (p < 0,01), comme au résultat 23
   (39 contre 24 %). Moyennement confiant.
6. **Structure.** Pas de prédiction de sens ; je rapporte les différences.

## Résultat

(à compléter après l'exécution)
