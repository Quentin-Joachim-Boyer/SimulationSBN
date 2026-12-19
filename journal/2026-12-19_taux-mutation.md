# Taux de mutation ×2 et ×4, perception en impulsion

Écrit avant l'exécution ; « Résultat » est rempli après.

## Pourquoi

Demande de Quentin : essayer de monter un peu le taux de mutation. Le taux actuel (1/96 par
poids et par copie à chaque division, soit 0,25 mutation par génération le long d'une
lignée) avait été choisi pour garder le taux par génération de l'ancienne règle.

## Protocole

Le résultat 23 (perception en impulsion, témoin et neutre sans saisons, 24 populations,
20 000 pas, graine 0, mêmes populations au départ), en ne changeant que le taux : **×2
(1/48, 0,5 mutation par génération) et ×4 (1/24, 1 par génération)**. Deux valeurs pour voir
une tendance. `experiments/impulsion/run.py --taux 2` puis `--taux 4` ; comparaison des
trois taux par `experiments/impulsion/taux.py` (à pas égal et à génération égale ; témoin
×k contre témoin ×1, et écart témoin − neutre ×k contre ×1). La visualisation suivra la
population 0 du témoin au taux ×4 (choisi d'avance : le plus grand changement).

## Hypothèses (Claude)

1. **Contrôle.** Le neutre reste à la loi uniforme à tous les taux ; ses mutations par
   génération valent le taux attendu (0,5 et 1).
2. **Sélection purifiante.** Dans le témoin, les mutations par génération restent sous le
   taux attendu, dans la même proportion qu'à ×1 (environ 0,6 fois le taux).
3. **Viabilité et fardeau.** Aucune extinction ; l'effectif du témoin baisse un peu quand le
   taux monte (plus de descendants abîmés).
4. **Équilibre mutation-sélection.** Les écarts du témoin au neutre (dépendance au
   stimulus ; appauvrissement de la PSBN, des PC dynamiques et de la PC de 1 nœud lue sur
   les poids) **se réduisent** quand le taux monte, la mutation tirant vers la loi uniforme.
   Pour la dépendance au stimulus, je prédis une baisse à ×4 (p < 0,01 contre ×1 à
   génération égale).
5. **Vitesse.** À pas égal, plus de variation : la dépendance au stimulus monte plus vite au
   début (premiers 2 000 pas). Rapporté sur la figure, sans test.

## Résultat

(à compléter après l'exécution)
