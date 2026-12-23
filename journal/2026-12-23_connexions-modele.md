# 2026-12-23 — Le coût des connexions dans le modèle

Branche `connexions` (depuis `grille-64`). Écrit à 20 h 16, avant les séries.

## Demande de Quentin (20 h 15)

« J'aimerais que les poids des arcs jouent sur la dépense d'énergie. » Le coût existe depuis
le résultat 60 (`Monde.connexion`) mais vaut 0 dans la référence G0.

## Règle (inchangée depuis le résultat 60)

À chaque pas, c × (somme des |w| des arcs qui partent des nœuds allumés, du cerveau et des
perceptions). Avec les réflexes, une perception allumée paie aussi ses arcs vers les moteurs.
Le coût ne dépend pas de la mesure (choix de Claude au résultat 60, gardé). Le protocole
d'hibernation paie le même coût (`cout_du_pas` partagé).

## Séries (écrites avant)

**C01** (c = 0,01) et **C03** (c = 0,03) : le modèle de G0 (réflexes, 64 × 64, apport 800,
été de 60 pas, rampe de 10 à 30) ; 24 populations par régime, `--arret`. Comparées à G0
(c = 0). Modèles nuls : le fantôme (poids) et sans saisons.

**Règle de choix, écrite avant** : le modèle prend le plus grand c des deux qui laisse au plus
1 extinction sur 24 avec l'hiver. Si aucun ne passe, rien n'est adopté et la question revient
à Quentin. (Quentin peut choisir une autre valeur ; la règle ne sert qu'à ne pas choisir après
avoir regardé le reste.)

## Hypothèses

1. **Viabilité** : 0 extinction à c = 0,01 (R01, 32 × 32 sans réflexes : 0 sur 24). À 0,03,
   prédiction : au moins 2 extinctions (R03 : 5 sur 24).
2. **Élagage** : somme des |w| du génotype sous celle de son fantôme d'au moins 2 à c = 0,01 et
   d'au moins 4 à c = 0,03, avec l'hiver (R01 : −2,2 ; R03 : −4,2) ; plus faible sans saisons.
3. **Un coût fonctionnel élague ce qui sert souvent** : comptés sur les populations finales,
   génotype contre fantôme, les arcs qui partent de h (allumé à 98 % des pas) baissent ; ceux
   qui partent de e (allumé à 2 % des pas) ne baissent presque pas (écart au fantôme de moins
   de 0,5). Réfutée si les arcs de e baissent autant que ceux de h.
4. **La conduite d'hiver reste** : hibernants au moins 0,95 et réflexe d'hiver chez au moins
   90 % des génotypes, dans les séries sans extinction ou presque.
