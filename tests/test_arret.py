"""Arrêt à la convergence (journal 2026-12-20_arret-convergence) : une population simulée par
tranches redonne exactement la même chose que d'un seul tenant."""

import importlib.util
import sys
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1] / "experiments" / "saisons_interne" / "run.py"
sys.path.insert(0, str(RUN.parent))
spec = importlib.util.spec_from_file_location("saisons_run_test", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


def configure():
    run.configure(winter=15, vide=True, division=100, forcage=1, eat_cost=5, inflow=400,
                  summer=300, rampe=1, depart=10, perception=True, relatif=True, sources=1,
                  rayon=8, diffusion=0.5, pourriture=0.03, tout=True, sans_dechet=True)  # fmt: skip


def test_chunks_equal_one_run():
    configure()
    for regime in ("saisons", "sans saisons"):
        _, _, whole, size, final = run.one_population((regime, 1, 80, 4, 0))
        _, _, first, vie = run.one_chunk((regime, 1, 80, 0, 2, 0, None))
        _, _, second, vie = run.one_chunk((regime, 1, 80, 2, 2, 0, vie))
        pieces = np.concatenate([first, second], axis=1)
        assert np.allclose(whole, pieces, equal_nan=True)
        assert len(vie) == size
        assert np.array_equal(vie.population.astype(np.int8), final["population"])


def test_checks_detect_a_trend_and_a_plateau():
    configure()
    rng = np.random.default_rng(0)
    years, k = 20, run.NAMES.index("cycle_visible")
    flat = np.full((len(run.NAMES), 12, years), 0.5) + rng.normal(
        0, 0.005, (len(run.NAMES), 12, years)
    )
    rising = flat.copy()
    rising[k] += np.linspace(0, 0.2, years)
    for data, expected in ((flat, True), (rising, False)):
        rows = run.convergence_checks({"saisons": data}, years, 10, 0.02, rng)
        row = next(r for r in rows if r[2] == "cycle_visible")
        assert row[-1] is expected


def test_noisy_but_flat_converges():
    configure()
    rng = np.random.default_rng(1)
    years, k = 20, run.NAMES.index("dependance_virage")
    noisy = np.full((len(run.NAMES), 24, years), 0.3)
    noisy[k] += rng.normal(0, 0.15, (24, years))  # très bruité, sans tendance
    rows = run.convergence_checks({"saisons": noisy}, years, 10, 0.02, rng)
    row = next(r for r in rows if r[2] == "dependance_virage")
    assert row[4] < -0.02 or row[5] > 0.02  # l'intervalle dépasse la tolérance
    assert row[-1] is True  # mais l'écart moyen est petit et sans tendance nette
