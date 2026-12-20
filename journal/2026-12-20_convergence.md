# 2026-12-20 — Vitesse de convergence, et ce qu'un cerveau de 3 nœuds peut faire en hiver

Branche `convergence` (depuis `perception-arcs`). Aucune nouvelle simulation : deux analyses
des sorties existantes et un calcul exact.

## Questions de Quentin (20 décembre, 10 h 18)

1. Peut-on donner une mesure de la vitesse de « convergence » de la simulation ?
2. Remarque : avec 3 nœuds, il n'est pas sûr qu'on puisse atteindre des comportements
   vraiment meilleurs que ceux observés (alternance manger / se déplacer quand ça va mal,
   bouger et manger quand ça va bien). Le capteur mesure une variation d'énergie : si
   l'agent arrête d'agir quand ça va mal, son énergie ne peut plus monter (même s'il en perd
   moins), donc le stimulus ne revient jamais ; il est bloqué.

## Protocole 1 : vitesse de convergence

Données : les séries par année (62 années, une valeur par population à la fin de chaque
hiver) de quatre simulations de la rampe lente : référence (3 nœuds, ancienne règle), arcs
de perception (résultat 40), 4 nœuds et 5 nœuds (résultat 39). Seules les populations
vivantes à la fin entrent dans les courbes (sinon la moyenne change de composition).

Mesures suivies : deux mesures calculées exactement sur les génotypes, qui ne dépendent pas
de la durée de l'hiver (`cycle_visible`, `mange_oscille`), et deux mesures de résultat
(`perte_hiver`, `economie_hiver`). Les mesures de résultat sont confondues avec la rampe
pendant les 5 premières années (l'hiver passe de 20 à 25 pas).

Pour chaque simulation, régime et mesure :

- **Temps de relaxation τ** : ajustement de m(t) = P + (A − P) exp(−t / τ) sur la moyenne des
  populations, t en années ; intervalle de confiance par bootstrap sur les populations
  (1 000 tirages). T90 = τ ln 10 (temps pour faire 90 % du chemin), converti en
  générations avec la génération moyenne des agents à cette année.
- **Contrôle sans modèle** : T50, première année où la moyenne lissée sur 3 ans franchit
  la moitié du chemin entre l'année 1 et le plateau (moyenne de la seconde moitié).
- **Convergence atteinte ?** Tendance résiduelle sur la seconde moitié (années 32 à 62) :
  par population, corrélation de Spearman entre l'année et la mesure ; proportion de
  populations à p < 0,05 dans chaque sens (2,5 % attendus par sens sans tendance).
- **Modèle nul** : le même calcul sur le régime neutre, qui part de la loi uniforme et
  devrait y rester (pas de relaxation).

## Protocole 2 : stratégies d'hiver réalisables à 3 nœuds

Calcul exact, sans hasard. Énumération de tous les cerveaux de 3 nœuds de la version de
référence (9 poids entiers dans [−2, 2], soit 5^9 = 1 953 125 cerveaux), k = 3. Pour chaque
cerveau, les attracteurs de la face « stimulus absent » (l'hiver vide, et l'été sur une
case vide) et la suite des états lus par les moteurs (un tous les 3 pas internes). Pour
chaque attracteur autre que l'état nul, la plus petite fraction de pas où « ingérer » peut
être allumé (moteur à seuil sans biais, 3 poids dans [−2, 2], soit 125 lectures possibles),
avec au moins un repas par période : sans repas, l'énergie ne monte jamais et le stimulus
ne revient pas (c'est l'argument de Quentin, et le piège de l'état nul). Les moteurs de
direction peuvent rester éteints. Coût minimal d'un pas d'hiver : 1 (entretien) + cette
fraction. Comparaison au coût observé (1 + `manger_hiver` + au moins `bouger_hiver`, seconde
moitié).

Ce calcul donne une condition nécessaire, pas suffisante : il ne dit pas si une stratégie
d'hiver plus économe serait meilleure dans le monde, puisque le même régime sert l'été
quand la case de l'agent est vide.

## Hypothèses (écrites avant tout calcul)

1. **Convergence rapide** : dans le régime saisons de la référence, `cycle_visible` et
   `mange_oscille` font 90 % du chemin en moins de 10 années (T90 < 10 ans, moins d'un
   sixième de la simulation) ; la seconde moitié est un plateau.
2. **Pas de tendance résiduelle** : pour chaque mesure, au plus 10 % des populations ont une
   tendance significative dans un sens sur la seconde moitié.
3. **Modèle nul** : dans le neutre, `cycle_visible` reste près de la loi (environ 25 %) du
   début à la fin.
4. **Taille du cerveau** : sans prédiction ferme (plus de poids mutent par génération, mais
   les cycles utiles sont peut-être plus rares) ; descriptif.
5. **Arcs de perception** : convergence du même ordre que la référence (τ à un facteur 2
   près).
6. **Stratégies d'hiver** : des attracteurs avec un repas par période de 4 pas ou plus
   existent à 3 nœuds et k = 3 ; le coût d'hiver minimal est nettement inférieur au coût
   observé. Une période de 3 pas est impossible (un cycle de L pas internes se voit avec la
   période L / pgcd(L, 3), et L ≤ 7).
7. **Rareté** : ces cerveaux sont rares dans la loi (moins de 1 %).

## Résultat

(à compléter après le calcul)
