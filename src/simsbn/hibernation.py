"""Un génotype hiberne-t-il ? (journaux 2026-12-23_hibernation-acces et 2026-12-23_allegement)

Un agent seul, simulé pas à pas avec la règle du modèle (:func:`simsbn.modele.mise_a_jour`)
sur un calendrier fixe : ``ETE`` pas d'été, un hiver de ``monde.hiver`` pas, ``PRINTEMPS`` pas
d'été. h vaut 1 l'hiver. e : l'été, une case pleine mangée seul s'il mange (``monde.plein`` −
coût du pas), sinon − coût du pas ; l'hiver, − coût du pas (rien à manger). Le génotype hiberne
s'il est actif à la fin de l'été (manger à au moins 90 % des pas, avancer à 80 %), garde au plus
0,5 moteur allumé en moyenne l'hiver (dès le 3e pas) et redevient actif au printemps (du 10e au
dernier pas).

Limite connue (résultat 58) : avec e signée, des populations qui se servent de e l'hiver sont
mal reproduites, car leurs repas d'été réels sont plus petits qu'une case pleine. La mesure
dans la simulation (:meth:`simsbn.modele.Vie.hibernants`) fait foi ; celle-ci sert à comparer
un génotype à son fantôme.
"""

from __future__ import annotations

import numpy as np

from simsbn.modele import AVANCER, INGERER, Corps, K, Monde, mesure_e, mise_a_jour

ETE, PRINTEMPS = 100, 30


def calendrier(monde: Monde) -> np.ndarray:
    return np.array([True] * ETE + [False] * monde.hiver + [True] * PRINTEMPS)


def depart(corps: Corps, genome, cerveau):
    """Cerveau donné, perceptions fermées, moteurs lus sur ce cerveau."""
    cerveau = np.asarray(cerveau, dtype=np.int64)
    w_bm = corps.blocs(np.asarray(genome, dtype=np.int64))[3]
    moteurs = (np.einsum("ni,nij->nj", cerveau, w_bm) > 0).astype(np.int64)
    return cerveau, np.zeros((len(cerveau), K), dtype=np.int64), moteurs


def simuler(corps: Corps, monde: Monde, genome, cerveau, perception, moteurs, saisons):
    """Moteurs agissant à chaque pas, ``(T, N, 4)`` (``saisons`` : True pour un pas d'été)."""
    genome = np.asarray(genome, dtype=np.int64)
    n = len(genome)
    rec = np.zeros((len(saisons), n, moteurs.shape[1]), dtype=np.int8)
    for t, ete in enumerate(saisons):
        rec[t] = moteurs
        cout = (monde.metabolisme + monde.moteur * moteurs.sum(axis=1)
                + monde.noeud * (cerveau.sum(axis=1) + perception.sum(axis=1)))  # fmt: skip
        gain = monde.plein * moteurs[:, INGERER] if ete else 0.0
        mesures = np.stack([mesure_e(corps, monde, gain - cout), np.full(n, 0.0 if ete else 1.0)],
                           axis=1)  # fmt: skip
        perception, cerveau, moteurs = mise_a_jour(corps, genome, cerveau, perception, mesures)
    return rec


def hibernent(corps: Corps, monde: Monde, genome, cerveau) -> np.ndarray:
    """Pour chaque génotype (avec l'état de cerveau donné au départ) : hiberne-t-il ?"""
    if len(genome) == 0:
        return np.zeros(0, dtype=bool)
    rec = simuler(corps, monde, genome, *depart(corps, genome, cerveau), calendrier(monde))
    w = monde.hiver

    def actif(bloc):
        return (bloc[:, :, INGERER].mean(0) >= 0.9) & (bloc[:, :, AVANCER].mean(0) >= 0.8)

    econome = rec[ETE + 2 : ETE + w].sum(axis=2).mean(0) <= 0.5
    return actif(rec[ETE - 20 : ETE]) & econome & actif(rec[ETE + w + 10 :])
