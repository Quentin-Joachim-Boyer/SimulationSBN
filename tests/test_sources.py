"""Sources fixes, diffusion de la nourriture et du déchet (journal
2026-12-20_sources-diffusion, ``SIMULATION.md`` section 21)."""

from dataclasses import replace

import numpy as np
import pytest

from simsbn.monde import Corps, Monde, Vie

CORPS = Corps(("ingérer", "avancer", "droite", "gauche"), ticks=3, capteur_interne=True,
              forcage=1, perception_arcs=True)  # fmt: skip


def empty(monde, seed=0):
    rng = np.random.default_rng(seed)
    return Vie(CORPS.random(rng, 0, 2), monde, rng, 1 / 96, 2, CORPS, par_poids=True)


def test_centers_cells_distance():
    one = Monde(sources=1)
    assert one.source_centers().tolist() == [[16, 16]]
    four = Monde(sources=4, rayon_source=2)
    assert four.source_centers().tolist() == [[8, 8], [8, 24], [24, 8], [24, 24]]
    assert len(four.source_cells()) == 4 * 13  # disque de rayon 2 : 13 cases
    centers = [r * four.width + c for r, c in four.source_centers()]
    assert np.allclose(four.distance_source(centers), 0)
    corner = four.distance_source([0])[0]  # case (0, 0) : à (8, 8) d'une source
    assert corner == pytest.approx(np.hypot(8, 8))
    assert len(Monde().source_cells()) == Monde().cells  # sans source : toutes les cases


def test_options_checked():
    with pytest.raises(ValueError):
        Monde(sources=3)
    with pytest.raises(ValueError):
        Monde(sources=4, neutral=True)
    with pytest.raises(ValueError):
        Monde(diffusion_dechet=0.5, neutral=True)
    with pytest.raises(ValueError):
        Monde(diffusion_dechet=1.5)


def test_food_arrives_only_on_sources():
    w = Monde(sources=4, rayon_source=2, inflow=100.0)
    v = empty(w)
    v.food[:] = 0
    v.step()
    on = np.zeros(w.cells, bool)
    on[w.source_cells()] = True
    assert v.food[on].sum() > 0 and v.food[~on].sum() == 0


def test_diffusion_makes_a_halo():
    w = Monde(sources=1, rayon_source=2, inflow=200.0, diffusion=0.5, pourriture=0.05)
    v = empty(w)
    v.food[:] = 0
    for _ in range(300):
        v.step()
    d = w.distance_source(np.arange(w.cells))
    near, mid, far = v.food[d <= 2].mean(), v.food[(d > 3) & (d <= 6)].mean(), v.food[d > 10].mean()
    assert near > mid > far
    assert far < 0.05


def test_waste_diffusion_conserves_and_spreads():
    w = replace(Monde(), decay=0.0, diffusion_dechet=0.5, inflow=0.0)
    v = empty(w)
    v.waste[:] = 0
    v.waste[5 * w.width + 5] = 1000
    for _ in range(20):
        v.step()
    assert v.waste.sum() == 1000
    assert v.waste[5 * w.width + 5] < 200 and (v.waste > 0).sum() > 30


def test_background_share():
    w = Monde(sources=4, rayon_source=2, inflow=400.0, part_sources=0.5)
    v = empty(w)
    v.food[:] = 0
    v.step()
    on = np.zeros(w.cells, bool)
    on[w.source_cells()] = True
    assert v.food[~on].sum() > 0  # le fond arrive partout
    assert v.food[on].mean() > 5 * v.food[~on].mean()
