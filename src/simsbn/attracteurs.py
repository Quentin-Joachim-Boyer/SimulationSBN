"""Attracteurs de la face « stimulus absent » des cerveaux à capteur interne (n nœuds).

Quand le stimulus reste éteint (en hiver vide, manger ne rapporte jamais rien), le cerveau
tourne seul : c'est un SBN ordinaire de dimension n, la face « stimulus absent ». Depuis
n'importe quel état, il atteint un attracteur (point fixe ou cycle) en au plus 2^n − 1 pas
internes. L'agent n'en voit qu'un état tous les ``k`` pas internes (``Corps.ticks``) : un
cycle de longueur L se répète, en pas du milieu, tous les L / pgcd(L, k) pas. Il est
« visible » si cette période vaut au moins 2 (journal 2026-12-19_attracteurs.md).

Mesures de l'état du cerveau, par agent (``KINDS``) :

- ``cycle_absent`` : la face « stimulus absent » a au moins un cycle (longueur ≥ 2) ;
- ``cycle_visible`` : elle a un cycle visible au rythme ``k`` ;
- ``multi_attracteurs`` : elle a au moins deux attracteurs (l'état nul est toujours un
  point fixe d'un SBN) ;
- ``oscille`` : l'état actuel du cerveau mène à un cycle visible ;
- ``multi_non_nul`` : au moins deux attracteurs autres que l'état nul (ajoutée le 20
  décembre : l'état nul étant toujours un point fixe, ``multi_attracteurs`` découle presque
  de ``cycle_absent``).

Mesures de l'action (``ACTION_KINDS``, journal 2026-12-19_rythme-k-suite.md) : depuis l'état
actuel, sans stimulus, la suite des valeurs du moteur « ingérer » à la fin de chaque pas du
milieu est périodique une fois l'attracteur atteint, de période divisant L / pgcd(L, k).

- ``mange_oscille`` : cette suite n'est pas constante (l'agent mange par intermittence) ;
- ``mange_part`` : part des pas du milieu où il mange, sur une période ;
- ``mange_p2``, ``mange_p3`` : la plus petite période de la suite vaut 2, ou 3.
"""

from __future__ import annotations

from functools import lru_cache
from itertools import product
from math import gcd

import numpy as np

from simsbn.core import state_bits

DIM = 3  # cerveau de la version de référence
KINDS = ["cycle_absent", "cycle_visible", "multi_attracteurs", "oscille", "multi_non_nul"]
ACTION_KINDS = ["mange_oscille", "mange_part", "mange_p2", "mange_p3"]


def absent_maps(population, n: int = DIM) -> np.ndarray:
    """État suivant de chaque état, ``(N, 2^n)``, stimulus éteint. ``population`` est
    ``(N, d, d)``, le cerveau aux nœuds 0 à n − 1 (W[i, j] : poids i → j) ; le nœud j
    s'allume si sa somme est strictement positive."""
    states = state_bits(n)
    sums = np.einsum("si,nij->nsj", states, np.asarray(population)[:, :n, :n])
    return ((sums > 0) * (1 << np.arange(n))).sum(axis=-1)


def analyse(maps) -> dict[str, np.ndarray]:
    """Pour chaque cerveau ``(N, S)`` (S = 2^n états) et chaque état de départ :
    ``transient`` (pas avant le cycle), ``length`` (longueur du cycle atteint),
    ``attractor`` (plus petit état du cycle atteint, qui le nomme) ; et ``n_attractors``."""
    maps = np.asarray(maps)
    n, size = maps.shape
    rows = np.arange(n)[:, None]
    x = np.tile(np.arange(size), (n, 1))
    for _ in range(size):  # après S pas, on est sur le cycle
        x = maps[rows, x]
    on_cycle = np.zeros((n, size), bool)
    y, name, length = x.copy(), x.copy(), np.zeros((n, size), np.int64)
    for _ in range(size):
        on_cycle[rows, y] = True
        y = maps[rows, y]
        name = np.minimum(name, y)
    y = maps[rows, x]
    done = np.zeros((n, size), bool)
    for step in range(1, size + 1):  # premier retour sur l'état de départ du cycle
        back = (y == x) & ~done
        length[back] = step
        done |= back
        y = maps[rows, y]
    transient = np.zeros((n, size), np.int64)
    cur = np.tile(np.arange(size), (n, 1))
    for _ in range(size):
        transient += ~on_cycle[rows, cur]
        cur = maps[rows, cur]
    n_attractors = np.array([len(np.unique(r)) for r in name])
    return {"transient": transient, "length": length, "attractor": name,
            "n_attractors": n_attractors}  # fmt: skip


def visible(length, k: int) -> np.ndarray:
    """Le cycle de longueur ``length`` se voit-il au rythme d'un état tous les ``k`` pas ?"""
    length = np.asarray(length)
    return length // np.gcd(length, k) >= 2


def state_index(brain_states) -> np.ndarray:
    """Numéro de l'état de chaque cerveau ``(N, n)`` : bit i = nœud i."""
    brain_states = np.asarray(brain_states)
    return (brain_states * (1 << np.arange(brain_states.shape[1]))).sum(axis=1)


def flags(population, brain_states, k: int) -> np.ndarray:
    """Tableau booléen ``(N, 5)`` dans l'ordre de ``KINDS``. ``brain_states`` : ``(N, n)``."""
    n = np.asarray(brain_states).shape[1]
    a = analyse(absent_maps(population, n))
    seen = visible(a["length"], k)
    now = state_index(brain_states)
    return np.stack([(a["length"] >= 2).any(axis=1), seen.any(axis=1), a["n_attractors"] >= 2,
                     seen[np.arange(len(now)), now], non_null(a) >= 2], axis=1)  # fmt: skip


