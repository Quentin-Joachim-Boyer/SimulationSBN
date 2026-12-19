# Bilan critique, après 39 résultats (20 décembre)

Demande de Quentin (19 décembre, 23 h 30) : prendre du recul sur les questions, être critique
du travail accompli. Écrit par Claude. Ce n'est pas une expérience : pas d'hypothèse, pas de
simulation nouvelle.

## 1. La question de départ, et ce qu'on peut en dire aujourd'hui

Question du projet : la pluripotence est rare parmi les dynamiques tirées au hasard ;
l'évolution l'enrichit-elle, et la pluripotence fonctionnelle (se comporter comme A ou B
selon le contexte) entraîne-t-elle la pluripotence structurelle (une décomposition visible :
nœud de contrôle, partie contrôle / partie opérative) ?

**Ce que disent les résultats 1 à 39.** Dans tous les mondes où le comportement utilise le
stimulus, les mesures de structure ne sont **pas enrichies** par rapport au neutre, et
souvent **appauvries** : cerveaux plus intégrés que le hasard (résultats 6 en régime espace,
9, 15 à 100 000 pas, 17 à 19, 21). Les seuls enrichissements nets viennent de situations où le
comportement **n'utilise pas** le contexte : régime mélangé (6, 7) et mutation ×4, où l'usage
du stimulus n'apparaît jamais (24). Le seul signal en sens inverse avec saisons (20, PC de 2
nœuds) n'est pas revenu au résultat 21 (p = 0,92), et seulement de façon passagère et non
significative au 22 (p ≥ 0,12). Le résultat 39 (4 et 5 nœuds) est discuté
en section 6.

**Ce qui est sélectionné, en revanche, c'est une dynamique** : 87 à 98 % des cerveaux évolués
ont un cycle sur la face « stimulus absent », contre 25 % au neutre (résultats 36 à 38), et ce
cycle règle le rythme des repas (ρ = 0,65 entre les agents à période 2 et le rythme observé,
résultat 38). Autrement dit, ces agents ont bien plusieurs comportements selon leur histoire
(une forme de pluripotence fonctionnelle, portée par un cycle et ses bassins), **sans**
décomposition structurelle. Formulation provisoire de la réponse, pour ce modèle : *la
pluripotence fonctionnelle observée passe par des cerveaux intégrés qui oscillent, pas par
une partie contrôle.*

Réserves : une graine par expérience ; un seul capteur (« mon énergie vient-elle de
monter ? ») ; des mondes réglés pas à pas (section 3c).

## 2. Ce qui est solide

- Les calculs exacts (tables de simulabilité, lois uniformes, nombres du stage retrouvés) et
  leurs tests ; le code est testé contre des versions naïves, et les relances sont
  identiques à la cellule près (vérifié aux résultats 25, 36, 38, 39).
- La théorie des attracteurs (`SIMULATION.md` section 17) et ses prédictions sur les
  rythmes : quelles périodes sont possibles selon k (période 2 jamais à k = 4, période 3
  jamais à k = 3, vérifié) ; aucune baisse tardive sur une cohorte fixe (résultat 38).
- La sélection des cycles, dans trois expériences et quatre valeurs de k ; le neutre retombe
  sur la loi uniforme, ce qui valide le modèle nul pour ces mesures.
- L'absence d'enrichissement structurel dans les mondes où le stimulus sert, retrouvée sous
  plusieurs versions de l'agent (lecture directe, moteurs lecteurs, capteur dans le cerveau,
  impulsion).

## 3. Ce qui ne l'est pas : erreurs et faiblesses de méthode

