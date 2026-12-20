"""Évolution d'une population de SBN : mutations, modèle de Wright-Fisher, modèle nul."""

from __future__ import annotations

from collections.abc import Callable, Hashable, Iterator
from itertools import product
from math import prod

import numpy as np

from simsbn.sbf import sbf_counts, weight_bound


def mutate(
    W: np.ndarray,
    rng: np.random.Generator,
    bound: int | None = None,
    mask: np.ndarray | None = None,
) -> np.ndarray:
    """Copie de ``W`` dont un poids, tiré au hasard, prend une autre valeur de ``[-B, B]``.

    C'est la règle de mutation du rapport de stage ; ``bound`` vaut ``B_d`` par défaut.
    Avec ``mask`` (matrice booléenne), seuls les poids marqués peuvent muter.
    """
    d = W.shape[0]
    b = weight_bound(d) if bound is None else bound
    if mask is None:
        i, j = rng.integers(d, size=2)
    else:
        i, j = np.argwhere(mask)[rng.integers(int(mask.sum()))]
    new = rng.integers(-b, b)  # 2B valeurs, décalées pour éviter la valeur actuelle
    out = W.copy()
    out[i, j] = new + (new >= W[i, j])
    return out


def mutate_weights(
    population: np.ndarray,
    rng: np.random.Generator,
    rate: float,
    bound: int,
    mask: np.ndarray,
) -> np.ndarray:
    """Mutation par poids, en place : chaque poids marqué de ``mask`` mute avec ``rate``.

    Un poids qui mute prend une autre valeur de ``[-bound, bound]``, tirée au hasard,
    comme dans :func:`mutate`. ``population`` est ``(N, d, d)`` ; renvoie le nombre de
    poids changés pour chaque génotype.
    """
    where = np.argwhere(mask)  # (m, 2) : les poids qui évoluent
    hits = rng.random((len(population), len(where))) < rate
    rows, cols = np.nonzero(hits)
    i, j = where[cols].T
    new = rng.integers(-bound, bound, size=len(rows))  # 2B valeurs, décalées pour éviter l'actuelle
    population[rows, i, j] = new + (new >= population[rows, i, j])
    return hits.sum(axis=1)


def mutate_choices(
    population: np.ndarray,
    rng: np.random.Generator,
    rate: float,
    mask: np.ndarray,
    values: tuple[int, ...],
) -> np.ndarray:
    """Mutation par poids, en place, pour des poids qui ne prennent que les valeurs ``values``
    (arcs de perception : −E, 0, +E) : chaque poids marqué de ``mask`` mute avec ``rate`` et
    prend une autre valeur de ``values``, tirée au hasard. Renvoie le nombre de poids changés."""
    where = np.argwhere(mask)
    hits = rng.random((len(population), len(where))) < rate
    rows, cols = np.nonzero(hits)
    i, j = where[cols].T
    choices = np.asarray(values)
    current = population[rows, i, j]
    index = np.argmax(current[:, None] == choices[None, :], axis=1)  # rang de la valeur actuelle
    shift = rng.integers(1, len(choices), size=len(rows))  # une autre valeur, au hasard
    population[rows, i, j] = choices[(index + shift) % len(choices)]
    return hits.sum(axis=1)


def wright_fisher(
    population: np.ndarray,
    generations: int,
    rng: np.random.Generator,
    mutation_rate: float = 0.1,
    fitness: Callable[[np.ndarray, int], np.ndarray] | None = None,
    bound: int | None = None,
    mask: np.ndarray | None = None,
) -> Iterator[tuple[int, np.ndarray, np.ndarray | None]]:
    """Fait évoluer une population ``(N, d, d)`` à effectif constant.

    À chaque génération, chaque individu choisit son parent dans la génération
    précédente, uniformément (évolution neutre, ``fitness=None``) ou avec une
    probabilité proportionnelle à ``fitness(population, génération)``, puis subit une mutation
    avec la probabilité ``mutation_rate`` (``bound`` et ``mask`` : voir :func:`mutate`).

    Produit ``(génération, population, parents)``, où ``parents[k]`` est l'indice du
    parent de l'individu ``k`` (``None`` pour la population initiale). La suite des
    ``parents`` suffit à reconstruire les lignées.
    """
    population = np.array(population, dtype=np.int64)
    n = population.shape[0]
    yield 0, population, None
    for generation in range(1, generations + 1):
        p = None
        if fitness is not None:
            w = np.asarray(fitness(population, generation), dtype=float)
            p = w / w.sum()
        parents = rng.choice(n, size=n, p=p)
        population = population[parents]
        for k in np.flatnonzero(rng.random(n) < mutation_rate):
            population[k] = mutate(population[k], rng, bound, mask)
        yield generation, population, parents


def null_distribution(d: int, classify: Callable[[tuple[int, ...]], Hashable]) -> dict:
    """Loi exacte de ``classify(dynamique)`` pour une matrice de poids uniforme.

    C'est la loi stationnaire d'un individu sous évolution neutre, puisque la mutation
    est symétrique : le modèle nul auquel comparer toute simulation. Énumère toutes
    les dynamiques, donc réservé à ``d <= 3``.
    """
    if d > 3:
        raise ValueError("null_distribution énumère les dynamiques : d <= 3")
    counts = sbf_counts(d)
    total = sum(counts.values()) ** d
    law: dict = {}
    for f in product(counts, repeat=d):
        key = classify(f)
        law[key] = law.get(key, 0) + prod(counts[t] for t in f)
    return {key: value / total for key, value in law.items()}
