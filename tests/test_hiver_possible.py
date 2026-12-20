"""Contrôle du calcul exact des stratégies d'hiver (experiments/convergence/hiver_possible.py)
contre ``eat_sequence``, déjà testée contre la boucle de simulation."""

import importlib.util
from pathlib import Path

import numpy as np

from simsbn import attracteurs as att

PATH = Path(__file__).resolve().parents[1] / "experiments" / "convergence" / "hiver_possible.py"
spec = importlib.util.spec_from_file_location("hiver_possible", PATH)
hp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hp)


def test_read_sets_and_min_fraction_against_eat_sequence():
    rng = np.random.default_rng(7)
    brains = rng.integers(-2, 3, size=(120, 3, 3))
    masks = hp.readout_masks()
    table = hp.min_fraction_table(masks)
    reads = hp.read_sets(att.absent_maps(brains, 3))
    weights = np.array(list(hp.product(range(-2, 3), repeat=3)))
    for b in range(len(brains)):
        for start in range(8):
            best = np.inf
            for w in weights:  # les 125 lectures, par la simulation des attracteurs
                pop = np.zeros((1, 4, 4), dtype=np.int64)
                pop[0, :3, :3] = brains[b]
                pop[0, :3, 3] = w
                state = ((start >> np.arange(3)) & 1)[None, :]
                seq, period = att.eat_sequence(pop, state, 3, 3)
                part = seq[0, : period[0]].mean()
                if part > 0:
                    best = min(best, part)
            r = reads[b, start]
            expected = table[r] if r != 1 and table[r] > 0 else np.inf
            assert np.isclose(best, expected), (b, start, best, expected)
            assert bin(r).count("1") == period[0] or r == 1


def test_no_seven_cycle_and_law_of_visible_cycles():
    res = hp.enumerate_brains()
    assert res["period_max"].max() == 5
    visible = (res["period_max"] >= 2).mean()
    assert np.isclose(visible, att.null_law(2, 3)["cycle_visible"])
