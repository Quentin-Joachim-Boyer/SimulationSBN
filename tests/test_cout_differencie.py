"""Échelle des énergies (journal 2026-12-23_cout-differencie) : ``build(echelle=E)`` multiplie
toutes les énergies (gain, métabolisme, moteurs, poison, seuil de division) sauf le coût d'un
nœud allumé, pour qu'un nœud puisse coûter moins qu'un moteur avec des énergies entières."""

import importlib.util
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

from simsbn.monde import Corps, Vie

RUN = Path(__file__).resolve().parents[1] / "experiments" / "saisons_interne" / "run.py"
sys.path.insert(0, str(RUN.parent))
spec = importlib.util.spec_from_file_location("saisons_run_echelle", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


def test_scale_multiplies_energies_but_not_node_cost():
    ref = run.build(division=100, eat=1, tout=True, sans_dechet=True, node=1)
    big = run.build(division=100, eat=1, tout=True, sans_dechet=True, node=1, echelle=10)
    for name in ref:
        a, b = ref[name][0], big[name][0]
        for field in ("gain", "upkeep", "eat_cost", "move_cost", "poison", "divide_at"):
            assert getattr(b, field) == 10 * getattr(a, field), (name, field)
        assert b.node_cost == a.node_cost == 1
        assert b.inflow == a.inflow and b.food_cap == a.food_cap  # la nourriture ne change pas
        back = replace(b, gain=a.gain, upkeep=a.upkeep, eat_cost=a.eat_cost,
                       move_cost=a.move_cost, poison=a.poison, divide_at=a.divide_at)  # fmt: skip
        assert back == a
    assert big["neutre à saisons"][0].eat_cost == 10


def test_scaled_step_cost():
    """À l'échelle 10 avec un nœud à 1 : métabolisme 10, chaque moteur 10, chaque nœud du
    cerveau ou de perception allumé 1."""
    c = Corps(("ingérer", "avancer", "droite", "gauche"), ticks=1, capteur_interne=True,
              forcage=1, perception_arcs=True, signal_hiver=True,
              perception_commandee=True)  # fmt: skip
    w = run.build(division=100, eat=1, tout=True, sans_dechet=True, node=1, echelle=10)
    world = replace(w["sans saisons"][0], inflow=0.0)
    rng = np.random.default_rng(4)
    v = Vie(c.random(rng, 50, 2), world, rng, 0.0, 2, c, par_poids=True)
    v.food[:] = 0  # rien à manger : seuls les coûts jouent
    assert (v.energy == 500).all()  # la moitié du seuil de division
    energy = v.energy.copy()
    on = v.brain.sum(axis=1) + v.perception.sum(axis=1)
    acting = v.motor.copy()
    v.step()
    expected = energy - (10 + 10 * acting.sum(axis=1) + on)
    assert np.array_equal(v.energy, expected[v.ident])
