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

Exécuté le 19 décembre (`experiments/saisons_interne/run.py`, 4 min 30 ; aucune
extinction). Figure : `experiments/saisons_interne/out/saisons_interne.png`. G* = 282 :
comparaison à génération égale sur les générations 141 à 282.

| mesure (génération égale) | saisons | sans saisons | neutre à saisons | p (contre sans saisons / contre neutre) |
|---|---|---|---|---|
| génération moyenne à 20 000 pas | 420 | 330 | 362 | |
| perte hivernale (%) | 28,0 ± 6,4 | 0,1 | 64,4 | < 0,0001 / < 0,0001 |
| économie d'hiver (points) | 0,65 ± 0,63 | — | 7,5 ± 3,4 | — / < 0,0001 |
| déplacement hiver − été (points) | +5,8 ± 3,1 | — | −15,8 ± 4,2 | — / < 0,0001 |
| dépendance au stimulus (points) | 45 ± 28 | 55 ± 16 | −28 | 0,17 / < 0,0001 |
| imagination (%) | 70 ± 33 | 71 ± 28 | 65 ± 12 | 0,88 / 0,55 |
| PTBN (%) | 13,0 ± 20,8 | 9,5 ± 12,0 | 10,6 ± 5,2 | 0,50 / 0,61 |
| PC de 1 nœud, poids (%) | 10,3 ± 17,1 | 6,1 ± 7,9 | 11,2 ± 4,4 | 0,30 / 0,81 |
| **PC de 2 nœuds, poids (%)** | **20,5 ± 20,9** | **6,0 ± 4,6** | 13,4 ± 7,5 | **0,0020** / 0,13 |
| PC de 1 nœud, dynamique (%) | 39 ± 24 | 33 ± 24 | 55 ± 12 | 0,40 / 0,0082 |

À pas égal (seconde moitié), mêmes conclusions, sauf la PC de 2 nœuds lue sur les poids :
15,0 % contre 6,1 % (p = 0,020) et 14,0 % au neutre (p = 0,81).

1. **Contrôle : tenu.** Aucune extinction ; neutre à 0,244 mutation par génération et
   près de la loi uniforme.
2. **L'hiver compte : à la limite, comme aux résultats 11 et 15.** Perte hivernale de 28 %
   (29 % à pas égal), juste sous le seuil de 30 %.
3. **La saison reste ignorée : tenue (quatrième résultat négatif).** Économie d'hiver de
   0,65 point : les agents tentent de manger 98 % du temps en hiver comme en été.
4. **Ils bougent plus en hiver : tenue** (+5,8 points ; neutre −15,8).
5. **Structure : tenue au sens strict, avec un signal à vérifier.** Aucun enrichissement
   contre les deux témoins à la fois. Mais la PC de 2 nœuds lue sur les poids est trois fois
   plus fréquente avec saisons que sans (20,5 % contre 6,0 %, p = 0,002) : les saisons
   empêchent l'appauvrissement observé sans saisons, sans dépasser le neutre (13,4 %,
   p = 0,13). Sur la figure, l'écart est transitoire : il monte entre les générations 150
   et 300 environ (vers 20 à 23 %), puis revient au niveau de la loi uniforme. Il repose
   sur quelques populations (58, 51, 41, 37 % pour les quatre plus fortes, la moitié sous
   5 %). Un seul test parmi une quarantaine : à confirmer par une deuxième graine avant
   d'en tirer quoi que ce soit.
6. **Imagination : tenue.** Aucune différence (p = 0,88).

**Lecture après coup des quatre populations où la PC de 2 nœuds est la plus fréquente**
(relancées à l'identique, agents de la fin) : le mécanisme n'est pas unique. Dans deux
populations, la partie opérative est le **capteur** : c1 et c2 ne le lisent plus, seuls les
moteurs le lisent, comme un réflexe (chez environ 60 % des agents). Dans les deux autres,
c'est un nœud interne, c1 ou c2, que personne ne lit.

**Autre constat** : les saisons accélèrent le renouvellement (420 générations contre 330
sans saisons) : l'hiver tue, l'été repeuple.

## Visualisation

Page de travail mise à jour avec la population 0 du régime saisons (effectif final vérifié :
119) et copie archivée ; la saison s'affiche à côté du pas, et les courbes de la page
oscillent avec les années.

## Limites

Une graine ; signal de la PC de 2 nœuds transitoire et porté par quelques populations ;
beaucoup de tests non corrigés ; la lecture des mécanismes porte sur quatre populations.
