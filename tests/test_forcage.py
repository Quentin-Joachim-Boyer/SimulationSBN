"""Durée du forçage du nœud de perception (SIMULATION.md, section 15, 19 décembre)."""

from dataclasses import replace

import numpy as np
import pytest

from simsbn.monde import Corps, Monde, Vie, read_motors, step_brains_interne

BOUND = 2
MOTORS = ("ingérer", "nord", "sud", "est", "ouest")
CONTROLE = Corps(MOTORS, ticks=3, capteur_interne=True)
IMPULSION = replace(CONTROLE, forcage=1)
WORLD = Monde(height=8, width=8, inflow=40.0, divide_at=40)


def run(corps, steps=150, seed=5):
    rng = np.random.default_rng(seed)
    vie = Vie(corps.arch.random(rng, 60, BOUND), WORLD, rng, 1 / 96, BOUND, corps, par_poids=True)
    for _ in range(steps):
        vie.step()
    return vie


def test_forcing_on_every_tick_is_the_original_rule():
    a, b = run(CONTROLE), run(replace(CONTROLE, forcage=3))
    assert len(a) > 0 and CONTROLE.forced_ticks == 3
    for name in ("population", "energy", "brain", "motor", "cell", "ident"):
        assert np.array_equal(getattr(a, name), getattr(b, name)), name


def test_impulse_acts_on_the_first_tick_only():
    rng = np.random.default_rng(8)
    world = replace(WORLD, divide_at=10**6)  # personne ne naît pendant le pas vérifié
    vie = Vie(IMPULSION.arch.random(rng, 50, BOUND), world, rng, 0.0, BOUND, IMPULSION)
    for _ in range(20):
        vie.step()
    vie.energy[:] = 500  # personne ne meurt pendant le pas vérifié
    population, brain = vie.population.copy(), vie.brain.copy()
    vie.step()
    assert len(vie) == len(population) and 0 < vie.sensor.sum() < len(vie)
    motor = None
    for tick, stimulus in enumerate((vie.sensor, 0 * vie.sensor, 0 * vie.sensor)):
        previous = brain
        brain = step_brains_interne(population, stimulus, previous, vie.strength)
        motor = read_motors(population, previous, 0)
        if tick == 0:
            assert brain[vie.sensor == 1, 0].all()  # l'impulsion allume le capteur
    assert np.array_equal(brain, vie.brain) and np.array_equal(motor, vie.motor)


def test_impulse_differs_from_control():
    a, b = run(CONTROLE, steps=60), run(IMPULSION, steps=60)
    assert not np.array_equal(a.energy, b.energy) or not np.array_equal(a.brain, b.brain)


@pytest.mark.parametrize(
    "kwargs",
    [dict(forcage=0), dict(forcage=4), dict(capteur_interne=False, motors=MOTORS, forcage=1)],
)
def test_invalid_forcing(kwargs):
    base = dict(motors=MOTORS, ticks=3, capteur_interne=True) | kwargs
    with pytest.raises(ValueError):
        Corps(**base)