**a. Lectures du comportement au niveau de la population.** Trois défauts successifs dans la
lecture « compte » : artefact de parité des classes (relevé au résultat 25), effet des
agents qui meurent pendant l'hiver (« compte tard », résultats 30 à 35, démontré au 38),
retard de lecture propre à k = 1 (37). Deux mesures mal choisies ou mal lues : `oscille`
regarde l'état du cerveau et non l'action (36, corrigé au 38) ; `multi_attracteurs` découle
presque de l'existence d'un cycle, l'état nul étant toujours un point fixe (36, corrigé au
39) ; et une lecture au dixième près de fractions brutes (34, corrigée au 35). Leçon :
calculer le comportement de chaque génotype exactement quand c'est possible (fait pour
l'hiver depuis le 38), et lire les profils sur une cohorte fixe.

**b. Chercher ce qui était impossible.** De 21 à 35, on a cherché un comptage des échecs
qu'un cerveau de 3 nœuds à k = 3 ne pouvait pas faire au-delà de deux ou trois (transitoire
d'au plus 7 pas internes). Une analyse exhaustive de ce que le cerveau peut faire, quelques
minutes de calcul, aurait dû précéder la conception des mondes. Leçon : avant de demander
une capacité à l'évolution, vérifier qu'elle existe dans l'espace des génotypes, et à quelle
fréquence (c'est ce que fait maintenant `experiments/attracteurs/loi_n.py`).

**c. Dérive par réglages successifs du monde.** Les résultats 26 à 35 sont dix réglages du
monde (coûts, limite par case, apport, durée de l'hiver, de l'été, premier été, mutation,
deux rampes), chacun choisi au vu du précédent pour rendre l'hiver sélectif sans tout tuer.
Chaque pas était justifié et décidé avec Quentin, mais l'ensemble est une recherche dans
l'espace des paramètres guidée par les résultats. La règle du projet (paramètres fixés à
l'avance par raisonnement, un seul contrôle démographique) a été assouplie. Les conclusions
sur le comportement valent pour le réglage retenu (rampe lente), pas en général.

**d. Statistique.** Une graine par expérience (24 populations, ce qui est déjà une
réplication, mais une seule réalisation des choix aléatoires de départ) ; des dizaines de
tests par expérience sans correction ; plusieurs « signaux » entre 0,01 et 0,05 non
reproduits (20). Les hypothèses écrites d'avance ont souvent été réfutées, ce qui montre
qu'elles prenaient des risques ; certaines étaient trop vagues pour l'être (« pas de
prédiction de sens »).

**e. Le modèle nul.** Le neutre est un bon nul pour la structure et les attracteurs (il
retombe sur la loi uniforme). Il ne l'est pas pour le comportement (résultat 14), et ses
populations sont environ cinq fois plus grandes que celles du régime saisons : la dérive y
est plus faible.

**f. Le capteur fait une partie du travail.** Avec un seul capteur « mon énergie vient-elle
de monter ? », un agent qui cesse de manger ne reçoit plus jamais de stimulus : un point
fixe « ne plus manger » est un piège. Les cycles du cerveau sont presque aussi fréquents sans
saisons (87 % à 3 nœuds, 94 % à 4) qu'avec (98 %, 95 %) : ils servent aussi au déplacement.
Mais la mesure de l'action montre ce que l'hiver ajoute : sans saisons, presque aucun agent
ne mange par intermittence (`mange_oscille` 1 à 2 %, il mange à chaque pas) ; avec l'hiver
vide, 76 à 80 % (résultats 38 et 39). L'hiver sélectionne donc bien une exigence propre, le
rythme des repas ; Claude l'avait d'abord nié en écrivant ce bilan, avant de regarder cette
mesure.

**g. Des choix arbitraires aux effets qualitatifs.** k (pas internes par pas du milieu)
décide quels rythmes existent (37, 38) ; la borne des poids B et le taux de mutation par
poids aussi, sans doute. Tout résultat de comportement est conditionnel à k = 3, B = 2.

**h. Les mesures de structure et la taille du cerveau.** Une partie contrôle lue sur les
poids exige des poids nuls ; sous la loi uniforme elle devient très rare quand le cerveau
grandit (18,7 % à 3 nœuds, 6,3 % à 4, 1,7 % à 5). Sans pression qui favorise ces zéros, la
mutation les défait plus vite que la dérive ne les crée : on ne doit pas s'attendre à les
voir apparaître seules. Et ces mesures portent sur toute la dynamique, y compris des états
jamais visités.

## 4. Les questions, reformulées

1. **Définir la pluripotence fonctionnelle sur le génotype.** Proposition : un cerveau est
   fonctionnellement pluripotent si sa face « stimulus absent » a au moins deux attracteurs
   **distincts par l'action** (pas seulement par l'état), atteignables selon l'histoire du
   stimulus. Les outils existent (`simsbn.attracteurs`) ; il manque la condition « distincts
   par l'action » et « atteignables ».
