"""Boucles positives nœud par nœud (s, c1, c2) au pas 20 000, témoins en contrôle et en
impulsion (analyse décidée après coup, journal 2026-12-19_perception-impulsion.md).

    python experiments/impulsion/boucles.py
"""

from __future__ import annotations

from multiprocessing import Pool

import numpy as np
from run import mp, naissance

from simsbn.stats import format_p, permutation_test


def one(task):
    rule, r = task
    vie = (mp.naissance if rule == "contrôle" else naissance)("témoin", r)
    while vie.t < 20_000:
        vie.step()
    diag = np.diagonal(vie.population[:, :3, :3], axis1=1, axis2=2)
    return rule, r, (diag > 0).mean(axis=0)


def main():
    tasks = [(rule, r) for rule in ("contrôle", "impulsion") for r in range(24)]
    with Pool(2) as pool:
        results = pool.map(one, tasks)
    share = {
        rule: np.array([v for g, _, v in results if g == rule])
        for rule in ("contrôle", "impulsion")
    }
    rng = np.random.default_rng([0, 19, 888])
    print("part des agents dont le nœud a une boucle positive (moyenne entre populations ;")
    print("loi uniforme 40 %)")
    for j, node in enumerate(("s (capteur)", "c1", "c2")):
        a, b = 100 * share["contrôle"][:, j], 100 * share["impulsion"][:, j]
        print(f"   {node:12} contrôle {a.mean():5.1f} ± {a.std():4.1f}   "
              f"impulsion {b.mean():5.1f} ± {b.std():4.1f}   "
              f"p = {format_p(permutation_test(a, b, rng))}")  # fmt: skip


if __name__ == "__main__":
    main()
