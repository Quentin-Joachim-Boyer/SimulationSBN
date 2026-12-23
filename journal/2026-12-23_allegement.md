# 2026-12-23 — Allègement du code : le modèle courant seul

Branche `allegement` (depuis `e-gradue`). Écrit à 15 h 06.

## Demande et décisions de Quentin (14 h 49 et 15 h 03)

- Alléger les tests et les outils d'analyse : les changements de direction ont laissé des
  options et des mesures qui ne sont plus en cohérence avec le modèle du moment ; sans relâcher
  la rigueur, remettre en cause les changements faits (la rampe, les déchets…), et garder en
  tête que tests et analyses prennent du temps. À l'avenir, éviter d'empiler sans se demander
  si cela a encore un sens.
- Énergies : décimales si rester en entiers ne fait rien gagner en calcul. Mesuré (15 h 05) :
  les opérations sur l'énergie de 1000 agents prennent le même temps en entiers et en
  décimaux (0,087 contre 0,081 s pour 20 000 pas) ; donc **décimales**, et un nœud coûte 0,1
  directement (plus d'échelle ×10).
- Repas : on garde « tout manger » et le plafond de 5 unités par case ; on verra plus tard si
  cela pose problème.
- Neutre : intéressant en général, mais il faut un **bon neutre**.

## Inventaire (14 h 50 à 14 h 55)

Le modèle courant demandait 17 options parmi 42 ; le monde avait 32 réglages, dont une quinzaine
servaient ; 52 mesures par an, presque toutes des modèles à k = 3 (environ 20 % du temps de
calcul) ; 26 dossiers d'expériences ; 225 tests en 55 s (deux tests anciens : 33 s).

## Revue des choix en vigueur

| choix | décision |
|---|---|
| rampe des hivers | retirée (résultat 58 : inutile, elle retardait l'hibernation) |
| déchets, poison, sources, diffusion, pourriture, accidents, cadavres, recyclage, conservation | supprimés (éteints depuis le 20 décembre) |
| signal en impulsion, k, impulsion, capteur interne, arcs ±E, directions absolues | supprimés : un seul corps, h mesure la saison |
| énergies ×10 | décimales, nœud à 0,1 |
| tout manger, plafond 5 | gardés |
| hiver vide | gardé (il définit le contexte) |
| neutre « nourriture au hasard » | remplacé (ci-dessous) |
| mesures de structure des modèles à k = 3 (PTBN, verrou…) | retirées : elles ne voient pas la porte |
| outils d'analyse ponctuels | supprimés |

**Le neutre.** L'ancien neutre (nourriture donnée au hasard, coûts fixes selon la saison) n'a
plus la démographie du modèle : il ne paie ni les moteurs ni les nœuds, compte 1600 agents
contre 1000, et perd 25 % en hiver contre 50 %. Proposition retenue pour l'essai : un
**génotype fantôme**. Chaque agent porte, en plus du sien, un second génotype qui n'agit sur
rien : il est copié à la division et muté au même taux, poids par poids, mais jamais lu. Le
fantôme a donc exactement la généalogie de la population (mêmes naissances, mêmes morts, mêmes
goulots d'hiver, même nombre de générations), sans aucune sélection sur ce qu'il code. Toute
mesure portant sur un génotype (par exemple « ce génotype hiberne-t-il ? ») se compare entre
le génotype et son fantôme. Limite : le fantôme suit les lignées qui gagnent (effet
d'entraînement), sa diversité baisse avec elles ; ce qu'il code, lui, n'est pas sélectionné.

## Contrôle prévu

Les énergies décimales et le tirage au sort retiré du partage des repas changent un peu les
trajectoires : pas d'égalité pas à pas avec l'ancien code. Contrôle : la série de référence du
nouveau code (hiver de 30 pas, nœud à 0,1, e signée) doit redonner, à l'intervalle de
confiance près, les résultats de F30G (résultat 58) : bouger l'hiver vers 20 %, h écouté vers
96 % l'été, perte d'hiver vers 0,50, aucune extinction.

L'état d'avant le nettoyage est la branche `e-gradue` (commit `87f9dd3`) ; le dépôt refuse les
étiquettes (HTTP 403), la branche en tient lieu.

## Ce qui a été fait (15 h 06 à 15 h 25)

- `src/simsbn/modele.py` (le modèle courant seul, environ 300 lignes : `Monde`, `Corps`,
  `Vie`, `mise_a_jour`, `mesure_e`) et `src/simsbn/hibernation.py` (le protocole, qui
  réutilise la règle du modèle au lieu de la recopier) ; `experiments/modele/` : `run.py`
  (7 options, 22 mesures dont 8 par saison, arrêt à la convergence sur 4 mesures), `compare.py`,
  `voir.py` et `voir.html` (la page, sans les branches des anciens modèles : 1047 lignes au
  lieu de 1323 ; le pas affiché se lit maintenant sur l'état d'arrivée enregistré, au lieu
  d'être recalculé par la page).
- Supprimés : 26 dossiers d'expériences, les modules `monde`, `milieu`, `structure`, `suivi`,
  `attracteurs`, `viz`, et 23 fichiers de tests. Gardés : la théorie (`core`, `sbf`,
  `pluripotence`, `simulability`, `agents`, `tasks`, `evolution`, `stats`) et ses tests.
- Tests : 62 en 4,7 s (contre 225 en 55 s), dont 10 pour le modèle : règle de mise à jour
  contre un calcul nœud par nœud, coûts et mesure e, repas partagé, division (fantôme et
  mutation), le fantôme ne change rien à la simulation, saisons et hiver vide, mesure des
  hibernants, protocole contre la simulation (e signée et binaire : identiques pas à pas).
- `SIMULATION.md` réécrit pour le modèle courant ; l'ancien, figé, devient
  `SIMULATION_historique.md`.

## Contrôle : la série de référence (15 h 11 à 15 h 19)

`run.py --hiver 30 --arret` : convergence à 50 ans (F30G : 40), 0 extinction sur 24 dans les
deux régimes. Régime saisons, seconde moitié des années, nouveau code contre F30G (résultat
58) :

| | nouveau code | F30G |
|---|---|---|
| avancer l'hiver | 20,2 % [19,5 ; 20,9] | 20,2 % |
| manger l'hiver | 21,5 % | 21,8 % |
| perte d'hiver | 0,495 | 0,499 |
| écoute de h, été / hiver | 95,6 / 84,9 % | 95,8 / 83,2 % |
| écoute de e, été / hiver | 4,2 / 17,4 % | 3,9 / 17,8 % |
| nœuds du cerveau allumés l'hiver | 1,33 | 1,31 |

**Le contrôle passe** : le nouveau code redonne l'ancien résultat. Mesures nouvelles :
91 % des agents de fin d'hiver hibernent dans la simulation (sans saisons : 0,5 %) ; 76 % des
génotypes hibernent dans le protocole, **contre 0,000 % des fantômes** (p < 0,0001, appariés),
et 0 % sans saisons, génotypes comme fantômes. Une série de 24 + 24 populations sur 50 ans prend
7 min 30 sur deux cœurs (sans le neutre de 1600 agents).
