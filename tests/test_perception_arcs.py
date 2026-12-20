"""Arcs de perception (20 décembre) : e est le nœud d'entrée 0, avec un arc −E, 0 ou +E vers
chaque nœud du cerveau ; l'ancienne règle (arc unique e → s, fixe) en est le cas (+E, 0, 0)."""

import numpy as np
import pytest

from simsbn.evolution import mutate_choices
from simsbn.monde import (
    Corps,
    Monde,
    Vie,
    read_motors,
    step_brains_interne,
    step_brains_perception,
    stimulus_strength,
)

MOTORS = ("ingérer", "nord", "sud", "est", "ouest")
E = stimulus_strength(2, 3)  # 7


def corps(**kw):
    return Corps(MOTORS, ticks=3, capteur_interne=True, forcage=1, perception_arcs=True, **kw)


def test_layout_and_random_population():
    c = corps()
    assert c.arch.n_in == 1 and c.arch.d == 1 + 3 + 5
    pop = c.random(np.random.default_rng(0), 3000, 2)
    arcs = pop[:, 0, 1:4]
    assert set(np.unique(arcs)) == {-E, 0, E}
    assert abs((arcs == 0).mean() - 1 / 3) < 0.02  # trois valeurs équiprobables
    assert not pop[:, 0, 4:].any() and not pop[:, :, 0].any()  # e : ni vers les moteurs, ni entrant
    core = pop[:, 1:, 1:]
    assert core[:, :3, :].min() >= -2 and core[:, :3, :].max() <= 2
    assert not core[:, 3:, :].any()  # rien ne sort des moteurs
    assert np.array_equal(c.perception_mask()[0, 1:4], [True, True, True])


def test_stimulus_forces_each_node_by_its_arc():
    rng = np.random.default_rng(1)
    pop = corps().random(rng, 2000, 2)
    brain = rng.integers(0, 2, size=(2000, 3))
    lit = step_brains_perception(pop, np.ones(2000, int), brain)
    free = step_brains_perception(pop, np.zeros(2000, int), brain)
    arcs = pop[:, 0, 1:4]
    assert np.all(lit[arcs == E] == 1) and np.all(lit[arcs == -E] == 0)
    assert np.array_equal(lit[arcs == 0], free[arcs == 0])  # arc nul : le cerveau décide
    naive = ((brain[:, :, None] * pop[:, 1:4, 1:4]).sum(axis=1) > 0).astype(int)
    assert np.array_equal(free, naive)


def test_single_arc_to_first_node_is_the_reference_rule():
    """Arc (+E, 0, 0) : même cerveau et mêmes moteurs que la règle e → s du capteur interne."""
    rng = np.random.default_rng(2)
    core = rng.integers(-2, 3, size=(1500, 8, 8))
    core[:, 3:, :] = 0
    with_e = np.zeros((1500, 9, 9), dtype=np.int64)
    with_e[:, 1:, 1:] = core
    with_e[:, 0, 1] = E
    brain = rng.integers(0, 2, size=(1500, 3))
    for stim in (np.zeros(1500, int), np.ones(1500, int), rng.integers(0, 2, 1500)):
        assert np.array_equal(step_brains_perception(with_e, stim, brain),
                              step_brains_interne(core, stim, brain, E))  # fmt: skip
    assert np.array_equal(read_motors(with_e, brain, 1), read_motors(core, brain, 0))


def test_mutate_choices_stays_in_the_set_and_changes_value():
    rng = np.random.default_rng(3)
    pop = corps().random(rng, 4000, 2)
    before = pop.copy()
    mask = corps().perception_mask()
    hits = mutate_choices(pop, rng, 0.3, mask, (-E, 0, E))
    arcs, old = pop[:, 0, 1:4], before[:, 0, 1:4]
    assert set(np.unique(arcs)) <= {-E, 0, E}
    assert np.array_equal(hits, (arcs != old).sum(axis=1))  # chaque mutation change la valeur
    assert abs(hits.mean() / 3 - 0.3) < 0.02
    assert np.array_equal(np.delete(pop.reshape(4000, -1), [1, 2, 3], axis=1),
                          np.delete(before.reshape(4000, -1), [1, 2, 3], axis=1))  # fmt: skip


def test_life_with_perception_arcs_keeps_the_rules():
    c = corps()
    monde = Monde(divide_at=100, inflow=800.0, summer=300, winter=25, hiver_vide=True,
                  hiver_rampe=1, hiver_depart=20)  # fmt: skip
    rng = np.random.default_rng([7, 1])
    vie = Vie(c.random(rng, 300, 2), monde, rng, 1 / 96, 2, c, par_poids=True)
    for _ in range(400):
        vie.step()
    pop = vie.population
    assert len(vie) > 0 and vie.brain.shape[1] == 3
    assert set(np.unique(pop[:, 0, 1:4])) <= {-E, 0, E}
    assert pop[:, 1:4, 1:].min() >= -2 and pop[:, 1:4, 1:].max() <= 2
    assert not pop[:, 0, 4:].any() and not pop[:, :, 0].any() and not pop[:, 4:, :].any()
    assert vie.mutations.sum() > 0


def test_options_are_checked():
    with pytest.raises(ValueError):
        Corps(MOTORS, perception_arcs=True)  # sans capteur interne
    bad = corps().random(np.random.default_rng(4), 5, 2)
    bad[0, 0, 1] = 3
    with pytest.raises(ValueError):
        Vie(bad, Monde(), np.random.default_rng(5), 0.0, 2, corps())
