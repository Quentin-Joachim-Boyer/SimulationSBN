"""Été 300, hiver 25, apport 800, impulsion : premier été de 300 pas (résultat 31) contre 1 000.

    python experiments/hiver_vide/compare_premier.py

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

from simsbn.stats import format_p, permutation_test

OUT = Path(__file__).parent.parent / "saisons_interne" / "out"
VARIANTS = {
    "premier été 300": "hiver_vide_25_division_100_ete300_impulsion_apport800",
    "premier été 1000": "hiver_vide_25_division_100_ete300_impulsion_apport800_premier1000",
}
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
        print(f"{k:18} extinctions {len(pops) - len(alive[k])}/{len(pops)}")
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
    rng = np.random.default_rng([0, 33, 1])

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
                cells = f"{np.nanmean(v['premier été 300']):20.2f}"
                for k in shown[1:]:
                    p = format_p(permutation_test(v[k], v["premier été 300"], rng))
                    cells += f"{np.nanmean(v[k]):10.2f} ({p:>7})"
                print(f"   {name:21}{cells}")


if __name__ == "__main__":
    main()
