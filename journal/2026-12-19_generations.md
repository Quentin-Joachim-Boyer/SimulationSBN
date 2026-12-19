# Compter en générations plutôt qu'en pas

Écrit avant de lancer l'expérience ; « Résultat » est rempli après.

## Pourquoi

Quentin (19 décembre) propose d'explorer la piste de compter le temps en générations.
Deux raisons de le faire :

- **Comparer à temps évolutif égal.** Le témoin et le neutre ne se renouvellent pas au
  même rythme : au résultat 17, il naît 1,73 agent par pas pour 180 agents dans le témoin
  (environ 1 % par agent et par pas), 2,01 pour 400 dans le neutre (0,5 %). À 20 000 pas,
  le neutre aurait donc eu deux fois moins de générations, et deux fois moins de mutations
  le long de chaque lignée. Comparer « à 20 000 pas », c'est comparer à des durées
  d'évolution différentes.
- **Parler de vitesse dans la bonne unité.** Pour accélérer l'évolution (en vue du témoin
  positif), ce qui compte est le nombre de générations par seconde de calcul, pas le
  nombre de pas.

## Code

`Vie.generation` : nombre de divisions de la lignée depuis le départ. Une division est une
fission : le parent et l'enfant passent tous deux à la génération suivante. Un agent qui
se divise au rythme b (divisions par pas) avance donc de b générations par pas.
`Vie.mutations` : nombre de mutations portées par la lignée (seul l'enfant peut muter).
Aucun nombre aléatoire n'est tiré en plus. Tests : `tests/test_generations.py`.

## Protocole

Relance à l'identique du témoin et du neutre du résultat 17 (capteur dans le cerveau, mêmes
graines, 24 populations par régime, 20 000 pas, fenêtres de 100 pas), avec en plus la
génération moyenne et le nombre moyen de mutations de la population à chaque fenêtre.
**Contrôle** : les effectifs de chaque fenêtre doivent être identiques à ceux du
résultat 17 ; sinon les compteurs ont changé la simulation.

**Comparaison à génération égale** (règle fixée ici) : G* est la plus petite génération
moyenne atteinte en fin de simulation parmi les 48 populations. Pour chaque population, la
valeur d'une mesure est la moyenne des fenêtres dont la génération moyenne est comprise
entre G*/2 et G* (l'équivalent, en générations, de « la seconde moitié »). Test par
permutation (20 000, bilatéral, p < 0,01), témoin contre neutre, sur les mêmes mesures
qu'au résultat 17.

## Hypothèses (Claude)

1. **Rythme.** Le témoin fait environ deux fois plus de générations par pas que le neutre :
   de l'ordre de 190 contre 100 générations à 20 000 pas (naissances par agent et par
   pas). Réfutation : un rapport hors de [1,5 ; 2,5].
2. **Mutations par génération.** Dans le neutre, une lignée passe une fois sur deux par le
   côté « enfant » : environ mu / 2 = 0,25 mutation par génération. Dans le témoin, la
   sélection élimine plus souvent les enfants mutés que les parents intacts : moins de
   0,25 mutation par génération (sélection purifiante). Réfutation : un rapport
   mutations / génération du témoin égal ou supérieur à celui du neutre.
3. **Structure à génération égale.** Les conclusions du résultat 17 ne changent pas :
   aucune partie contrôle lue sur les poids enrichie (p ≥ 0,01), parties contrôle lues
   sur la dynamique plus rares que dans le neutre (p < 0,01), imagination indistincte.
   Réfutation : un de ces trois points change.

## Résultat

(à compléter après l'exécution)
