"""Hiver vide : perception en impulsion contre perception en contrôle (résultat 21).

    python experiments/hiver_vide/compare_impulsion.py

Lit ../saisons_interne/out/hiver_vide_14_division_100.csv (contrôle, relancé avec la mesure
« boucles ») et hiver_vide_14_division_100_impulsion.csv. Régime saisons : extinctions,
puis, sur les populations vivantes, moyennes à pas égal (seconde moitié des années) et à
génération égale (G* = la plus petite génération finale des populations vivantes des deux
règles ; années dans [G*/2, G*]). Permutations, impulsion contre contrôle.
"""

from __future__ import annotations

import csv
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np

from simsbn.stats import format_p, permutation_test

OUT = Path(__file__).parent.parent / "saisons_interne" / "out"
FILES = {"contrôle": OUT / "hiver_vide_14_division_100.csv",
         "impulsion": OUT / "hiver_vide_14_division_100_impulsion.csv"}  # fmt: skip
SHOWN = ["effectif_hiver", "economie_hiver", "bouger_hiver_moins_ete", "manger_ete",
         "manger_hiver", "dependance", "persistance", "imagination", "boucles",
         "controle_cerveau", "psbn_cerveau", "pc1_po2", "pc2_po1", "pc1_po2_poids",
         "pc2_po1_poids"]  # fmt: skip
PERCENT = set(SHOWN) - {"effectif_hiver", "persistance"}


def load(path: Path, regime: str = "saisons") -> dict[int, list[dict]]:
    rows = defaultdict(list)
    for x in csv.DictReader(open(path)):
        if x["regime"] == regime:
            rows[int(x["replicate"])].append(x)
    return rows


def value(x: dict, name: str) -> float:
    v = x[name]
    return np.nan if v in ("", "nan") else float(v) * (100 if name in PERCENT else 1)


def main():
    data = {rule: load(path) for rule, path in FILES.items()}
    alive = {}
    for rule, pops in data.items():
        alive[rule] = [r for r, rows in pops.items()
                       if not np.isnan(value(rows[-1], "effectif_hiver"))
                       and value(rows[-1], "effectif_hiver") > 0]  # fmt: skip
        dead = sorted(set(pops) - set(alive[rule]))
        print(f"{rule:10} extinctions {len(dead)}/{len(pops)} : {dead}")
    star = min(value(data[rule][r][-1], "generation") for rule in data for r in alive[rule])
    print(
        f"G* = {star:.1f} (populations vivantes) ; génération égale : [{star / 2:.1f} ; {star:.1f}]"
    )
    rng = np.random.default_rng([0, 21, 23])
    print(f"\n{'mesure':24}{'génération égale':^34}|{'pas égal (seconde moitié)':^34}")
    print(f"{'':24}{'contrôle':>11}{'impulsion':>11}{'p':>12}|{'contrôle':>11}{'impulsion':>11}"
          f"{'p':>12}")  # fmt: skip
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for name in SHOWN:
            at_gen, by_step = {}, {}
            for rule, pops in data.items():
                at_gen[rule] = np.array([np.nanmean([value(x, name) for x in pops[r]
                                                     if star / 2 <= value(x, "generation") <= star])
                                         for r in alive[rule]])  # fmt: skip
                by_step[rule] = np.array([np.nanmean([value(x, name)
                                                      for x in pops[r][len(pops[r]) // 2 :]])
                                          for r in alive[rule]])  # fmt: skip
            a, b, c, d = (
                at_gen["contrôle"],
                at_gen["impulsion"],
                by_step["contrôle"],
                by_step["impulsion"],
            )
            print(f"   {name:21}{np.nanmean(a):11.2f}{np.nanmean(b):11.2f}"
                  f"{format_p(permutation_test(a, b, rng)):>12}|{np.nanmean(c):11.2f}"
                  f"{np.nanmean(d):11.2f}{format_p(permutation_test(c, d, rng)):>12}")  # fmt: skip


if __name__ == "__main__":
    main()
