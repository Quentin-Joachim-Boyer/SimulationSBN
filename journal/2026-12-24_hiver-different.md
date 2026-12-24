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

## Résultats (séries de 7 h 17 à 7 h 35 ; analyse jusqu'à 7 h 37)

`experiments/conserve/hiver.py` (résumé, tests, figure `out/hiver.png`). 48 populations par
régime ; sans saisons, aucune extinction nulle part. Régime saisons, seconde moitié,
populations vivantes :

| variante | extinctions | X (vivantes) | s'arrêtent l'hiver* | écart été − hiver | avancer été / hiver | perte d'hiver | h → avancer, génotype − fantôme | h écouté l'été | divisions / agent / an | générations |
|---|---|---|---|---|---|---|---|---|---|---|
| base (× 2, 30 pas) | 0 | 7 / 48 | 9 / 48 | +15,6 | 47 / 31 % | 0,12 | +0,09 (p = 0,12) | 19 % | 0,21 | 62 |
| **× 3, 30 pas** | **0** | 12 / 48 | **39 / 48** | **+49,8** | 58 / 8 % | 0,28 | **+0,30** (p < 0,0001) | 60 % | 0,46 | 113 |
| × 4, 30 pas | **19** | 15 / 29 | 25 / 29 | +64,7 | 70 / 5 % | 0,50 | +0,46 (p < 0,0001) | 76 % | 0,90 | 201 |
| × 2, 45 pas | 0 | 6 / 48 | 13 / 48 | +18,2 | 42 / 24 % | 0,13 | +0,08 (p = 0,11) | 26 % | 0,25 | 70 |
| × 2, 60 pas | 0 | 4 / 48 | 14 / 48 | +16,8 | 47 / 30 % | 0,16 | +0,20 (p = 0,002) | 22 % | 0,32 | 80 |
| × 4, 60 pas | **38** | 5 / 10 | 8 / 10 | +59,7 | 68 / 8 % | 0,59 | +0,35 (p = 0,006) | 69 % | 1,23 | 234 |

\* avancer ≤ 20 % des pas l'hiver et au moins 30 points de moins que l'été (mesure ajoutée
après coup, plus large que X, qui demande aussi d'avancer au moins 80 % l'été).

Contre la base : populations X à × 3 : p = 0,31 ; à × 4 : 15 sur 29 vivantes (p = 0,0007),
15 sur les 48 du départ (p = 0,09) ; écart d'avancer à × 3 et × 4 : p < 0,0001 ; à 45 et
60 pas : p = 0,71 et 0,85. À × 3, 16 populations ont été X un jour, 4 l'ont perdu (elles
s'arrêtent toujours l'hiver, mais avancent moins de 80 % l'été). La population 0 de × 3 est X
(avancer 97 % l'été, 4 % l'hiver, h écouté 99 %, réflexe chez 100 % des génotypes).

Hypothèses :
1. Plus de populations X à facteur 4 et à hiver de 60 pas, plus encore avec les deux :
   **confirmée pour le facteur** (sous réserve : à × 4, les comptes portent sur les
   survivantes), **réfutée pour la durée** (6 et 4 sur 48).
2. L'écart croît avec le facteur et avec la durée : **confirmée pour le facteur** (16, 50, 65
   points), **réfutée pour la durée** (16, 18, 17).
3. Perte en hausse, au plus 2 extinctions : la perte monte (0,12 à 0,59) ; **réfutée** pour
   les extinctions à × 4 (19 sur 48) et × 4 avec 60 pas (38 sur 48) ; tenue à × 3, 45 et 60 pas.
4. Arc h → avancer au-dessus du fantôme à × 4 : **confirmée** (+0,46), et déjà à × 3 (+0,30).

**Lecture** : c'est le **prix** d'un pas d'hiver qui compte, pas le nombre de pas d'hiver :
la conduite de chaque pas se règle sur ce que ce pas coûte, et un hiver plus long à × 2 ne rend
pas le mouvement d'hiver plus mauvais, il le répète. À × 3, presque toutes les populations
s'arrêtent l'hiver (39 sur 48, contre 9), le réflexe de h est sélectionné et h écouté 60 % des
pas d'été, le renouvellement double, sans extinction. À × 4, l'hiver tue : 19 populations sur
48 s'éteignent (38 avec 60 pas), alors que le monde ne perd pas d'énergie, parce que tous les
agents d'une population peuvent mourir pendant un même hiver (réserves de 25 à 50 avec le
seuil 50). × 3 paraît le bon réglage.

## Le réglage × 3 devient la référence (Quentin, 7 h 57)

« Faisons-en la référence. » Valeurs par défaut de `Monde` : énergie totale **11 000**,
diffusion **0,5**, hiver **× 3**, seuil de division **50** (avant : 19 000, 0,1, × 2, 100).
La série « × 3, 30 pas » devient `modele_ete60_hiver30_100ans` (48 populations par régime,
100 ans) ; `voir.py` la rejoue avec les nouvelles valeurs par défaut et retrouve l'effectif
final (157). Les sorties d'avant sont rangées dans `out/avant_reference/` (noms relatifs aux
anciennes valeurs par défaut ; la série × 3 y est liée sous son ancien nom) ; les scripts
`experiments/conserve/` y lisent, et `a_la_main.py` fixe explicitement le monde de son essai.
Tests ajustés à l'énergie de départ (25) ; 66 tests passent.
