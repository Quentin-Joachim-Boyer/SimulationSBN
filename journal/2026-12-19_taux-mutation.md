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

## Résultat (résultat 24)

Exécution : 6 minutes pour les deux taux. Aucune extinction.

| taux | génération finale (témoin / neutre) | mutations par génération, témoin (attendu sans sélection) | rapport |
|---|---|---|---|
| ×1 (résultat 23) | 304 / 202 | 0,151 (0,25) | 0,60 |
| ×2 | 347 / 198 | 0,261 (0,50) | 0,52 |
| ×4 | 283 / 199 | 0,709 (1,00) | 0,71 |

`taux.py`, à génération égale ([93 ; 186]) et à pas égal (seconde moitié) ; témoin / neutre ;
p du témoin ×4 contre ×1 :

| mesure | ×1 | ×2 | ×4 | p ×4 (gén. égale ; pas égal) |
|---|---|---|---|---|
| effectif (pas égal) | 179,7 / 400 | 180,5 / 400 | 172,8 / 400 | ; < 0,0001 |
| dépendance au stimulus (points) | 16,4 / −12,4 | 19,2 / −11,7 | **−9,1** / −12,0 | < 0,0001 ; < 0,0001 |
| persistance | 0,6 / 0,9 | 0,6 / 0,9 | 0,9 / 0,9 | < 0,0001 ; < 0,0001 |
| PTBN (%) | 7,9 / 9,8 | 10,9 / 10,3 | **13,0 / 8,7** | 0,023 ; 0,033 |
| PSBN (%) | 1,1 / 3,5 | 2,0 / 3,5 | **3,9 / 2,8** | 0,0003 ; 0,0005 |
| PC dynamique de 1 nœud (%) | 34,1 / 58,1 | 33,8 / 57,4 | 58,5 / 57,3 | 0,0003 ; 0,0020 |
| PC de 1 nœud, poids (%) | 5,9 / 12,8 | 9,2 / 12,5 | **12,9 / 10,7** | 0,0002 ; 0,0045 |
| PC de 2 nœuds, poids (%) | 10,6 / 11,8 | 12,0 / 12,6 | 9,9 / 10,9 | 0,87 ; 0,24 |
| boucles positives (%) | 39,3 / 38,9 | 32,9 / 40,5 | 42,3 / 39,6 | 0,46 ; 0,50 |

Au taux ×4, témoin contre son neutre (script du run) : PTBN 14,3 contre 8,8 % (p < 0,0001),
PSBN 4,4 contre 2,8 % (p < 0,0001), PC de 1 nœud par les poids 14,5 contre 10,9 %
(p = 0,0004), à pas égal ; à génération égale, PTBN p < 0,0001, PSBN p = 0,0059.

**×2 ne change rien** (aucune différence avec ×1 au seuil de 0,01). **×4 fait tout
basculer** :
- l'usage du stimulus **n'apparaît jamais** : la dépendance reste vers −9 du premier au
  dernier pas (au taux ×1, elle monte à partir du pas 5 000 environ jusqu'à 24 points) ;
- **pour la première fois, des structures de contrôle sont plus fréquentes dans le témoin
  que dans le neutre** (PTBN, PSBN, PC de 1 nœud lue sur les poids).

Évolution dans le temps (moyennes des témoins) : à tous les taux, le PTBN monte vers 13 à
16 % dans les 2 000 premiers pas (neutre 9 %). Aux taux ×1 et ×2, il redescend ensuite
(8,6 et 9,6 % sur les pas 10 000 à 20 000), quand l'usage du stimulus se met en place ; au
taux ×4, il reste haut (14,3 %). Même allure pour la PC de 1 nœud lue sur les poids (×1 :
13 % puis 5,5 à 7,7 % ; ×4 : 11 à 14,5 %).

Hypothèses :
1. **Contrôle : confirmée** (neutre à la loi uniforme ; 0,500 et 1,002 mutation par
   génération).
2. **Sélection purifiante dans la même proportion : à moitié** (0,52 à ×2 ; 0,71 à ×4, plus
   faible).
3. **Aucune extinction, effectif un peu plus bas : confirmée à ×4** (172,8 contre 179,7) ;
   rien à ×2.
4. **Les écarts au neutre se réduisent : confirmée à ×4 pour la dépendance au stimulus et
   la PC dynamique de 1 nœud, réfutée à ×2** (rien ne change) ; et à ×4, le PTBN, la PSBN et
   la PC de 1 nœud par les poids ne reviennent pas au neutre, **ils le dépassent** : non
   prédit.
5. **Plus rapide à pas égal : réfutée** (à ×2, à peine ; à ×4, l'usage du stimulus
   n'apparaît pas).

Lecture (après coup, à vérifier) : deux étapes d'adaptation. D'abord, en quelques milliers
de pas, la sélection garde des cerveaux qui agissent bien sans tenir compte du stimulus, ce
qui enrichit les structures de contrôle (un nœud qui ne dépend pas des autres fait un
comportement simple et stable). Ensuite, plus lentement, l'usage du stimulus s'installe,
et les structures de contrôle redeviennent plus rares que dans le neutre (le capteur doit
agir sur les autres nœuds). Au taux ×4, la mutation empêche la deuxième étape (un seuil
d'erreur : l'information nécessaire ne se maintient pas) et la population reste dans la
première. À tester : une deuxième graine ; des tests à génération égale sur les premières
fenêtres au taux ×1 ; un taux intermédiaire (×3) pour situer le seuil.

Visualisation : la page de travail rejoue la population 0 du témoin au taux ×4 (effectif
final vérifié : 159 ; la page indique 1/24).
