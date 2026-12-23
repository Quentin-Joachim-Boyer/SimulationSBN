# SimulationSBN

Simulation d'agents modélisés par des réseaux booléens à signe (SBN) dans un cadre
évolutif, sous l'angle de la pluripotence.

La question : la pluripotence est rare parmi les dynamiques tirées au hasard (2 % en
dimension 3, 0,06 % en dimension 4, 0,0003 % en dimension 5). Dans quelles conditions
l'évolution en enrichit-elle les populations, bien au-delà de cette fréquence de base ?

**Pour comprendre la simulation, commencer par [SIMULATION.md](SIMULATION.md)** : le modèle
courant (le monde, l'agent, un pas, les mesures, les modèles nuls, une série). Les résultats
sont dans `journal/` ; l'histoire des modèles essayés avant le 23 décembre 2026 est dans
[SIMULATION_historique.md](SIMULATION_historique.md), et leur code sur la branche `e-gradue`.

Ce dépôt prolonge un stage dont le travail (énumération, statistiques, métagraphes) est
dans [PluripotentSBN](https://github.com/Quentin-Joachim-Boyer/PluripotentSBN). Il n'en
dépend pas : les notions utiles sont réécrites ici, et validées contre ses résultats.

## Installation

    python -m venv .venv && source .venv/bin/activate
    pip install -e ".[dev]"
    pytest                 # quelques secondes
    ruff check .

## Le paquet `simsbn` (dans `src/`)

| Module | Contenu |
|---|---|
| `modele` | le modèle courant : monde, corps, population, un pas, génotype fantôme |
| `hibernation` | un génotype hiberne-t-il ? (agent seul sur un calendrier fixe) |
| `core` | dynamique et fonction de transition d'une matrice de poids, attracteurs |
| `sbf` | énumération des fonctions à seuil signées par dimension, borne des poids |
| `pluripotence` | nœuds de contrôle (sur les poids ou sur la dynamique), décomposition PSBN et PTBN, comptage exact des dynamiques décomposables |
| `evolution` | mutation d'un poids (une à la fois, ou poids par poids), Wright-Fisher, modèle nul exact |
| `agents` | architecture entrée / cerveau / moteur, comme SBN à topologie contrainte |
| `simulability` | cible simulée par un cerveau sur ses nœuds visibles |
| `tasks` | contextes, trajectoires et score d'un agent |
| `stats` | test par permutation, une population étant l'unité |

    >>> import numpy as np
    >>> from simsbn import dynamics, decomposition, is_control_node
    >>> W = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]])   # W[i, j] : arc i -> j
    >>> is_control_node(W, 0)
    True
    >>> decomposition(dynamics(W))                          # (v_3, v_2, v_1, v_0)
    (0, 2, 0, 0)

Les tests retrouvent les nombres du rapport de stage (32 et 370 SBF, 2 977 dynamiques à
nœud de contrôle et 658 PSBN en dimension 3, 1,19e7 en dimension 4) et les vecteurs de
décomposition de PluripotentSBN sur les 32 768 dynamiques de dimension 3.

## Lancer une série

    PYTHONPATH=src python experiments/modele/run.py --arret              # quelques minutes
    PYTHONPATH=src python experiments/modele/compare.py modele_ete60_hiver30_rampe1_75ans
    PYTHONPATH=src python experiments/modele/voir.py                     # la page

Les pages archivées des séries passées sont dans `pages/` (liste : `pages/README.md`).

## Règles du dépôt

- Une hypothèse écrite dans `journal/` avant chaque expérience, et une comparaison à un
  modèle nul ; les résultats négatifs sont rapportés comme les autres.
- Un changement du modèle remplace ce qu'il change, au lieu de s'ajouter en option ; on se
  demande d'abord si ce qu'il touche a encore un sens.
- Aucun résultat ni binaire dans git, sauf les pages archivées de `pages/` : une commande
  par sortie, dans `experiments/`.
- Toute version rapide d'un calcul est testée contre sa version de référence.
