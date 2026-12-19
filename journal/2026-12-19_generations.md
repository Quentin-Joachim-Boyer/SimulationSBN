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

Exécuté le 19 décembre (`experiments/generations/run.py`, 3 minutes). **Contrôle tenu** :
les effectifs des 48 populations sont identiques à ceux du résultat 17, fenêtre par
fenêtre ; les compteurs n'ont rien changé à la simulation. Figure :
`experiments/generations/out/generations.png`.

| | témoin | neutre |
|---|---|---|
| génération moyenne à 20 000 pas | 334 ± 34 (213 à 383) | 202 ± 6 (189 à 213) |
| mutations par génération (à la fin) | 0,145 ± 0,027 | 0,253 ± 0,015 |
| pas correspondant aux générations 95 à 189 | 5 800 à 11 500 | 9 500 à 18 800 |

1. **Rythme : tenue pour le rapport, fausse pour les valeurs.** Le témoin fait 1,66 fois
   plus de générations par pas que le neutre (dans [1,5 ; 2,5]). Mais j'avais prédit 190 et
   100 générations, et il y en a 334 et 202 : mon calcul oubliait qu'une division fait
   passer **deux** agents à la génération suivante (le parent et l'enfant), si bien que la
   génération moyenne de la population avance de 2 × (naissances par agent et par pas).
   Corrigé : 2 × 0,005 × 20 000 = 200 pour le neutre (202 observées) ; environ 380 pour le
   témoin (334 observées, le départ étant plus lent).
2. **Sélection purifiante : tenue.** Le neutre porte 0,253 mutation par génération, la
   valeur attendue sans sélection (mu / 2 = 0,25). Le témoin n'en porte que 0,145
   (p < 0,0001) : le long des lignées qui survivent, plus de 40 % des mutations ont été
   éliminées. La sélection est donc forte, et la mutation de 0,5 en grande partie filtrée.
3. **Structure à génération égale : en partie réfutée.** Comparés aux mêmes générations (95
   à 189) :
   - aucune partie contrôle n'est enrichie, mais la PC de 1 nœud lue sur les poids devient
     **plus rare** que dans le neutre (4,9 % contre 11,3 %, p = 0,0006 ; elle ne différait
     pas à pas égal, p = 0,27) ;
   - les PC lues sur la dynamique restent plus rares (31 % contre 58 % et 17 % contre 35 %,
     p < 0,0001) ;
   - l'imagination devient **plus fréquente** que dans le neutre (81 % contre 64 %,
     p = 0,0034 ; indistincte à pas égal, p = 0,49).

   La raison est visible sur la figure : dans le témoin, l'imagination reste vers 85 %
   jusqu'à la génération 170 environ, puis redescend au niveau du neutre vers la
   génération 250. La comparaison à pas égal (seconde moitié, générations 170 à 334 pour le
   témoin) attrapait la descente ; la comparaison à génération égale attrape le plateau.
   Les deux sont exactes ; ce qu'elles montrent ensemble, c'est que rien n'est stationnaire
   et que la conclusion dépend de la fenêtre.

**Comportement en générations.** La dépendance au stimulus atteint environ 50 points vers
la génération 100 (pas 6 000 dans le témoin) et reste vers 55 ensuite.

## Ce qu'on en tire pour la suite

- **Compter en générations change des conclusions.** Comparer à pas égal donne au témoin
  1,7 fois plus de temps d'évolution que le neutre. À génération égale, l'appauvrissement en
  parties contrôle est plus net, et l'imagination apparaît transitoirement favorisée.
- **Proposition de protocole** : fixer la durée de chaque régime en générations (la
  génération moyenne de la population) plutôt qu'en pas, et comparer les régimes à
  génération égale.
- **Coût** : c'est le neutre qui coûte le plus cher par génération (400 agents qui se
  renouvellent deux fois moins vite : environ 3,6 fois plus de pas-agents par génération
  que le témoin).
- **Pour le témoin positif** : le comportement se met en place en une centaine de
  générations ; on peut s'en servir comme repère de durée.

## Limites

Une graine ; la génération moyenne mélange des lignées de rythmes différents ; au-delà de la
génération 200, les courbes du témoin reposent sur moins de populations ; la règle de G* a
été fixée avant, mais le choix entre « génération égale » et « pas égal » change deux
conclusions, ce qui invite à la prudence sur les deux ; tests non corrigés.
