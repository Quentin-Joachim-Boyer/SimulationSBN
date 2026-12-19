"""Hiver vide en impulsion : limite de nourriture de 20 par case, avec et sans coûts doublés.

    python experiments/hiver_vide/compare_limite.py

Régime saisons, populations vivantes : extinctions, moyennes à pas égal (seconde moitié des
années) et à génération égale (G* = la plus petite génération finale des populations
vivantes de toutes les variantes). Permutations : « limite 20 » contre le résultat 25, et
chaque variante à coûts doublés contre « limite 20 ».
"""

from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
from compare_impulsion import load, value

from simsbn.stats import format_p, permutation_test

OUT = Path(__file__).parent.parent / "saisons_interne" / "out"
BASE = "hiver_vide_14_division_100_impulsion"
VARIANTS = {  # nom : (fichier, référence du test)
    "limite 5": (BASE, None),
    "limite 20": (BASE + "_cap20", "limite 5"),
    "20, manger 2": (BASE + "_cap20_manger2", "limite 20"),
    "20, bouger 2": (BASE + "_cap20_bouger2", "limite 20"),
    "20, les deux 2": (BASE + "_cap20_manger2_bouger2", "limite 20"),
}
SHOWN = ["effectif_hiver", "economie_hiver", "manger_ete", "manger_hiver", "bouger_ete",
         "bouger_hiver", "bouger_hiver_moins_ete", "gain_ete", "dependance", "boucles",
         "controle_cerveau", "psbn_cerveau", "pc1_po2_poids", "pc2_po1_poids"]  # fmt: skip


def main():
    data = {k: load(OUT / f"{stem}.csv") for k, (stem, _) in VARIANTS.items()
            if (OUT / f"{stem}.csv").exists()}  # fmt: skip
    alive = {}
    for k, pops in data.items():
        alive[k] = [r for r, rows in pops.items() if value(rows[-1], "effectif_hiver") > 0]
        print(f"{k:15} extinctions {len(pops) - len(alive[k])}/{len(pops)}")
    keys = [k for k in data if alive[k]]
    star = min(value(data[k][r][-1], "generation") for k in keys for r in alive[k])
    print(f"G* = {star:.1f} ; génération égale : [{star / 2:.1f} ; {star:.1f}]")
    rng = np.random.default_rng([0, 27, 1])

    def second_half(rows):
        return rows[len(rows) // 2 :]

    def same_generation(rows):
        return [x for x in rows if star / 2 <= value(x, "generation") <= star]

    window = f"génération égale [{star / 2:.0f} ; {star:.0f}]"
    for label, pick in (("pas égal (seconde moitié)", second_half), (window, same_generation)):
        print(f"\n{label} : moyenne des vivantes (p contre la référence de chaque variante)")
        print(f"{'':24}" + "".join(f"{k:>19}" for k in keys))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            for name in SHOWN:
                v = {k: np.array([np.nanmean([value(x, name) for x in pick(data[k][r])])
                                  for r in alive[k]]) for k in keys}  # fmt: skip
                cells = ""
                for k in keys:
                    ref = VARIANTS[k][1]
                    p = format_p(permutation_test(v[k], v[ref], rng)) if ref in v else ""
                    cells += (
                        f"{np.nanmean(v[k]):9.2f} ({p:>7})" if p else f"{np.nanmean(v[k]):19.2f}"
                    )
                print(f"   {name:21}{cells}")


if __name__ == "__main__":
    main()
