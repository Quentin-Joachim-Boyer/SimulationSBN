"""Perception en impulsion : témoin et neutre du résultat 19, le stimulus n'agissant qu'au
premier des trois pas internes.

    python experiments/impulsion/run.py    # écrit out/impulsion.png et .csv
    python experiments/impulsion/run.py --taux 2    # mutation ×2 : out/impulsion_taux2.*

Une seule chose change par rapport au résultat 19 (experiments/mutation_poids/run.py) :
``Corps(..., forcage=1)``. Mêmes mondes, même mutation par poids, mêmes flux de nombres
aléatoires (donc mêmes populations au départ). Journal : 2026-12-19_perception-impulsion.md.
"""

from __future__ import annotations

import argparse
import importlib.util
from dataclasses import replace
from pathlib import Path

import numpy as np

from simsbn.monde import Vie

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location(
    "mutation_poids_run", HERE.parent / "mutation_poids" / "run.py"
)
mp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mp)
gen, ci = mp.gen, mp.ci
CORPS = replace(ci.CORPS, forcage=1)
REGIMES = mp.REGIMES


def naissance(regime: str, r: int, seed: int = 0, pop: int = 300, taux: int = 1) -> Vie:
    """La population ``r`` du régime au pas 0 (aussi utilisée par la visualisation).

    ``taux`` multiplie la probabilité de mutation par poids (1/96 au résultat 23) ; les
    populations du pas 0 sont les mêmes quel que soit le taux (journal 2026-12-19_taux-mutation).
    """
    rng = np.random.default_rng([seed, r, list(REGIMES).index(regime), 12])  # comme au 19
    population = CORPS.arch.random(rng, pop, ci.BOUND)
    return Vie(population, REGIMES[regime], rng, taux * mp.RATE, ci.BOUND, CORPS, par_poids=True)


def one_population(task):
    regime, r, pop, steps, every, seed, taux = task
    return regime, r, gen.record(naissance(regime, r, seed, pop, taux), steps, every)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--pop", type=int, default=300)
    parser.add_argument("--steps", type=int, default=20_000)
    parser.add_argument("--every", type=int, default=100)
    parser.add_argument("--rep", type=int, default=24)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--taux", type=int, default=1, help="multiplie le taux de mutation")
    args = parser.parse_args()

    windows = args.steps // args.every
    tasks = [(g, r, args.pop, args.steps, args.every, args.seed, args.taux)
             for g in REGIMES for r in range(args.rep)]  # fmt: skip
    results = gen.collect(one_population, tasks, REGIMES, args.rep, windows, args.jobs)
    rate = f"1/{96 // args.taux}" if 96 % args.taux == 0 else f"{args.taux}/96"
    suptitle = (
        f"Perception en impulsion (1 pas interne sur 3), mutation par poids {rate} — "
        f"{args.rep} populations par régime : moyenne et bande entre quartiles"
    )
    expected = args.taux * mp.RATE * int(CORPS.arch.mask().sum())
    stem = "impulsion" if args.taux == 1 else f"impulsion_taux{args.taux}"
    gen.analyse(results, args.every, args.seed, expected, HERE / "out", stem, suptitle)


if __name__ == "__main__":
    main()
