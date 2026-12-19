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

## Résultat (résultat 25)

Exécution : 3 minutes par règle. **Résultat 21 relancé identique** (effectifs et PTBN, toutes
années, toutes populations).

**Extinctions : 10 sur 24 dans les deux règles** (pas les mêmes populations : en impulsion
1, 2, 6, 9, 10, 11, 14, 17, 21, 22 ; en contrôle 0, 2, 3, 6, 9, 10, 18, 19, 21, 23) ; aucune
ailleurs.

Impulsion contre contrôle, 14 populations vivantes de chaque côté (`compare_impulsion.py`) :

| mesure | génération égale [21 ; 43] : contrôle / impulsion | p | pas égal (2e moitié) | p |
|---|---|---|---|---|
| effectif en hiver | 39 / 23 | 0,042 | 50 / 30 | 0,025 |
| économie d'hiver (points) | 20,9 / **34,0** | 0,026 | 23,0 / **36,0** | 0,022 |
| bouger, hiver − été (points) | −14,1 / **−25,2** | 0,080 | −12,8 / **−24,2** | 0,049 |
| manger en été (%) | 96,1 / 92,5 | 0,0045 | 95,3 / 92,1 | 0,0080 |
| manger en hiver (%) | 75,3 / 58,5 | 0,018 | 72,4 / 56,1 | 0,015 |
| dépendance au stimulus (points) | −17 / −32 | 0,046 | −14 / −31 | 0,014 |
| boucles positives (%) | 37 / 22 | 0,15 | 39 / 22 | 0,092 |
| PTBN (%) | 13,0 / 11,8 | 0,89 | 14,1 / 10,8 | 0,77 |

Contre son neutre (script du run, pas égal) : économie d'hiver 33,6 contre 2,7 points,
bouger hiver − été −25,4 contre −5,8 (p < 0,0001) ; boucles 22,8 contre 40,6 %
(p = 0,0015) ; aucune mesure de structure ne diffère.

**Le rythme, pas à pas** (`rythme.py`, analyse décidée après coup, 4 000 derniers pas) :
part des agents qui mangent selon le nombre exact de pas depuis le dernier stimulus à 1,
en hiver :

| pop. | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | … |
|---|---|---|---|---|---|---|---|---|---|---|
| 18 | 100 | 3 | 99 | 1 | 99 | 3 | 99 | 1 | 99 | … |
| 4 | 100 | 20 | 98 | 18 | 98 | 18 | 98 | 18 | 98 | … |
| 0 | 100 | 31 | 75 | 31 | 75 | 31 | 75 | 31 | 74 | … |

Après le dernier stimulus, les agents mangent **un pas sur deux, aux pas pairs** : un
rythme de période 2 calé sur le dernier repas, le même en été et en hiver.

L'analyse fixée d'avance (`memoire.py --impulsion`, en hiver seulement) lit « compte » pour
11 des 13 populations qui économisent. **Cette lecture est un artefact** : la classe
« 1 à 2 » contient un pas pair et un impair (environ 50 %), « 3 à 5 » un pair et deux
impairs (environ 35 %), « 6 à 10 » trois pairs et deux impairs (environ 60 %) ; la parité
des classes fabrique la baisse. Le même artefact explique les « compte » et « monte » du
résultat 22 (courbes 53, 36, 61, 36 %). La règle de lecture était mal conçue (erreur de
Claude) ; la bonne mesure est la part qui mange pas par pas.

Hypothèses :
1. **Contrôle : confirmée.**
2. **Au moins autant d'extinctions : confirmée** (10 sur 24, comme en contrôle).
3. **Économie d'hiver plus faible qu'en contrôle : réfutée**, plutôt l'inverse (36 contre
   23 points, p = 0,022, sous le seuil).
4. **Comptage : réfuté sur le fond** (rythme de période 2, pas de comptage ; la lecture
   « compte » de la règle est un artefact de parité).
5. **Plus de boucles positives qu'en contrôle : réfutée** (22 contre 39 %, p = 0,09 ; contre
   son neutre, l'impulsion les appauvrit, p = 0,0015).
6. **Structure** : aucune différence au seuil de 0,01, ni contre le contrôle, ni contre le
   neutre (sauf les boucles).

Lecture : en impulsion, la même stratégie que les résultats 21 et 22 (manger un pas sur deux
après un échec), mais plus nette (le rythme pair est presque parfait dans plusieurs
populations) et accompagnée d'**un déplacement réduit en hiver** (−25 points, contre −6 au
neutre), ce que le contrôle n'avait jamais montré, même à 100 000 pas. Le prix : des
populations plus petites (30 contre 50 agents). Toujours pas de comptage : avec 2 nœuds
libres et un rythme qui suffit, rien ne pousse à compter.

Visualisation : la page de travail rejoue la population 0, la première qui survit
(effectif final vérifié : 67) ; l'arbre montre un ancêtre commun né au pas 6 074.
