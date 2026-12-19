"""Impulsion contre contrôle : les témoins des deux règles, à génération égale et à pas égal.

    python experiments/impulsion/compare.py

Lit out/impulsion.csv et ../mutation_poids/out/mutation_poids.csv (résultat 19 relancé
avec la mesure « boucles »). Même découpage que experiments/generations/run.py :
G* = la plus petite génération moyenne finale des deux témoins, fenêtres où la génération
moyenne est dans [G*/2, G*] ; à pas égal, seconde moitié.
"""

from __future__ import annotations

import csv
import warnings
from pathlib import Path

import numpy as np
from run import gen

from simsbn.stats import format_p, permutation_test

HERE = Path(__file__).parent
FILES = {
    "contrôle": HERE.parent / "mutation_poids" / "out" / "mutation_poids.csv",
    "impulsion": HERE / "out" / "impulsion.csv",
}


def load(path: Path, regime: str) -> np.ndarray:
    """(mesures, populations, fenêtres) d'un régime."""
    rows = [x for x in csv.DictReader(open(path)) if x["regime"] == regime]
    rep = 1 + max(int(x["replicate"]) for x in rows)
    windows = 1 + max(int(x["window_end"]) for x in rows) // 100 - 1
    data = np.full((len(gen.NAMES), rep, windows), np.nan)
    for x in rows:
        r, k = int(x["replicate"]), int(x["window_end"]) // 100 - 1
        data[:, r, k] = [float(x[n]) for n in gen.NAMES]
    return data


def main():
    data = {rule: load(path, "témoin") for rule, path in FILES.items()}
    neutral = {rule: load(path, "neutre") for rule, path in FILES.items()}
    g = gen.NAMES.index("generation")
    star = min(d[g, :, -1].min() for d in data.values())
    rng = np.random.default_rng([0, 19, 777])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        at_gen = {}
        for rule, d in data.items():
            keep = (d[g] >= star / 2) & (d[g] <= star)
            at_gen[rule] = np.array([[np.nanmean(d[k, r][keep[r]]) for r in range(d.shape[1])]
                                     for k in range(len(gen.NAMES))])  # fmt: skip
        by_step = {rule: np.nanmean(d[:, :, d.shape[2] // 2 :], axis=2) for rule, d in data.items()}
        neutral_step = {rule: np.nanmean(d[:, :, d.shape[2] // 2 :], axis=2)
                        for rule, d in neutral.items()}  # fmt: skip
    print(f"G* = {star:.1f} (témoins) ; génération égale : [{star / 2:.1f} ; {star:.1f}]")
    print(f"\n{'mesure':22}{'génération égale':^36}|{'pas égal (seconde moitié)':^36}"
          f"|{'neutres, pas égal':^30}")  # fmt: skip
    print(f"{'':22}{'contrôle':>12}{'impulsion':>12}{'p':>12}|{'contrôle':>12}{'impulsion':>12}"
          f"{'p':>12}|{'contrôle':>10}{'impulsion':>10}{'p':>10}")  # fmt: skip
    for name in ["generation", *gen.TESTED]:
        k, s = gen.NAMES.index(name), gen.scale(name)
        a, b = s * at_gen["contrôle"][k], s * at_gen["impulsion"][k]
        c, d = s * by_step["contrôle"][k], s * by_step["impulsion"][k]
        e, f = s * neutral_step["contrôle"][k], s * neutral_step["impulsion"][k]
        print(f"   {name:19}{np.nanmean(a):12.2f}{np.nanmean(b):12.2f}"
              f"{format_p(permutation_test(a, b, rng)):>12}|{np.nanmean(c):12.2f}"
              f"{np.nanmean(d):12.2f}{format_p(permutation_test(c, d, rng)):>12}|"
              f"{np.nanmean(e):10.2f}{np.nanmean(f):10.2f}"
              f"{format_p(permutation_test(e, f, rng)):>10}")  # fmt: skip


if __name__ == "__main__":
    main()
