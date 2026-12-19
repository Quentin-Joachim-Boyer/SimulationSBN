"""Attracteurs de la face « stimulus absent » : version vectorisée contre un parcours naïf."""

import numpy as np
import pytest

from simsbn.attracteurs import (
    absent_maps,
    action_flags,
    analyse,
    eat_sequence,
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
    # attracteurs : l'état nul, le cycle 001 <-> 010 et le point fixe 011 (s et c1 s'allument
    # l'un l'autre) : deux hors état nul
    assert flags(negation, states, 3).tolist() == [[True, True, True, True, True]]
    assert flags(negation, states, 2).tolist() == [[True, False, True, False, True]]
    one = np.zeros((1, 3, 3), int)
    one[0, 0, 0] = 1  # s se maintient : attracteurs 000 et 001, un seul hors état nul
    assert flags(one, states, 3).tolist() == [[False, False, True, False, False]]


def test_null_law_small_bound():
    law = null_law(1, 3)  # 3^9 cerveaux
    assert 0 < law["cycle_visible"] <= law["cycle_absent"] < 1
    assert 0 < law["multi_attracteurs"] < 1


def simulate_eating(population, brain, k, eat_col, steps):
    """Référence : la boucle de la simulation (stimulus éteint), moteur lu avec retard."""
    from simsbn.monde import read_motors

    out = []
    n = brain.shape[1]
    for _ in range(steps):
        for _ in range(k):
            previous = brain
            brain = step_brains_interne(population, np.zeros(len(brain), int), previous, 99)
            motor = read_motors(population, previous, 0)
        out.append(motor[:, eat_col - n])
    return np.array(out).T, brain


@pytest.mark.parametrize("n,k", [(3, 3), (3, 4), (4, 3), (5, 2), (4, 1)])
def test_eat_sequence_matches_the_simulation_loop(n, k):
    rng = np.random.default_rng([2, n, k])
    population = rng.integers(-2, 3, size=(300, n + 5, n + 5))
    brain = rng.integers(0, 2, size=(300, n))
    # amener chaque cerveau sur son attracteur, par la boucle de la simulation
    _, on_cycle = simulate_eating(population, brain, 1, n, 1 << n)
    seq, period = eat_sequence(population, on_cycle, k, n)
    _, start = simulate_eating(population, on_cycle, 1, n, 1 << n)  # même phase que eat_sequence
    ref, _ = simulate_eating(population, start, k, n, seq.shape[1])
    assert np.array_equal(seq, ref.astype(bool))
    for m in range(seq.shape[1] - int(period.max())):  # périodique de période ``period``
        assert np.all(seq[np.arange(300), m] == seq[np.arange(300), m + period] | (period == 0))
    flags_ = action_flags(population, on_cycle, k, n)
    for a in range(300):
        p = period[a]
        s = ref[a, :p]
        smallest = next(q for q in range(1, p + 1) if p % q == 0 and all(
            ref[a, m] == ref[a, m + q] for m in range(p)))  # fmt: skip
        assert flags_[a, 0] == (smallest > 1)
        assert flags_[a, 1] == pytest.approx(s.mean())
        assert flags_[a, 2] == (smallest == 2) and flags_[a, 3] == (smallest == 3)


@pytest.mark.parametrize("n", [4, 5])
def test_vectorized_matches_naive_walk_larger(n):
    rng = np.random.default_rng([3, n])
    brains = rng.integers(-2, 3, size=(150, n, n))
    a = analyse(absent_maps(brains, n))
    for b, brain in enumerate(brains):
        for s in range(1 << n):
            seen, x = [], s
            while x not in seen:
                seen.append(x)
                bits = np.array([(x >> i) & 1 for i in range(n)])
                x = int(((bits @ brain > 0) * (1 << np.arange(n))).sum())
            start = seen.index(x)
            assert (a["transient"][b, s], a["length"][b, s], a["attractor"][b, s]) == (
                start,
                len(seen) - start,
                min(seen[start:]),
            )
        assert a["transient"][b].max() <= (1 << n) - 1
