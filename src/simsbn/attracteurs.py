"""Attracteurs de la face « stimulus absent » des cerveaux de 3 nœuds (capteur interne).

Quand le stimulus reste éteint (en hiver vide, manger ne rapporte jamais rien), le cerveau
tourne seul : c'est un SBN ordinaire de dimension 3, la face « stimulus absent ». Depuis
n'importe quel état, il atteint un attracteur (point fixe ou cycle) en au plus 2^3 − 1 pas
internes. L'agent n'en voit qu'un état tous les ``k`` pas internes (``Corps.ticks``) : un
cycle de longueur L se répète, en pas du milieu, tous les L / pgcd(L, k) pas. Il est
« visible » si cette période vaut au moins 2 (journal 2026-12-19_attracteurs.md).

Mesures par agent :

- ``cycle_absent`` : la face « stimulus absent » a au moins un cycle (longueur ≥ 2) ;
- ``cycle_visible`` : elle a un cycle visible au rythme ``k`` ;
- ``multi_attracteurs`` : elle a au moins deux attracteurs (l'état nul est toujours un
  point fixe d'un SBN) ;
- ``oscille`` : l'état actuel du cerveau mène à un cycle visible (pour un agent qui n'a
  pas reçu de stimulus depuis assez longtemps, il y est déjà) : son comportement
  oscille tant que le stimulus reste éteint.
"""

from __future__ import annotations

from functools import lru_cache
from itertools import product
from math import gcd

import numpy as np

from simsbn.core import state_bits

DIM = 3
N_STATES = 1 << DIM
STATES = state_bits(DIM)  # (8, 3) : bit i de l'état = nœud i
WEIGHTS = 1 << np.arange(DIM)
KINDS = ["cycle_absent", "cycle_visible", "multi_attracteurs", "oscille"]


def absent_maps(brains) -> np.ndarray:
    """État suivant de chaque état, ``(N, 8)``, pour des cerveaux ``(N, 3, 3)`` (W[i, j] :
    poids i → j), stimulus éteint : le nœud j s'allume si sa somme est strictement positive."""
    sums = np.einsum("si,nij->nsj", STATES, np.asarray(brains)[:, :DIM, :DIM])
    return ((sums > 0) * WEIGHTS).sum(axis=-1)


def analyse(maps) -> dict[str, np.ndarray]:
    """Pour chaque cerveau ``(N, 8)`` et chaque état de départ : ``transient`` (pas avant le
    cycle), ``length`` (longueur du cycle atteint), ``attractor`` (plus petit état du cycle
    atteint, qui le nomme) ; et ``n_attractors`` par cerveau."""
    maps = np.asarray(maps)
    n = len(maps)
    rows = np.arange(n)[:, None]
    x = np.tile(np.arange(N_STATES), (n, 1))
    for _ in range(N_STATES):  # après 8 pas, on est sur le cycle
        x = maps[rows, x]
    on_cycle = np.zeros((n, N_STATES), bool)
    y, name, length = x.copy(), x.copy(), np.zeros((n, N_STATES), np.int64)
    for _ in range(N_STATES):
        on_cycle[rows, y] = True
        y = maps[rows, y]
        name = np.minimum(name, y)
    y = maps[rows, x]
    done = np.zeros((n, N_STATES), bool)
    for step in range(1, N_STATES + 1):  # premier retour sur l'état de départ du cycle
        back = (y == x) & ~done
        length[back] = step
        done |= back
        y = maps[rows, y]
    transient = np.zeros((n, N_STATES), np.int64)
    cur = np.tile(np.arange(N_STATES), (n, 1))
    for _ in range(N_STATES):
        transient += ~on_cycle[rows, cur]
        cur = maps[rows, cur]
    n_attractors = np.array([len(np.unique(r)) for r in name])
    return {"transient": transient, "length": length, "attractor": name,
            "n_attractors": n_attractors}  # fmt: skip


def visible(length, k: int) -> np.ndarray:
    """Le cycle de longueur ``length`` se voit-il au rythme d'un état tous les ``k`` pas ?"""
    length = np.asarray(length)
    return length // np.gcd(length, k) >= 2


def flags(population, brain_states, k: int) -> np.ndarray:
    """Tableau booléen ``(N, 4)`` dans l'ordre de ``KINDS``. ``brain_states`` : ``(N, 3)``."""
    a = analyse(absent_maps(population))
    seen = visible(a["length"], k)
    now = (np.asarray(brain_states) * WEIGHTS).sum(axis=1)
    return np.stack([(a["length"] >= 2).any(axis=1), seen.any(axis=1), a["n_attractors"] >= 2,
                     seen[np.arange(len(now)), now]], axis=1)  # fmt: skip


def measures(population, brain_states, k: int) -> np.ndarray:
    """Part de la population qui a chaque propriété de ``KINDS``."""
    return flags(population, brain_states, k).mean(axis=0)


@lru_cache
def null_law(bound: int, k: int) -> dict[str, float]:
    """Loi uniforme exacte des trois mesures de génotype, poids dans [-bound, bound]."""
    values = np.arange(-bound, bound + 1)
    brains = np.array(list(product(values, repeat=DIM * DIM))).reshape(-1, DIM, DIM)
    a = analyse(absent_maps(brains))
    return {
        "cycle_absent": float((a["length"] >= 2).any(axis=1).mean()),
        "cycle_visible": float(visible(a["length"], k).any(axis=1).mean()),
        "multi_attracteurs": float((a["n_attractors"] >= 2).mean()),
    }


def sampled_period(length: int, k: int) -> int:
    """Période, en pas du milieu, d'un cycle de ``length`` pas internes vu tous les ``k``."""
    return length // gcd(length, k)