2. **Sous quelles conditions la structure apparaîtrait-elle ?** Ailleurs, la modularité
   apparaît quand les buts varient de façon modulaire (Kashtan et Alon, 2005), ou quand les
   connexions coûtent (Clune, Mouret et Lipson, 2013). Ici, rien ne pousse vers des poids
   nuls. Deux expériences directes : un coût d'énergie par poids non nul ; un monde où deux
   tâches partagent une sous-tâche.
3. **La structure porte-t-elle les cycles ?** Même sans partie contrôle stricte, un
   sous-réseau peut faire l'horloge et les autres nœuds la lire. À mesurer sur les cerveaux
   évolués (lequel des nœuds porte le cycle, qui lit qui).

## 5. Recommandations

1. Geler un monde de référence (la rampe lente, k = 3, B = 2) dans `SIMULATION.md` et ne
   plus régler le monde sans une question précise.
2. Une question principale par expérience, avec une mesure principale fixée d'avance ; le
   reste est descriptif.
3. Deux graines pour tout résultat qu'on veut garder (en premier : extinctions à k = 4,
   sélection des cycles).
4. Avant une expérience qui demande une capacité, calculer si elle existe et à quelle
   fréquence (comme `loi_n.py`).
5. Lire le comportement par génotype (calcul exact) et sur cohorte fixe.
6. Pour la question du projet : coût des connexions, buts modulaires.

## 6. Ce que changent 4 et 5 nœuds (résultat 39)

Rien d'essentiel, et c'est en soi un résultat. Avec 4 et 5 nœuds, les populations
survivent mieux (aucune extinction, contre 5 sur 24), mais le comportement d'hiver est le
même (un rythme de repas, surtout de période 2), aucune population ne compte alors que le
comptage devient possible, et les classes structurelles ne sont pas enrichies (nettement
appauvries à 4 nœuds ; trop rares à 5 nœuds pour qu'on puisse conclure). Les cycles restent
la règle (95 et 99 % des cerveaux). La pluripotence « hors état nul » (au moins deux
attracteurs autres que l'état nul) n'est pas sélectionnée : elle reste au niveau du neutre.

Deux conséquences pour la suite :
- grandir le cerveau ne suffira pas à faire apparaître une structure ; il faut une pression
  qui la favorise (section 4, question 2) ;
- les mesures de structure deviennent peu informatives à 5 nœuds avec B = 2 (classes à 1 %
  sous la loi uniforme) : pour des cerveaux plus grands, il faudra des mesures plus graduées
  (par exemple la part des poids nuls entre deux groupes de nœuds, ou une modularité
  continue) plutôt que la présence ou l'absence d'une décomposition exacte.

Erreurs relevées pendant ce bilan même : une affirmation non vérifiée retirée du journal du
résultat 36 (« depuis le résultat 19 au moins ») ; `multi_attracteurs` presque redondant
avec `cycle_absent` (mesure corrigée ajoutée) ; et, en écrivant la section 3f, Claude a
d'abord affirmé que l'hiver n'exigeait rien de nouveau, avant que la mesure de l'action ne
montre le contraire.
