"""Cerveau de n nœuds (capteur interne) : la version à 3 nœuds est inchangée, les mesures
généralisées redonnent les anciennes pour n = 3 et des calculs naïfs pour n = 4, 5."""

import hashlib
from itertools import combinations

import numpy as np
import pytest

from simsbn.core import batch_dynamics
from simsbn.monde import Corps, Monde, Vie, step_brains_interne, stimulus_strength
from simsbn.pluripotence import control_nodes, is_psbn
from simsbn.structure import (
    CerveauClassifier,
    CerveauClassifierN,
    exact_brain_kinds,
    pc_by_weights,
    sampled_brain_law,
    structural_parts,
)

MOTORS = ("ingérer", "nord", "sud", "est", "ouest")


def run(steps: int = 600, **corps_kw):
    corps = Corps(MOTORS, ticks=3, capteur_interne=True, forcage=1, **corps_kw)
    monde = Monde(divide_at=100, inflow=800.0, summer=300, winter=25, hiver_vide=True,
                  hiver_rampe=1, hiver_depart=20)  # fmt: skip
    rng = np.random.default_rng([7, 1])
    vie = Vie(corps.arch.random(rng, 200, 2), monde, rng, 1 / 96, 2, corps, par_poids=True)
    h = hashlib.sha256()
    for _ in range(steps):
        vie.step()
        for a in (vie.energy, vie.brain, vie.motor):
            h.update(np.ascontiguousarray(a).tobytes())
    h.update(np.ascontiguousarray(vie.population).tobytes())
    return vie, h.hexdigest()


def test_three_nodes_unchanged():
    """Empreinte relevée avec le code d'avant la généralisation (19 décembre, 23 h 45)."""
    vie, digest = run()
    assert len(vie) == 20
    assert digest == "66c040fdacd460b040610bb71143c5a37eafcd38c976b43d29e14fb0ba95fc44"


@pytest.mark.parametrize("n", [4, 5])
def test_larger_brain_runs(n):
    vie, _ = run(steps=150, cerveau=n)
    assert vie.brain.shape[1] == n
    assert vie.population.shape[1:] == (n + 5, n + 5)
    assert vie.strength == stimulus_strength(2, n) == 2 * n + 1
    mask = vie.corps.arch.mask()
    assert mask.sum() == n * n + 5 * n  # cerveau → cerveau et cerveau → moteurs
    assert not mask[:, :n][n:].any()  # rien ne revient des moteurs


@pytest.mark.parametrize("n", [3, 4, 5])
def test_stimulus_always_lights_the_sensor(n):
    rng = np.random.default_rng(n)
    population = rng.integers(-2, 3, size=(500, n + 5, n + 5))
    brain = rng.integers(0, 2, size=(500, n))
    lit = step_brains_interne(population, np.ones(500, int), brain, stimulus_strength(2, n))
    assert lit[:, 0].all()


def test_other_sizes_need_the_internal_sensor():
    with pytest.raises(ValueError):
        Corps(MOTORS, cerveau=4)


def test_parts_by_weights_match_three_node_version_and_brute_force():
    rng = np.random.default_rng(5)
    small = rng.integers(-1, 2, size=(3000, 8, 8))
    assert np.array_equal(pc_by_weights(small, 3), structural_parts(small, first=0))
    for n in (4, 5):
        brains = rng.integers(-1, 2, size=(400, n, n))
        got = pc_by_weights(brains, n)
        for a, W in enumerate(brains):
            for s in range(1, n):
                expected = any(
                    all(W[i, j] == 0 for j in S for i in range(n) if i not in S)
                    for S in combinations(range(n), s)
                )
                assert got[a, s - 1] == expected


def test_classifier_n_matches_reference_for_three_nodes():
    rng = np.random.default_rng(6)
    population = rng.integers(-2, 3, size=(4000, 8, 8))
    old = CerveauClassifier().flags(population)
    new = CerveauClassifierN(3).flags(population)
    assert np.array_equal(old[:, :2], new[:, :2])  # PTBN, PSBN
    assert np.array_equal(old[:, 4:], new[:, 3:])  # PC de 1 et 2 nœuds par les poids


def test_classifier_n_against_direct_calls():
    rng = np.random.default_rng(8)
    brains = rng.integers(-2, 3, size=(2000, 4, 4))
    flags = CerveauClassifierN(4).flags(brains)
    for a, f in enumerate(map(tuple, batch_dynamics(brains).tolist())):
        assert flags[a, 0] == bool(control_nodes(f))
        assert flags[a, 1] == is_psbn(f)
    assert np.array_equal(flags[:, 2], flags[:, 3:].any(axis=1))


def test_sampled_law_agrees_with_exact_law_for_three_nodes():
    exact = exact_brain_kinds(2)
    law = sampled_brain_law(3, 2, size=100_000)
    for m in ("controle_cerveau", "psbn_cerveau"):
        assert abs(law[m] - exact[m]) < 4 * law[f"{m}_se"] + 1e-9
