"""Mutation par poids : chaque poids de chacune des deux copies mute avec une probabilité."""

import numpy as np

from simsbn.evolution import mutate_weights
from simsbn.monde import Corps, Monde, Vie, handmade

CORPS = Corps(("ingérer", "nord", "sud", "est", "ouest"), ticks=3, capteur_interne=True)
MASK = CORPS.arch.mask()


def test_only_evolving_weights_change_and_every_hit_changes_its_weight():
    rng = np.random.default_rng(0)
    population = CORPS.arch.random(rng, 2000, 2)
    before = population.copy()
    hits = mutate_weights(population, rng, 0.1, 2, MASK)
    changed = population != before
    assert not changed[:, ~MASK].any()
    assert np.array_equal(changed.sum(axis=(1, 2)), hits)  # un tirage, un poids changé
    assert population.min() >= -2 and population.max() <= 2
    assert abs(hits.mean() - 0.1 * MASK.sum()) < 0.1  # 2,4 en moyenne


def test_a_mutated_weight_takes_each_other_value_equally_often():
    rng = np.random.default_rng(1)
    population = np.zeros((20_000, 8, 8), dtype=np.int64)
    mutate_weights(population, rng, 1.0, 2, MASK)
    values, counts = np.unique(population[:, MASK], return_counts=True)
    assert values.tolist() == [-2, -1, 1, 2]  # jamais la valeur actuelle (0)
    assert counts.min() / counts.max() > 0.98


def test_both_copies_mutate_at_a_division():
    monde = Monde(height=1, width=4, inflow=0.0, tox=np.inf, divide_at=20)
    corps = Corps(("ingérer", "nord", "sud", "est", "ouest"), capteur_interne=True)
    W = np.zeros((1, 8, 8), dtype=np.int64)
    vie = Vie(W, monde, np.random.default_rng(2), 1.0, 2, corps, par_poids=True)
    vie.energy[:] = 30
    vie.step()
    assert len(vie) == 2 and vie.generation.tolist() == [1, 1]
    for k in range(2):  # taux 1 : les 24 poids de chaque copie ont changé
        assert (vie.population[k] != W[0]).sum() == MASK.sum() == 24
    assert vie.mutations.tolist() == [24, 24]
    assert not np.array_equal(vie.population[0], vie.population[1])
    # l'agent qui s'est divisé s'arrête : deux filles aux numéros nouveaux
    assert vie.divided.tolist() == [0] and sorted(vie.ident.tolist()) == [1, 2]
    assert vie.lineage.tolist() == [0, 0]  # même famille
    assert vie.ended_ages.tolist() == [1] and vie.born_at.tolist() == [1, 1]  # vécu 1 pas
    assert vie.ended_divided.tolist() == [True]
    assert vie.stats()["longevite"] == 1.0
    vie.step()
    assert vie.divided.tolist() == []  # remis à zéro au pas suivant


def test_lineage_counters_bound_the_distance_to_the_ancestor():
    rng = np.random.default_rng(1)  # une graine où ce petit monde survit
    start = CORPS.arch.random(rng, 80, 2)
    monde = Monde(height=8, width=8, inflow=60.0, divide_at=40)
    vie = Vie(start, monde, rng, 1 / 96, 2, CORPS, par_poids=True)
    for _ in range(3000):
        vie.step()
    assert len(vie) > 0 and vie.mutations.max() > 0
    differ = (vie.population != start[vie.lineage]).sum(axis=(1, 2))
    assert (differ <= vie.mutations).all()


def test_the_former_rule_is_unchanged_by_default():
    monde = Monde(height=1, width=4, inflow=0.0, tox=np.inf, divide_at=20)
    vie = Vie(handmade()[None], monde, np.random.default_rng(0), mutation_rate=1.0)
    vie.brain[:] = 0
    vie.energy[:] = 30
    vie.step()
    assert vie.mutations.tolist() == [0, 1]  # seul l'enfant, un seul poids
    assert vie.ident.tolist() == [0, 1] and vie.divided.tolist() == []  # le parent continue
    assert vie.born_at.tolist() == [0, 1] and vie.ended_ages.tolist() == []


def test_longevity_counts_deaths_with_their_age():
    monde = Monde(height=1, width=4, inflow=0.0, tox=np.inf, divide_at=40)
    vie = Vie(np.stack([handmade()] * 3), monde, np.random.default_rng(1))
    vie.brain[:] = 0  # n'ingère pas : l'entretien seul, 1 par pas
    vie.energy[:] = [2, 3, 5]
    ages = []
    for _ in range(6):
        vie.step()
        ages += vie.ended_ages.tolist()
    assert ages == [2, 3, 5] and len(vie) == 0 and not vie.ended_divided.any()
    assert vie.stats()["longevite"] == (2 + 3 + 5) / 3
