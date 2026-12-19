"""Été 300, apport 800, impulsion : hivers de 25 pas (résultat 31), rampe 5 (résultat 34),
rampe lente (20 pas, +1 par an).

    python experiments/hiver_vide/compare_rampe_lente.py

En plus : extinctions (test exact de Fisher contre le résultat 31), perte et économie
d'hiver année par année, perte au n-ième hiver de 25 pas.

Régime saisons, populations vivantes : extinctions ; croissance d'été (effectif en fin d'été
/ effectif en fin de l'hiver précédent) et autres mesures, à pas égal (seconde moitié des
années) et à génération égale (G* = la plus petite génération finale des populations
vivantes des variantes) ; permutations contre le résultat 31. Taille en fin d'été
rapportée à celle du régime sans saisons du même run (la limite des ressources).
"""

from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
from compare_impulsion import load, value
from scipy.stats import fisher_exact

from simsbn.stats import format_p, permutation_test

OUT = Path(__file__).parent.parent / "saisons_interne" / "out"
VARIANTS = {
    "hivers de 25": "hiver_vide_25_division_100_ete300_impulsion_apport800",
    "rampe 5": "hiver_vide_25_division_100_ete300_impulsion_apport800_rampe5",
    "rampe lente": "hiver_vide_25_division_100_ete300_impulsion_apport800_rampe1_depart20",
}
FIRST_FULL = {"hivers de 25": 0, "rampe 5": 4, "rampe lente": 5}  # premier hiver de 25 pas
SHOWN = ["effectif_ete", "effectif_hiver", "croissance_ete", "perte_hiver", "diversite",
         "economie_hiver",
         "manger_ete", "manger_hiver", "bouger_hiver_moins_ete", "gain_ete", "dependance",
         "boucles", "controle_cerveau", "psbn_cerveau", "pc1_po2_poids",
         "pc2_po1_poids"]  # fmt: skip


def measure(rows, k, name):
    if name == "croissance_ete":  # fin d'été de l'année k / fin d'hiver de l'année k - 1
        if k == 0:
            return np.nan
        before = value(rows[k - 1], "effectif_hiver")
        return value(rows[k], "effectif_ete") / before if before > 0 else np.nan
    return value(rows[k], name)


