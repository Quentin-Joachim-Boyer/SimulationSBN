"""Relevé de la généalogie : chaque nouveau-né et son parent (19 décembre)."""

from collections import Counter

import numpy as np
import pytest

from simsbn.monde import Corps, Monde, Vie

MOTORS = ("ingérer", "nord", "sud", "est", "ouest")
CORPS = Corps(MOTORS, ticks=3, capteur_interne=True)
WORLD = Monde(height=8, width=8, inflow=40.0, divide_at=40)


@pytest.mark.parametrize("par_poids", [True, False])
def test_every_newborn_has_a_parent_alive_before_the_step(par_poids):
    rng = np.random.default_rng(3)
    vie = Vie(CORPS.arch.random(rng, 60, 2), WORLD, rng, 0.1, 2, CORPS, par_poids=par_poids)
    seen, births = set(vie.ident.tolist()), 0
    for _ in range(300):
        before = set(vie.ident.tolist())
        vie.step()
        born, parents = vie.born_ident.tolist(), vie.born_parent.tolist()
        assert len(born) == len(parents) and set(parents) <= before
        assert not set(born) & seen  # des numéros neufs
        assert set(vie.ident.tolist()) <= before | set(born)  # personne d'autre n'apparaît
        per_parent = Counter(parents).values()
        assert all(k == (2 if par_poids else 1) for k in per_parent)
        if par_poids:  # une division finit le parent : il n'est plus là
            assert set(parents) == set(vie.divided.tolist())
            assert not set(parents) & set(vie.ident.tolist())
        seen |= set(born)
        births += len(born)
    assert births > 0 and len(vie) > 0