def non_null(a: dict) -> np.ndarray:
    """Nombre d'attracteurs autres que l'état nul (le seul attracteur nommé 0)."""
    return np.array([len(set(r.tolist()) - {0}) for r in a["attractor"]])


def measures(population, brain_states, k: int) -> np.ndarray:
    """Part de la population qui a chaque propriété de ``KINDS``."""
    if not len(population):
        return np.full(len(KINDS), np.nan)
    return flags(population, brain_states, k).mean(axis=0)


def eat_sequence(population, brain_states, k: int, eat_col: int) -> tuple[np.ndarray, np.ndarray]:
    """Suite du moteur « ingérer » sans stimulus, une fois l'attracteur atteint.

    Renvoie ``(seq, period)`` : ``seq[a, m]`` est la valeur du moteur à la fin du pas du
    milieu m (m = 0, 1, …, 2^(n+1) − 1), comptée depuis un état du cycle atteint depuis l'état
    actuel ; ``period[a]`` = L / pgcd(L, k), période de la suite des états vus. Le moteur lit
    l'état du cerveau d'avant la dernière mise à jour du pas (un pas interne de retard),
    comme dans la simulation. ``eat_col`` : colonne du moteur dans la matrice.
    """
    population = np.asarray(population)
    n = np.asarray(brain_states).shape[1]
    size = 1 << n
    maps = absent_maps(population, n)
    rows = np.arange(len(population))
    x = state_index(brain_states)
    for _ in range(size):  # sur le cycle
        x = maps[rows, x]
    length = analyse(maps)["length"][rows, x]
    eat_on = np.einsum("si,ni->ns", state_bits(n), population[:, :n, eat_col]) > 0
    seq = np.zeros((len(population), 2 * size), bool)
    state = x
    for m in range(2 * size):
        for _ in range(k):
            before, state = state, maps[rows, state]
        seq[:, m] = eat_on[rows, before]
    return seq, length // np.gcd(length, k)


def action_flags(population, brain_states, k: int, eat_col: int) -> np.ndarray:
    """Tableau ``(N, 4)`` dans l'ordre de ``ACTION_KINDS`` (``mange_part`` en fraction)."""
    seq, period = eat_sequence(population, brain_states, k, eat_col)
    size = seq.shape[1] // 2
    window = np.arange(size)[None, :] < period[:, None]  # une période des états vus
    part = (seq[:, :size] & window).sum(axis=1) / period
    smallest = period.copy()  # plus petite période de la suite du moteur : un diviseur
    found = np.zeros(len(seq), bool)
    for p in range(1, size + 1):
        candidate = (period % p == 0) & ~found
        if candidate.any():
            match = np.all((seq[:, :size] == seq[:, p : p + size]) | ~window, axis=1)
            smallest[candidate & match] = p
            found |= candidate & match
    oscillates = smallest > 1
    return np.stack([oscillates, part, smallest == 2, smallest == 3], axis=1).astype(float)


def action_measures(population, brain_states, k: int, eat_col: int) -> np.ndarray:
    """Moyenne sur la population de chaque mesure de ``ACTION_KINDS``."""
    if not len(population):
        return np.full(len(ACTION_KINDS), np.nan)
    return action_flags(population, brain_states, k, eat_col).mean(axis=0)


@lru_cache
def null_law(bound: int, k: int) -> dict[str, float]:
    """Loi uniforme exacte des trois mesures de génotype (cerveau de 3 nœuds), poids dans
    [-bound, bound]."""
    values = np.arange(-bound, bound + 1)
    brains = np.array(list(product(values, repeat=DIM * DIM))).reshape(-1, DIM, DIM)
    return _law(analyse(absent_maps(brains)), k)


def sampled_law(bound: int, k: int, n: int, size: int = 200_000, seed: int = 0) -> dict:
    """Les mêmes parts estimées sur ``size`` cerveaux de n nœuds tirés au hasard (loi
    uniforme), avec l'erreur type de chaque estimation (``<mesure>_se``)."""
    rng = np.random.default_rng([seed, n, bound])
    brains = rng.integers(-bound, bound + 1, size=(size, n, n))
    law = _law(analyse(absent_maps(brains, n)), k)
    return law | {f"{m}_se": float(np.sqrt(v * (1 - v) / size)) for m, v in law.items()}


def _law(a: dict, k: int) -> dict[str, float]:
    return {
        "cycle_absent": float((a["length"] >= 2).any(axis=1).mean()),
        "cycle_visible": float(visible(a["length"], k).any(axis=1).mean()),
        "multi_attracteurs": float((a["n_attractors"] >= 2).mean()),
        "multi_non_nul": float((non_null(a) >= 2).mean()),
    }


def sampled_period(length: int, k: int) -> int:
    """Période, en pas du milieu, d'un cycle de ``length`` pas internes vu tous les ``k``."""
    return length // gcd(length, k)


def sampled_action_law(bound: int, k: int, n: int, size: int = 100_000, seed: int = 0) -> dict:
    """Parts de ``ACTION_KINDS`` sous la loi uniforme (cerveau et moteur « ingérer » tirés au
    hasard, état de départ au hasard), estimées sur ``size`` agents."""
    rng = np.random.default_rng([seed, n, bound, k, 1])
    population = np.zeros((size, n + 1, n + 1), dtype=np.int64)
    population[:, :n, : n + 1] = rng.integers(-bound, bound + 1, size=(size, n, n + 1))
    states = rng.integers(0, 2, size=(size, n))
    flags_ = action_flags(population, states, k, n)
    return dict(zip(ACTION_KINDS, flags_.mean(axis=0).tolist(), strict=True))
