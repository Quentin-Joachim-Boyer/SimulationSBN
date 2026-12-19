"""Taux de mutation ×1, ×2, ×4 en impulsion : témoins et neutres côte à côte.

    python experiments/impulsion/taux.py

Lit out/impulsion.csv (résultat 23), out/impulsion_taux2.csv et out/impulsion_taux4.csv.
À pas égal (seconde moitié) et à génération égale (G* = la plus petite génération moyenne
finale des six régimes ; fenêtres dans [G*/2, G*]). Tests : témoin au taux ×k contre témoin
au taux ×1 ; écart témoin − neutre au taux ×k contre le même écart au taux ×1.
"""

from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
from compare import load
from run import gen

from simsbn.stats import format_p, permutation_test

HERE = Path(__file__).parent
RATES = {1: "impulsion", 2: "impulsion_taux2", 4: "impulsion_taux4"}
SHOWN = ["effectif", "dependance", "persistance", "imagination", "boucles", "controle_cerveau",
         "psbn_cerveau", "pc1_po2", "pc2_po1", "pc1_po2_poids", "pc2_po1_poids"]  # fmt: skip


def main():
    data = {(k, g): load(HERE / "out" / f"{stem}.csv", g)
            for k, stem in RATES.items() for g in ("témoin", "neutre")}  # fmt: skip
    gi, mi = gen.NAMES.index("generation"), gen.NAMES.index("mutations")
    star = min(d[gi, :, -1].min() for d in data.values())
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        at_gen = {}
        for key, d in data.items():
            keep = (d[gi] >= star / 2) & (d[gi] <= star)
            at_gen[key] = np.array([[np.nanmean(d[k, r][keep[r]]) for r in range(d.shape[1])]
                                    for k in range(len(gen.NAMES))])  # fmt: skip
        by_step = {key: np.nanmean(d[:, :, d.shape[2] // 2 :], axis=2) for key, d in data.items()}
    print("à la fin : génération moyenne, mutations par génération le long des lignées")
    for (k, g), d in data.items():
        final = d[:, :, -1]
        print(f"   ×{k} {g:7} génération {final[gi].mean():6.1f}   mutations/génération "
              f"{(final[mi] / final[gi]).mean():.3f} (sans sélection : {0.25 * k:.2f})   "
              f"extinctions {(final[0] == 0).sum()}")  # fmt: skip
    rng = np.random.default_rng([0, 2024, 4])
    for label, table in ((f"génération égale [{star / 2:.0f} ; {star:.0f}]", at_gen),
                         ("pas égal (seconde moitié)", by_step)):  # fmt: skip
        print(
            f"\n{label} : témoin / neutre par taux ; p du témoin ×k contre ×1, "
            "et de l'écart témoin − neutre ×k contre ×1"
        )
        print(f"{'':20}" + "".join(f"{'×' + str(k):>16}" for k in RATES)
              + f"{'p ×2':>9}{'p ×4':>9}{'écart ×2':>10}{'écart ×4':>10}")  # fmt: skip
        for name in SHOWN:
            j, s = gen.NAMES.index(name), gen.scale(name)
            t = {k: s * table[(k, "témoin")][j] for k in RATES}
            n = {k: s * table[(k, "neutre")][j] for k in RATES}
            cells = "".join(f"{np.nanmean(t[k]):8.1f} /{np.nanmean(n[k]):6.1f}" for k in RATES)
            p = [format_p(permutation_test(t[k], t[1], rng)) for k in (2, 4)]
            # écart témoin − neutre : les populations ne sont pas appariées ; on teste le
            # témoin ×k recentré sur son neutre contre le témoin ×1 recentré sur le sien
            q = [format_p(permutation_test(t[k] - np.nanmean(n[k]), t[1] - np.nanmean(n[1]), rng))
                 for k in (2, 4)]  # fmt: skip
            print(f"   {name:17}{cells}{p[0]:>9}{p[1]:>9}{q[0]:>10}{q[1]:>10}")


if __name__ == "__main__":
    main()