def main():
    data = {k: load(OUT / f"{stem}.csv") for k, stem in VARIANTS.items()}
    alive = {}
    for k, pops in data.items():
        alive[k] = [r for r, rows in pops.items() if value(rows[-1], "effectif_hiver") > 0]
        dead = len(pops) - len(alive[k])
        ends = sorted(next(y + 1 for y, x in enumerate(rows) if not value(x, "effectif_hiver") > 0)
                      for r, rows in pops.items() if r not in alive[k])  # fmt: skip
        # année y : la population meurt avant la fin de l'été y, après l'hiver y - 1
        print(f"{k:18} extinctions {dead}/{len(pops)} (années {ends})", end="")
        if k != "hivers de 25":
            ref = len(data["hivers de 25"]) - len(alive["hivers de 25"])
            p = fisher_exact([[dead, len(pops) - dead], [ref, len(pops) - ref]]).pvalue
            print(f" ; Fisher contre le résultat 31 : p = {p:.3f}", end="")
        print()
    for k, pops in data.items():  # année par année, populations vivantes à l'année y
        print(f"\n{k} : année, hiver, populations, fin d'été, fin d'hiver, perte, économie, manger")
        for y in range(8):
            rows = [pops[r][y] for r in pops if value(pops[r][y], "effectif_ete") > 0]
            e = np.mean([value(x, "effectif_ete") for x in rows])
            h = np.mean([np.nan_to_num(value(x, "effectif_hiver")) for x in rows])
            eco = np.nanmean([value(x, "economie_hiver") for x in rows])  # déjà en points
            eat = np.nanmean([value(x, "manger_hiver") for x in rows])
            print(
                f"   {y + 1} {len(rows):3d} {e:6.0f} {h:6.0f} {1 - h / e:6.1%}{eco:6.1f} {eat:5.1f}"
            )
    print("\nperte au n-ième hiver de 25 pas (populations vivantes à ce moment)")
    first_full = {}  # perte de chaque population au premier hiver de 25 pas
    for n in range(8):
        cells = ""
        for k, pops in data.items():
            y = FIRST_FULL[k] + n
            rows = [pops[r][y] for r in pops if value(pops[r][y], "effectif_ete") > 0]
            e = np.mean([value(x, "effectif_ete") for x in rows])
            h = np.mean([np.nan_to_num(value(x, "effectif_hiver")) for x in rows])
            cells += f"   {k} {1 - h / e:6.1%} ({len(rows)})"
            if n == 0:
                first_full[k] = np.array([1 - np.nan_to_num(value(x, "effectif_hiver"))
                                          / value(x, "effectif_ete") for x in rows])  # fmt: skip
        print(f"   {n + 1}{cells}")
    test = np.random.default_rng([0, 35, 2])
    for k in ("rampe 5", "rampe lente"):  # perte par population, permutations
        p = permutation_test(first_full[k], first_full["hivers de 25"], test)
        print(f"   premier hiver de 25 pas, {k} contre le résultat 31 : "
              f"{np.mean(first_full[k]):.1%} contre {np.mean(first_full['hivers de 25']):.1%}, "
              f"p = {format_p(p)}")  # fmt: skip
    p = permutation_test(first_full["rampe lente"], first_full["rampe 5"], test)
    print(f"   premier hiver de 25 pas, rampe lente contre rampe 5 : p = {format_p(p)}")
    print()
    shown = [k for k in VARIANTS if alive[k]]
    for k in shown:  # la limite des ressources : l'effectif du régime sans saisons du même run
        sans = load(OUT / f"{VARIANTS[k]}.csv", "sans saisons")
        limit = np.nanmean([value(x, "effectif_ete") for rows in sans.values()
                            for x in rows[len(rows) // 2 :]])  # fmt: skip
        mine = np.nanmean([value(x, "effectif_ete") for r in alive[k]
                           for x in data[k][r][len(data[k][r]) // 2 :]])  # fmt: skip
        first = [1 - value(data[k][r][0], "effectif_hiver") / value(data[k][r][0], "effectif_ete")
                 for r in alive[k]]  # fmt: skip
        print(
            f"{k:18} perte au premier hiver (populations vivantes) : {100 * np.mean(first):.1f} %"
        )
        ratio = mine / limit
        print(
            f"{k:18} fin d'été {mine:6.0f} agents ; sans saisons {limit:6.0f} ; rapport {ratio:.2f}"
        )
    star = min(value(data[k][r][-1], "generation") for k in shown for r in alive[k])
    print(f"G* = {star:.1f} ; génération égale : [{star / 2:.1f} ; {star:.1f}]")
    rng = np.random.default_rng([0, 35, 1])

    def second_half(rows):
        return range(len(rows) // 2, len(rows))

    def same_generation(rows):
        return [k for k, x in enumerate(rows) if star / 2 <= value(x, "generation") <= star]

    window = f"génération égale [{star / 2:.0f} ; {star:.0f}]"
    for label, pick in (("pas égal (seconde moitié)", second_half), (window, same_generation)):
        print(f"\n{label} : moyenne des vivantes (p contre le résultat 31)")
        print(f"{'':24}" + "".join(f"{k:>20}" for k in shown))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            for name in SHOWN:
                v = {k: np.array([np.nanmean([measure(data[k][r], i, name)
                                              for i in pick(data[k][r])]) for r in alive[k]])
                     for k in shown}  # fmt: skip
                cells = f"{np.nanmean(v['hivers de 25']):20.2f}"
                for k in shown[1:]:
                    p = format_p(permutation_test(v[k], v["hivers de 25"], rng))
                    cells += f"{np.nanmean(v[k]):10.2f} ({p:>7})"
                print(f"   {name:21}{cells}")


if __name__ == "__main__":
    main()
