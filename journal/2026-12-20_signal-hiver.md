# 2026-12-20 — Quel contexte minimal fait émerger la pluripotence ? Premier palier : un signal au début de l'hiver

Branche `signal-hiver` (depuis `arret-convergence`).

## Contexte et décision de Quentin

Recentrage sur la pluripotence (20 décembre, 16 h 15 à 18 h 33). Hypothèse de Quentin : la
partie contrôle (PC) transforme des perceptions incomplètes et variables en un contrôle précis.
Question : quel contexte minimal fait émerger la pluripotence comme solution naturelle ?
Jusqu'ici, aucune structure n'est enrichie : le contexte utile (« je viens de manger ») est perçu
en continu, et le nœud e, qui agit sur le cerveau sans retour, joue déjà le rôle d'une PC d'un
nœud. Premier palier, choisi par Quentin (18 h 33) : **un seul signal, au premier pas de
l'hiver** ; la fin de l'hiver, l'agent doit la découvrir par un repas réussi.

Pourquoi un seul signal : avec un signal d'hiver et un signal d'été, le cerveau pourrait
hiberner dans l'état nul (signal d'hiver qui éteint tout, signal d'été qui réveille) sans aucune
PC. Avec un seul signal, l'état nul reste un piège, et il faut deux conduites actives face à la
même entrée (des échecs) : l'été, après un échec, tourner et avancer autour de la source ;
l'hiver, rester sur place et tenter de manger un pas sur deux.

## Règle

`Corps(signal_hiver=True)` (`run.py --signal`) : un second nœud de perception h, hors du
cerveau (entrée 1 ; le cerveau commence à la ligne 2), reçoit une impulsion au premier pas de
chaque hiver, pour tous les agents ; ses arcs h → cerveau valent −E, 0 ou +E et évoluent comme
ceux de e (même taux, mêmes valeurs). L'impulsion agit comme le stimulus (premier pas interne).
Le calendrier du signal est celui du régime saisons, pour tous les régimes : dans le régime sans
saisons, le signal arrive aux mêmes pas mais ne sert à rien (contrôle). Testé (place des nœuds,
valeurs des arcs, impulsion au seul premier pas de l'hiver, calendrier d'un autre monde,
mutations) ; empreintes des anciennes configurations inchangées.

Nouvelles mesures par année : `signal_arcs` (part des arcs h → cerveau non nuls) ; **`verrou`**
(part des agents dont le cerveau a un nœud de contrôle, qui garde sa valeur dans tous les états
sans entrée, que h et e poussent en sens contraires) ; `verrou_h` (un nœud de contrôle que h
force).

## Agent construit à la main (une PC d'un nœud, une PO de deux nœuds)

Nœuds du cerveau f, a, b. **f** : boucle sur lui-même (+2), aucune autre entrée du cerveau :
c'est un nœud de contrôle ; h → f = +E (le signal d'hiver l'allume), e → f = −E (un repas
l'éteint). **a, b** : a lit b, b lit a (+1) : un battement de période 2 ; e → a = −E, e → b = +E
(un repas les remet en phase). Moteurs : ingérer lit a (+1) ; avancer et tourner à droite lisent
b (+1) et f (−1). L'été (f éteint) : après un repas, manger ; après un échec, alterner « tourner
et avancer » et « manger ». L'hiver (f allumé) : manger un pas sur deux, sans bouger.

## Test du plafond (écrit avant)

Monde simplifié avec signal, régime saisons, **sans mutation**, 300 agents, 6 populations,
10 ans. Populations comparées : (A) l'agent pluripotent construit à la main ; (B) le même sans f
(les moteurs ne lisent pas f : la conduite d'été toute l'année) ; (D) les génotypes évolués du
résultat 49 (régime saisons, tirés au hasard ; arcs de h nuls : ils ignorent le signal).

Hypothèse : A fait mieux que B et que D (effectif de fin d'hiver plus grand sur les années 6 à
10, aucune extinction). Si A ne fait pas mieux que D, le monde ne récompense pas la PC et il
faut le revoir avant de lancer l'évolution.
