"""Hiver vide en impulsion : coûts de 1 (résultat 25) contre coûts relevés.

    python experiments/hiver_vide/compare_couts.py

Régime saisons, populations vivantes : extinctions, puis moyennes à pas égal (seconde
moitié des années) et à génération égale (G* = la plus petite génération finale des
populations vivantes de toutes les variantes) ; permutations, chaque variante contre le
résultat 25.
"""

from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
from compare_impulsion import load, value

from simsbn.stats import format_p, permutation_test

OUT = Path(__file__).parent.parent / "saisons_interne" / "out"
BASE = "hiver_vide_14_division_100_impulsion"
VARIANTS = {"coûts de 1": BASE, "manger 2": BASE + "_manger2", "bouger 2": BASE + "_bouger2",
            "les deux 2": BASE + "_manger2_bouger2"}  # fmt: skip
SHOWN = ["effectif_hiver", "economie_hiver", "manger_ete", "manger_hiver", "bouger_ete",
         "bouger_hiver", "bouger_hiver_moins_ete", "gain_ete", "dependance", "boucles",
         "controle_cerveau", "psbn_cerveau", "pc1_po2_poids", "pc2_po1_poids"]  # fmt: skip


def main():
    data = {k: load(OUT / f"{stem}.csv") for k, stem in VARIANTS.items()}
    alive = {}
    for k, pops in data.items():
        alive[k] = [r for r, rows in pops.items() if value(rows[-1], "effectif_hiver") > 0]
        print(f"{k:11} extinctions {len(pops) - len(alive[k])}/{len(pops)}")
    star = min(value(data[k][r][-1], "generation") for k in data for r in alive[k])
    print(f"G* = {star:.1f} ; génération égale : [{star / 2:.1f} ; {star:.1f}]")
    rng = np.random.default_rng([0, 26, 1])

    def second_half(rows):
        return rows[len(rows) // 2 :]

    def same_generation(rows):
        return [x for x in rows if star / 2 <= value(x, "generation") <= star]

    window = f"génération égale [{star / 2:.0f} ; {star:.0f}]"
    for label, pick in (("pas égal (seconde moitié)", second_half), (window, same_generation)):
        print(f"\n{label} : moyenne des populations vivantes (p contre « coûts de 1 »)")
        print(f"{'':24}" + "".join(f"{k:>20}" for k in VARIANTS))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            for name in SHOWN:
                v = {k: np.array([np.nanmean([value(x, name) for x in pick(data[k][r])])
                                  for r in alive[k]]) for k in VARIANTS}  # fmt: skip
                cells = f"{np.nanmean(v['coûts de 1']):20.2f}"
                for k in list(VARIANTS)[1:]:
                    p = format_p(permutation_test(v[k], v["coûts de 1"], rng))
                    cells += f"{np.nanmean(v[k]):10.2f} ({p:>7})"
                print(f"   {name:21}{cells}")


if __name__ == "__main__":
    main()
