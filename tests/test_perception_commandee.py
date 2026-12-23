"""Perceptions commandées par le cerveau, un pas d'agent par action
(journal 2026-12-23_perception-commandee)."""

import numpy as np
import pytest

from simsbn.monde import Corps, Monde, Vie, step_brains_commandee

MOTEURS = ("ingérer", "avancer", "droite", "gauche")


def corps(signal=True):
    return Corps(MOTEURS, ticks=1, capteur_interne=True, forcage=1, perception_arcs=True,
                 signal_hiver=signal, perception_commandee=True)  # fmt: skip


def test_layout_and_random():
    c = corps()
    k, n = 2, 3
    pop = c.random(np.random.default_rng(0), 400, 2)
    assert np.abs(pop).max() <= 2
    assert (pop[:, :k, :k] == 0).all()  # ni perception → perception, ni boucle
    assert (pop[:, :k, k + n :] == 0).all()  # pas de réflexe perception → moteur
    assert (pop[:, k : k + n, :k] != 0).mean() > 0.6  # cerveau → perception
    assert (pop[:, :k, k : k + n] != 0).mean() > 0.6  # perception → cerveau
    m = c.evolving_mask()
    assert m[k : k + n, :k].all() and m[:k, k : k + n].all() and not m[:k, :k].any()
    with pytest.raises(ValueError):
        Corps(MOTEURS, ticks=1, capteur_interne=True, forcage=1, perception_commandee=True)


def test_step_rule():
    pop = np.zeros((1, 9, 9), dtype=np.int64)
    pop[0, 2, 0] = 1  # c1 → e : c1 ouvre la perception e
    pop[0, 0, 3] = 2  # e → c2
    pop[0, 1, 4] = -1  # h → c3
    pop[0, 4, 4] = 2  # c3 s'entretient
    p, b = step_brains_commandee(pop, np.array([[1, 0]]), np.array([[1, 0]]), np.array([[1, 0, 1]]))
    assert p.tolist() == [[1, 0]] and b.tolist() == [[0, 1, 1]]
    # e fermé : la mesure ne passe pas
    p, b = step_brains_commandee(pop, np.array([[0, 0]]), np.array([[0, 0]]), np.array([[0, 0, 1]]))
    assert p.tolist() == [[0, 0]] and b.tolist() == [[0, 0, 1]]
    # h ouvert et signal : −1 ne suffit pas à éteindre c3 (+2)
    p, b = step_brains_commandee(pop, np.array([[0, 1]]), np.array([[0, 1]]), np.array([[0, 0, 1]]))
    assert b.tolist() == [[0, 0, 1]]


def test_measure_zero_is_plain_sbn():
    """Mesures nulles : le cerveau suit son seul SBN, quelles que soient les perceptions."""
    c = corps()
    rng = np.random.default_rng(1)
    pop = c.random(rng, 50, 2)
    brain = rng.integers(0, 2, (50, 3))
    for perception in (np.zeros((50, 2), int), np.ones((50, 2), int)):
        _, b = step_brains_commandee(pop, perception * 0, perception, brain)
        plain = (np.einsum("ni,nij->nj", brain, pop[:, 2:5, 2:5]) > 0).astype(int)
        assert np.array_equal(b, plain)


def test_life_and_mutation():
    c = corps()
    rng = np.random.default_rng(2)
    world = Monde(summer=60, winter=8, hiver_vide=True, inflow=800.0, divide_at=60)
    v = Vie(c.random(rng, 300, 2), world, rng, 0.2, 2, c, par_poids=True)
    assert v.perception.shape == (300, 2)
    for _ in range(140):
        v.step()
    assert len(v) > 0 and v.perception.shape == (len(v), 2)
    assert np.abs(v.population).max() <= 2
    assert (v.population[:, :2, :2] == 0).all() and (v.population[:, :2, 5:] == 0).all()
    assert v.mutations.max() > 0
    st = v.stats()
    assert 0 <= st["ecoute_e_ete"] <= 1 and 0 <= st["ecoute_signal"] <= 1


def test_node_cost():
    """Coût par nœud allumé : métabolisme + moteurs + nœuds du cerveau et de perception."""
    c = corps()
    rng = np.random.default_rng(4)
    world = Monde(inflow=0.0, divide_at=1000, node_cost=1)
    pop = c.random(rng, 50, 2)
    v = Vie(pop, world, rng, 0.0, 2, c, par_poids=True)
    v.food[:] = 0  # rien à manger : seuls les coûts jouent
    energy = v.energy.copy()
    on = v.brain.sum(axis=1) + v.perception.sum(axis=1)
    acting = v.motor.copy()
    v.step()
    alive = v.ident  # personne ne meurt au premier pas (énergie de départ 500)
    moves = acting[:, 1:].sum(axis=1)
    expected = energy - (1 + acting[:, 0] + moves + on)
    assert np.array_equal(v.energy, expected[alive])
    st = v.stats()
    assert 0 <= st["noeuds_ete"] <= 3
