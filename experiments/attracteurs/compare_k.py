"""Rampe lente, k = 1, 3, 4, 5 pas internes par pas du milieu (k = 3 : résultat 35).

    python experiments/attracteurs/compare_k.py

Régime saisons : extinctions (Fisher contre k = 3), année par année (perte, économie
d'hiver), puis moyennes des populations vivantes sur la seconde moitié des années
(permutations contre k = 3). Mesures d'attracteurs au k de chaque expérience : régime
saisons contre neutre à saisons, et loi uniforme exacte. Rythme (rythme.py) : nombre de
populations au rythme de période 2 net (amplitude ≥ 30 points).
Journal : journal/2026-12-19_rythme-k.md.
"""

from __future__ import annotations

import warnings

import numpy as np
from compare import OUT, alive, amplitudes, half, load, value
from scipy.stats import fisher_exact

from simsbn import attracteurs as att
from simsbn.stats import format_p, permutation_test

STEM = "hiver_vide_25_division_100_ete300_impulsion_apport800_rampe1_depart20"
KS = {3: STEM, 1: f"{STEM}_k1", 2: f"{STEM}_k2", 4: f"{STEM}_k4", 5: f"{STEM}_k5"}
PERCENT = {"perte_hiver", "economie_hiver", "bouger_hiver_moins_ete", "manger_ete",
           "manger_hiver", "dependance", "diversite", "boucles", "controle_cerveau",
           "psbn_cerveau", "pc1_po2_poids", "pc2_po1_poids", *att.KINDS, *att.ACTION_KINDS,
           "bouger_ete", "bouger_hiver"}  # fmt: skip
SHOWN = ["effectif_ete", "effectif_hiver", "perte_hiver", "economie_hiver", "manger_ete",
         "manger_hiver", "bouger_hiver_moins_ete", "dependance", "diversite", "boucles",
         "controle_cerveau", "psbn_cerveau", "pc1_po2_poids", "pc2_po1_poids",
         *att.KINDS, *att.ACTION_KINDS, "bouger_ete", "bouger_hiver"]  # fmt: skip


def v(x, name):
    return value(x, name) * (100 if name in PERCENT else 1)


def main():
    data = {
        k: load(OUT / f"{stem}.csv") for k, stem in KS.items() if (OUT / f"{stem}.csv").exists()
    }
    sais = {k: d["saisons"] for k, d in data.items()}
    live = {k: alive(p) for k, p in sais.items()}
    for k, pops in sais.items():
        dead = len(pops) - len(live[k])
        line = f"k = {k} : extinctions {dead}/{len(pops)}"
        for other in ("sans saisons", "neutre à saisons"):
            line += f" ; {other} {len(data[k][other]) - len(alive(data[k][other]))}"
        if k != 3:
            ref = len(sais[3]) - len(live[3])
            line += f" ; Fisher contre k = 3 : p = {fisher_exact([[dead, len(pops) - dead], [ref, len(pops) - ref]]).pvalue:.3f}"  # noqa: E501
        print(line)
    for k, pops in sais.items():
        print(
            f"\nk = {k} : année, populations, fin d'été, fin d'hiver, perte, économie, manger hiver"
        )
        for y in range(8):
            rows = [pops[r][y] for r in pops if value(pops[r][y], "effectif_ete") > 0]
            e = np.mean([value(x, "effectif_ete") for x in rows])
            h = np.mean([np.nan_to_num(value(x, "effectif_hiver")) for x in rows])
            eco = np.nanmean([v(x, "economie_hiver") for x in rows])
            eat = np.nanmean([v(x, "manger_hiver") for x in rows])
            print(
                f"   {y + 1} {len(rows):3d} {e:6.0f} {h:6.0f} {1 - h / e:6.1%}{eco:6.1f}{eat:6.1f}"
            )
    rng = np.random.default_rng([0, 37, 1])
    print("\nseconde moitié, moyenne des vivantes (p contre k = 3)")
    print(f"{'':26}" + "".join(f"{'k = ' + str(k):>20}" for k in sais))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for m in SHOWN:
            vals = {k: np.array([np.nanmean([v(x, m) for x in half(p[r])]) for r in live[k]])
                    for k, p in sais.items()}  # fmt: skip
            cells = f"{np.nanmean(vals[3]):20.2f}"
            for k in list(sais)[1:]:
                p = format_p(permutation_test(vals[k], vals[3], rng)) if len(vals[k]) else "n.d."
                cells += f"{np.nanmean(vals[k]):10.2f} ({p:>7})"
            print(f"   {m:23}{cells}")
        print(
            "\nattracteurs au k de chaque expérience : saisons, neutre à saisons, loi uniforme (%)"
        )
        for k, d in data.items():
            law = att.null_law(2, k)
            for m in att.KINDS:
                a = {reg: np.array([np.nanmean([v(x, m) for x in half(d[reg][r])])
                                    for r in alive(d[reg])]) for reg in ("saisons", "neutre à saisons")}  # fmt: skip # noqa: E501
                p = format_p(permutation_test(a["saisons"], a["neutre à saisons"], rng))
                u = f"{100 * law[m]:6.1f}" if m in law else "      "
                s_, n_ = np.nanmean(a["saisons"]), np.nanmean(a["neutre à saisons"])
                print(f"   k = {k} {m:18} {s_:6.1f} {n_:6.1f} {u}   p = {p}")
    print("\nrythme (rythme.py) : populations vivantes au rythme de période 2 net (amplitude ≥ 30)")
    for k, stem in KS.items():
        try:
            amp = amplitudes(stem)
        except FileNotFoundError:
            continue
        net = sorted(r for r, a in amp.items() if a >= 30)
        print(f"   k = {k} : {len(net)} sur {len(amp)} {net}")


if __name__ == "__main__":
    main()
