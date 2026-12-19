"""Attracteurs de la face « stimulus absent » : version vectorisée contre un parcours naïf."""

import numpy as np

from simsbn.attracteurs import (
    absent_maps,
    analyse,
    flags,
    null_law,
    sampled_period,
    visible,
)
from simsbn.monde import step_brains_interne


def naive(brain):
    """Parcours état par état : transitoire, longueur du cycle, plus petit état du cycle."""
    out = []
    for s in range(8):
        seen, x = [], s
        while x not in seen:
            seen.append(x)
            bits = np.array([(x >> i) & 1 for i in range(3)])
            nxt = (bits @ brain > 0).astype(int)
            x = int((nxt * [1, 2, 4]).sum())
        start = seen.index(x)
        cycle = seen[start:]
        out.append((start, len(cycle), min(cycle)))
    return out


def test_vectorized_matches_naive_walk():
    rng = np.random.default_rng(0)
    brains = rng.integers(-2, 3, size=(400, 3, 3))
    a = analyse(absent_maps(brains))
    for n, brain in enumerate(brains):
        ref = naive(brain)
        assert [tuple(int(a[key][n, s]) for key in ("transient", "length", "attractor"))
                for s in range(8)] == ref  # fmt: skip
        assert a["n_attractors"][n] == len({r[2] for r in ref})


def test_maps_follow_the_simulation_rule():
    rng = np.random.default_rng(1)
    population = rng.integers(-2, 3, size=(50, 8, 8))
    maps = absent_maps(population)
    for s in range(8):
        brain = np.tile([(s >> i) & 1 for i in range(3)], (50, 1))
        nxt = step_brains_interne(population, np.zeros(50, int), brain, 7)
        assert np.array_equal((nxt * [1, 2, 4]).sum(axis=1), maps[:, s])


def test_known_cases():
    negation = np.zeros((1, 3, 3), int)  # s et c1 se recopient l'un l'autre : 001 <-> 010
    negation[0, 0, 1], negation[0, 1, 0] = 1, 1
    a = analyse(absent_maps(negation))
    assert a["length"][0, 1] == 2 and a["length"][0, 0] == 1  # cycle de 2 ; 000 point fixe
    assert sampled_period(2, 3) == 2 and sampled_period(2, 4) == 1 and sampled_period(6, 3) == 2
    assert visible([2, 3, 6], 3).tolist() == [True, False, True]
    states = np.array([[1, 0, 0]])  # sur le cycle
    assert flags(negation, states, 3).tolist() == [[True, True, True, True]]
    assert flags(negation, states, 2).tolist() == [[True, False, True, False]]


def test_null_law_small_bound():
    law = null_law(1, 3)  # 3^9 cerveaux
    assert 0 < law["cycle_visible"] <= law["cycle_absent"] < 1
    assert 0 < law["multi_attracteurs"] < 1
