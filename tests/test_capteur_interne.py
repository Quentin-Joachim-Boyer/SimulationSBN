"""Capteur interne : le capteur est un nœud du cerveau (SIMULATION.md, section 15)."""

from dataclasses import replace
from itertools import product

import numpy as np
import pytest

from simsbn.agents import Architecture
from simsbn.monde import (
    Corps,
    Monde,
    Vie,
    read_motors,
    step_brains_interne,
    stimulus_strength,
)
from simsbn.structure import (
    CERVEAU_KINDS,
    KINDS,
    CerveauClassifier,
    Classifier,
    exact_brain_kinds,
    exact_structural_parts,
)

BOUND = 2
MOTORS = ("ingérer", "nord", "sud", "est", "ouest")
CORPS = Corps(MOTORS, ticks=3, capteur_interne=True)
STATES = np.array(list(product((0, 1), repeat=3)))  # (s, c1, c2)


def test_architecture_has_no_input_and_24_evolving_weights():
    arch = CORPS.arch
    assert arch == Architecture(0, 3, 5) and arch.d == 8
    assert arch.mask().sum() == 9 + 15
    population = arch.random(np.random.default_rng(0), 500, BOUND)
    assert population.min() == -BOUND and population.max() == BOUND
    assert (population[:, :, :3][:, 3:] == 0).all()  # rien ne revient des moteurs
    with pytest.raises(ValueError):
        Corps(capteur_interne=True)  # sans moteur, rien ne porte les actions


def test_a_present_stimulus_lights_the_sensor_whatever_the_brain_does():
    strength = stimulus_strength(BOUND)
    assert strength == 7
    W = np.zeros((1, 8, 8), dtype=np.int64)
    W[0, :3, 0] = -BOUND  # tout le cerveau, boucle comprise, éteint le capteur
    for state in STATES:
        on = step_brains_interne(W, np.array([1]), state[None], strength)
        off = step_brains_interne(W, np.array([0]), state[None], strength)
        assert on[0, 0] == 1 and off[0, 0] == 0


def test_without_stimulus_the_brain_can_create_or_keep_the_sensation():
    strength = stimulus_strength(BOUND)
    imagine = np.zeros((1, 8, 8), dtype=np.int64)
    imagine[0, 1, 0] = 1  # c1 allume le capteur
    keep = np.zeros((1, 8, 8), dtype=np.int64)
    keep[0, 0, 0] = 1  # le capteur s'entretient par sa boucle
    for s, c1, c2 in STATES:
        state, none = np.array([[s, c1, c2]]), np.array([0])
        assert step_brains_interne(imagine, none, state, strength)[0, 0] == c1
        assert step_brains_interne(keep, none, state, strength)[0, 0] == s


def test_the_former_sensor_is_the_case_where_the_brain_does_not_write_into_it():
    rng = np.random.default_rng(1)
    population = CORPS.arch.random(rng, 300, BOUND)
    population[:, 1:3, 0] = 0
    population[:, 0, 0] = -rng.integers(0, BOUND + 1, size=300)  # boucle ≤ 0
    strength = stimulus_strength(BOUND)
    for state in STATES:
        brains = np.repeat(state[None], 300, axis=0)
        stimulus = rng.integers(0, 2, size=300)
        nxt = step_brains_interne(population, stimulus, brains, strength)
        assert np.array_equal(nxt[:, 0], stimulus)


def test_motors_read_the_sensor_node_too():
    W = np.zeros((1, 8, 8), dtype=np.int64)
    W[0, 0, 3] = 1  # capteur -> ingérer : un réflexe
    for state in STATES:
        assert read_motors(W, state[None], first=0)[0, 0] == state[0]


