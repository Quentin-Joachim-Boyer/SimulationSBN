"""Mutation par poids : témoin et neutre du capteur interne, lus en générations.

    python experiments/mutation_poids/run.py    # écrit out/mutation_poids.png et .csv

Règle (décisions du 19 décembre) : à chaque division, les deux copies (parent et enfant)
mutent, chaque poids qui évolue avec la probabilité 1/96 ; un poids qui mute prend une
autre valeur de [-2, 2]. Protocole et hypothèses : journal/2026-12-19_mutation-par-poids.md.
"""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path

import numpy as np

from simsbn.monde import Vie

HERE = Path(__file__).parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gen = _load("generations_run", HERE.parent / "generations" / "run.py")
ci = gen.ci  # capteur interne : corps, monde témoin, régimes, borne
RATE = 1 / 96  # par poids et par copie : 24 poids × 1/96 = 0,25 mutation par génération
REGIMES = ci.REGIMES


def naissance(regime: str, r: int, seed: int = 0, pop: int = 300) -> Vie:
    """La population ``r`` du régime au pas 0 (aussi utilisée par la visualisation)."""
    rng = np.random.default_rng([seed, r, list(REGIMES).index(regime), 12])
    population = ci.CORPS.arch.random(rng, pop, ci.BOUND)
    return Vie(population, REGIMES[regime], rng, RATE, ci.BOUND, ci.CORPS, par_poids=True)


def one_population(task):
    regime, r, pop, steps, every, seed = task
    return regime, r, gen.record(naissance(regime, r, seed, pop), steps, every)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--pop", type=int, default=300)
    parser.add_argument("--steps", type=int, default=20_000)
    parser.add_argument("--every", type=int, default=100)
    parser.add_argument("--rep", type=int, default=24)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    windows = args.steps // args.every
    tasks = [(g, r, args.pop, args.steps, args.every, args.seed)
             for g in REGIMES for r in range(args.rep)]  # fmt: skip
    results = gen.collect(one_population, tasks, REGIMES, args.rep, windows, args.jobs)
    suptitle = (
        f"Mutation par poids (1/96, deux copies), capteur dans le cerveau — {args.rep} "
        "populations par régime : moyenne et bande entre quartiles"
    )
    expected = RATE * int(ci.CORPS.arch.mask().sum())
    reference = HERE / "out" / "mutation_poids.csv"  # mêmes effectifs qu'au résultat 19
    gen.analyse(results, args.every, args.seed, expected, HERE / "out", "mutation_poids",
                suptitle, reference)  # fmt: skip


if __name__ == "__main__":
    main()
