"""Mesure e graduée et signée (journal 2026-12-23_e-gradue) : m_e = variation d'énergie du pas
/ (gain × cap), bornée à [−1, 1], pèse sur le cerveau par les arcs de e (poids × x_e × m_e)."""

import numpy as np
import pytest

from simsbn.monde import Corps, Monde, Vie, step_brains_commandee

MOTEURS = ("ingérer", "avancer", "droite", "gauche")


def corps(gradue=True):
    return Corps(MOTEURS, ticks=1, capteur_interne=True, forcage=1, perception_arcs=True,
                 signal_hiver=True, moment_signal="continu", perception_commandee=True,
                 e_gradue=gradue)  # fmt: skip


def test_requires_commanded_perception():
    with pytest.raises(ValueError):
        Corps(MOTEURS, ticks=1, capteur_interne=True, forcage=1, perception_arcs=True,
              e_gradue=True)  # fmt: skip


def run_step(food: bool, seed: int = 5):
    c = corps()
    rng = np.random.default_rng(seed)
    world = Monde(inflow=0.0, divide_at=1000, node_cost=1, tout_manger=True, dechet=False)
    v = Vie(c.random(rng, 60, 2), world, rng, 0.0, 2, c, par_poids=True)
    if not food:
        v.food[:] = 0
    energy = v.energy.copy()
    brain, perception = v.brain.copy(), v.perception.copy()
    v.step()
    return v, energy, brain, perception, world


@pytest.mark.parametrize("food", [False, True])
def test_level_is_signed_energy_change(food):
    v, energy, *_, world = run_step(food)
    assert len(v) == len(energy)  # ni mort ni division au premier pas (énergie 500, seuil 1000)
    delta = v.energy - energy
    assert np.allclose(v.level, np.clip(delta / (world.gain * world.food_cap), -1, 1))
    if not food:
        assert (v.level < 0).all()  # rien à manger : l'énergie baisse à chaque pas
    else:
        assert (v.level > 0).any()
    assert np.array_equal(v.sensor, (delta > 0).astype(int))  # le bit « va bien » ne change pas


def test_update_uses_graded_measure():
    v, energy, brain, perception, _ = run_step(False)
    cue = np.zeros(len(v), dtype=np.int64)  # monde sans saisons : h mesure 0
    measures = np.stack([v.level, cue], axis=1)
    p_next, b_next = step_brains_commandee(v.population, perception * measures, perception, brain)
    assert np.array_equal(v.perception, p_next) and np.array_equal(v.brain, b_next)
    # la mesure graduée change bien des états par rapport à la mesure binaire (0 ici)
    binary = np.stack([v.sensor, cue], axis=1)
    _, b_bin = step_brains_commandee(v.population, perception * binary, perception, brain)
    assert not np.array_equal(b_next, b_bin)
