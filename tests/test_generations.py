"""Générations et mutations le long des lignées."""

import numpy as np

from simsbn.monde import Corps, Monde, Vie, handmade

CORPS = Corps(("ingérer", "nord", "sud", "est", "ouest"), ticks=3, capteur_interne=True)
MONDE = Monde(height=8, width=8, inflow=60.0, divide_at=40)


def test_a_division_moves_parent_and_child_to_the_next_generation():
    monde = Monde(height=1, width=4, inflow=0.0, tox=np.inf, divide_at=20)
    vie = Vie(handmade()[None], monde, np.random.default_rng(0), mutation_rate=1.0)
    vie.brain[:] = 0
    vie.energy[:] = 30  # 30 - 1 d'entretien : au-dessus du seuil, il se divise
    vie.step()
    assert len(vie) == 2
    assert vie.generation.tolist() == [1, 1]
    assert vie.mutations.tolist() == [0, 1]  # seul l'enfant mute
    assert (vie.population[0] != vie.population[1]).sum() == 1


def test_counters_follow_the_lineages_in_a_long_run():
    rng = np.random.default_rng(1)
    start = CORPS.arch.random(rng, 80, 2)
    vie = Vie(start, MONDE, rng, 0.5, 2, CORPS)
    for _ in range(3000):
        vie.step()
    assert len(vie) > 0 and vie.generation.max() > 10
    assert (vie.mutations <= vie.generation).all()
    # un génotype ne peut différer de son ancêtre que d'au plus une case par mutation
    differ = (vie.population != start[vie.lineage]).sum(axis=(1, 2))
    assert (differ <= vie.mutations).all()


def test_without_mutation_generations_grow_but_mutations_stay_at_zero():
    rng = np.random.default_rng(2)
    vie = Vie(CORPS.arch.random(rng, 80, 2), MONDE, rng, 0.0, 2, CORPS)
    for _ in range(1000):
        vie.step()
    assert vie.generation.max() > 0 and (vie.mutations == 0).all()