def test_three_ticks_let_the_stimulus_reach_a_motor_through_the_brain():
    """stimulus -> capteur -> c1 -> ingérer : trois pas d'agent, avec lecture retardée."""
    W = np.zeros((1, 8, 8), dtype=np.int64)
    W[0, 0, 1] = 1  # capteur -> c1
    W[0, 1, 3] = 1  # c1 -> ingérer
    strength = stimulus_strength(BOUND)
    for ticks, expected in ((2, 0), (3, 1)):
        brain = np.zeros((1, 3), dtype=np.int64)
        for _ in range(ticks):
            previous = brain
            brain = step_brains_interne(W, np.array([1]), previous, strength)
            motor = read_motors(W, previous, first=0)
        assert motor[0, 0] == expected


def test_vie_applies_the_ticks_with_the_new_stimulus():
    monde = Monde(height=6, width=6, inflow=30.0, divide_at=40)
    rng = np.random.default_rng(2)
    vie = Vie(CORPS.arch.random(rng, 40, BOUND), monde, rng, 0.5, BOUND, CORPS)
    assert (vie.brain[:, 0] == 1).all()
    for _ in range(30):
        before = dict(zip(vie.ident.tolist(), vie.brain.tolist(), strict=True))
        vie.step()
        old = np.array([i in before for i in vie.ident.tolist()])
        brain = np.array([before[i] for i in vie.ident[old].tolist()])
        population, stimulus = vie.population[old], vie.sensor[old]
        for _ in range(CORPS.ticks):
            previous = brain
            brain = step_brains_interne(population, stimulus, previous, vie.strength)
            motor = read_motors(population, previous, first=0)
        assert np.array_equal(brain, vie.brain[old])
        assert np.array_equal(motor, vie.motor[old])


def test_out_of_bound_weights_into_the_sensor_are_refused():
    W = CORPS.arch.random(np.random.default_rng(3), 1, BOUND)
    W[0, :3, 0] = BOUND + 1  # 9 : le stimulus (7) ne dominerait plus
    with pytest.raises(ValueError):
        Vie(W, Monde(), np.random.default_rng(4), 0.5, BOUND, CORPS)


@pytest.mark.parametrize("neutral", [False, True])
def test_energy_balance_stays_exact(neutral):
    monde = Monde(height=6, width=8, inflow=30.0, divide_at=40, neutral=neutral)
    rng = np.random.default_rng(5)
    vie = Vie(CORPS.arch.random(rng, 60, BOUND), monde, rng, 0.5, BOUND, CORPS)
    total, flows = vie.energie_totale(), dict(vie.bilan)
    for _ in range(300):
        vie.step()
        delta = {key: vie.bilan[key] - flows[key] for key in flows}
        assert vie.energie_totale() - total == delta["entree"] - delta["sortie"]
        total, flows = vie.energie_totale(), dict(vie.bilan)
    assert len(vie) > 0


def test_brain_classifier_agrees_with_the_former_one_on_the_same_matrices():
    old = Corps(MOTORS, ticks=2).arch.random(np.random.default_rng(6), 3000, 3)
    previous = Classifier().flags(old[:, :4, :4])
    current = CerveauClassifier().flags(old[:, 1:, 1:])
    for k, name in enumerate(CERVEAU_KINDS):
        assert np.array_equal(current[:, k], previous[:, KINDS.index(name)]), name


def test_brain_classifier_matches_the_exact_uniform_law():
    population = CORPS.arch.random(np.random.default_rng(7), 40_000, BOUND)
    shares = dict(zip(CERVEAU_KINDS, CerveauClassifier()(population), strict=True))
    exact = exact_brain_kinds(BOUND) | exact_structural_parts(BOUND)
    assert abs(exact["pc1_po2_poids"] - 0.1153) < 1e-4
    for name in CERVEAU_KINDS:
        assert abs(shares[name] - exact[name]) < 0.006, name


def test_former_agents_are_unchanged():
    corps = Corps(MOTORS, ticks=2)
    assert replace(corps, capteur_interne=False) == corps and corps.arch.d == 9
