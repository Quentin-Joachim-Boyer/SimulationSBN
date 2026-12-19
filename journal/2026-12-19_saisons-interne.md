# Saisons cachées dans la configuration actuelle

Écrit avant de lancer l'expérience ; « Résultat » est rempli après.

## Pourquoi

Quentin (19 décembre) demande où en sont les saisons. Trois essais, tous négatifs
(résultats 10, 11, 15) : la saison est ignorée, les agents bougent même plus en hiver, aucune
partie contrôle n'est favorisée. Aucun essai n'a été fait dans la configuration actuelle,
qui apporte une forme de mémoire nouvelle : le capteur, nœud du cerveau, peut s'entretenir
lui-même ou être allumé par c1 et c2 sans stimulus. Quentin : « essayons ».

## Protocole

Agent du résultat 19 : capteur dans le cerveau (s, c1, c2), cinq moteurs, k = 3, poids dans
[−2, 2], mutation par poids (les deux copies, 1/96 par poids), division à 40, 300 génotypes
uniformes. Monde de référence avec saisons : été 80 pas, hiver 20 pas (comme aux résultats
11 et 15), sans nourriture en hiver ; l'agent ne perçoit pas la saison.

Régimes : **saisons**, **sans saisons** (le témoin du résultat 19, nouvelles graines),
**neutre à saisons**. 24 populations, 200 années (20 000 pas), graine 0. Une valeur par
année (été puis hiver : aucune fenêtre ne tombe dans une seule saison). Comparaisons à
génération égale (G*/2 à G*, G* la plus petite génération finale des 72 populations) et à
pas égal (seconde moitié). Tests par permutation, saisons contre sans saisons et contre
neutre, non corrigés.

Mesures : effectif en fin d'été et d'hiver, perte hivernale, économie d'hiver
(P(manger, été) − P(manger, hiver)), déplacement hiver − été, dépendance au stimulus,
persistance, imagination, génération, mutations par génération, structure du cerveau.

Contrôle démographique (2 populations par régime, 20 années) : aucune extinction.

## Hypothèses (Claude)

1. **Contrôle.** Aucune extinction ; le neutre est à la loi uniforme et porte 0,25 mutation
   par génération.
2. **L'hiver compte.** Perte hivernale d'au moins 30 % dans le régime saisons (seuil des
   résultats 11 et 15).
3. **La saison reste ignorée** (quatrième résultat négatif attendu) : économie d'hiver de
   moins de 10 points. Réfutation : 10 points ou plus, et plus que dans le neutre.
4. **Déplacement.** Les agents ne bougent pas moins en hiver qu'en été (écart ≥ −10
   points). Réfutation : écart inférieur à −10 points.
5. **Structure.** Aucune partie contrôle ni PTBN enrichie, ni contre sans saisons ni contre
   le neutre (à génération égale). Réfutation : un enrichissement à p < 0,01 contre les deux.
6. **Imagination.** Pas de différence entre saisons et sans saisons (p ≥ 0,01). La mémoire
   du capteur serait utile en hiver ; si elle était sélectionnée pour cela, l'imagination
   ou l'entretien du capteur augmenteraient dans le régime saisons.

## Résultat

(à compléter après l'exécution)
