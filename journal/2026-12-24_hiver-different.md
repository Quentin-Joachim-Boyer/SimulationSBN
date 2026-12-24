# 2026-12-24 — Un hiver plus différent de l'été

Branche `hiver-different` (depuis `mutation`). Écrit à 7 h 17, avant les séries.

## Proposition de Quentin (7 h 16)

Rendre l'hiver plus différent de l'été, en l'allongeant ou en augmentant le facteur de
dépense, pour que plus de populations trouvent la conduite X (vagabondes l'été, immobiles
l'hiver ; résultats 67 et 68 : 7 populations sur 48 à d = 0,5, énergie 11 000).

## Plan

Monde de la série de référence du résultat 68 (d = 0,5, énergie 11 000, seuil 50, taux ×1,
300 agents au départ, été de 60 pas, 100 ans, 48 populations par régime). Variantes :
- facteur d'hiver **3** et **4** (hiver de 30 pas) ;
- hiver de **45** et **60** pas (facteur 2) ;
- les deux : facteur **4** et hiver de **60** pas.
Base : facteur 2, hiver de 30 pas (7 populations X sur 48). Avec un hiver plus long, une année
compte plus de pas : à 100 ans, plus de générations.

Mesures (les mêmes qu'au résultat 68) : populations X (seconde moitié : avancer ≥ 80 % des pas
l'été, ≤ 20 % l'hiver), populations qui l'ont trouvée un jour et perdue, écart d'avancer été −
hiver (et sans saisons), perte d'hiver, extinctions, arc h → avancer (génotype contre
fantôme), divisions.

## Ce que j'attends

Rester l'hiver rapporte d'autant plus que l'hiver est cher ou long ; l'été ne change pas, donc
chercher l'été garde sa valeur. La différence entre les deux conduites grandit : X devrait être
plus souvent sélectionnée, et mieux gardée une fois trouvée. Mais un hiver cher tue plus
d'agents (les réserves sont petites avec le seuil 50) : le monde ne perd pas d'énergie, une
population ne peut s'éteindre que si tous ses agents meurent pendant un même hiver.

## Hypothèses

1. Plus de populations X qu'à la base (7 sur 48) à facteur 4 et à hiver de 60 pas, et plus
   encore avec les deux (test exact de Fisher contre la base, p < 0,05).
2. L'écart d'avancer été − hiver croît avec le facteur et avec la durée de l'hiver.
3. La perte d'hiver croît (base 0,12) ; au plus 2 extinctions sur 48 dans chaque série.
4. L'arc h → avancer est plus souvent négatif que chez le fantôme dans les variantes à
   facteur 4 (p < 0,01).
