# 2026-12-23 — Des hivers plus longs

Branche `cout-differencie`. Demande de Quentin (13 h 05) : « tester des hivers plus longs ».
Écrit à 13 h 13, avant les séries.

## Pourquoi

À R01 (nœud à 1/10 d'un moteur, hiver de 15 pas), aucune conduite d'hiver ; l'hibernation
existe et rapporte en hiver, mais l'été reprend presque tout le gain (journal
`2026-12-23_hibernation-acces.md`). L'énergie en fin d'été est répartie entre 0,2 et 0,8 du
seuil de division (1000). Rester actif coûte 31 par pas, hiberner 12 : avec un hiver de
W pas, un agent actif survit s'il a plus de 31 W, un hibernant s'il a plus de 12 W. Survie
active prévue d'après la répartition d'énergie : environ 0,58 à W = 15, 0,3 à W = 20, 0,03 à
W = 30 ; en hibernant : 0,9 à W = 15, 0,85 à W = 20, 0,75 à W = 30.

## Séries

Monde de R01 tel quel (`--echelle 10 --cout-noeud 1`), seule la durée maximale de l'hiver change
(`--hiver W`) ; la rampe est gardée : l'hiver commence à 10 pas et s'allonge d'un pas par an
jusqu'à W (W = 30 atteint à l'année 20). 24 populations par régime, 8 au neutre, `--arret`
(au plus 100 ans) :

- **H20** : W = 20 ;
- **H30** : W = 30.

Comparées à R01 (W = 15) ; modèles nuls : sans saisons (h ne dit rien) et le neutre. Mesure
ajoutée après coup, sur les populations finales : la part des agents qui hibernent selon le
protocole de `experiments/couts/hibernation.py`, avec l'hiver de la série.

Hypothèses (régime saisons, seconde moitié des années) :
1. **Une conduite d'hiver** : bouger l'hiver au moins 10 points sous l'été à H20, au moins 30
   points à H30 (R01 : 0,7 point).
2. **Des hibernants** : plus de 20 % des agents finaux hibernent à H30 (R01 : 0,1 %).
3. **h est écouté** : écoute de h l'été au-dessus de R01 (4,6 %) et de sans saisons, à H30.
4. **Viabilité** : au plus 6 extinctions sur 24 à H30 ; au-delà, je le dirai.
5. **Pas de verrou** : h est mesuré pendant tout l'hiver, rien n'est à retenir ; `verrou_lu`
   pas au-dessus de sans saisons. Une hibernation qui passe par un nœud de contrôle allumé par h
   serait une partie de contrôle (pluripotence structurelle) sans mémoire.
