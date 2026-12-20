"""Arcs de perception −E, 0, +E contre l'ancienne règle (arc unique e → s), rampe lente, k = 3,
3 nœuds (journal 2026-12-20_perception-arcs.md).

    python experiments/attracteurs/compare_perception.py

Régime saisons : extinctions (Fisher), moyennes des populations vivantes sur la seconde
moitié des années (permutations, nouvelle règle contre ancienne) ; à chaque règle, régime
saisons contre neutre à saisons ; mesures des arcs contre leur loi exacte ; motifs d'arcs
sur les populations finales ; rythme sur cohorte fixe.
"""

from __future__ import annotations

import warnings
from collections import Counter

import numpy as np
from compare import OUT, alive, half, load, value
from compare_n import FRACTION
from scipy.stats import fisher_exact
from suite_k import cohort

from simsbn import attracteurs as att
from simsbn.stats import format_p, permutation_test

STEM = "hiver_vide_25_division_100_ete300_impulsion_apport800_rampe1_depart20"
RULES = {"ancienne règle": STEM, "arcs de perception": f"{STEM}_perception"}
ARCS = ["arcs_controles", "arcs_aucun", "arcs_tous", "arcs_positifs"]
LAW = {"arcs_controles": 2 / 3, "arcs_aucun": 1 / 27, "arcs_tous": 8 / 27, "arcs_positifs": 1 / 2}
SHARED = ["effectif_ete", "effectif_hiver", "perte_hiver", "economie_hiver", "manger_ete",
          "manger_hiver", "bouger_ete", "bouger_hiver", "bouger_hiver_moins_ete", "dependance",
          "persistance", "diversite", "boucles", "controle_cerveau", "psbn_cerveau",
          "pc1_po2_poids", "pc2_po1_poids", *att.KINDS, *att.ACTION_KINDS]  # fmt: skip
PERCENT = FRACTION | set(ARCS) | {"bouger_ete", "bouger_hiver"}


def v(x, name):
    if name not in x:
        return np.nan
    return value(x, name) * (100 if name in PERCENT else 1)


def means(pops, m):
    return np.array([np.nanmean([v(x, m) for x in half(pops[r])]) for r in alive(pops)])


def main():
    data = {k: load(OUT / f"{stem}.csv") for k, stem in RULES.items()}
    old, new = data["ancienne règle"], data["arcs de perception"]
    for k, d in data.items():
        line = f"{k} : extinctions {len(d['saisons']) - len(alive(d['saisons']))}/24"
        for reg in ("sans saisons", "neutre à saisons"):
            line += f" ; {reg} {len(d[reg]) - len(alive(d[reg]))}"
        print(line)
    a = [len(old["saisons"]) - len(alive(old["saisons"])), len(alive(old["saisons"]))]
    b = [len(new["saisons"]) - len(alive(new["saisons"])), len(alive(new["saisons"]))]
    print(f"Fisher, extinctions : p = {fisher_exact([a, b]).pvalue:.3f}")
    rng = np.random.default_rng([0, 40, 1])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        print("\nseconde moitié, régime saisons : ancienne règle, arcs de perception, p")
        for m in SHARED:
            x, y = means(old["saisons"], m), means(new["saisons"], m)
            print(f"   {m:24}{np.nanmean(x):9.2f}{np.nanmean(y):9.2f}   "
                  f"{format_p(permutation_test(y, x, rng))}")  # fmt: skip
        print("\narcs de perception (%) : saisons, sans saisons, neutre, loi ; p saisons/neutre")
        for m in ARCS:
            cells = {
                reg: means(new[reg], m) for reg in ("saisons", "sans saisons", "neutre à saisons")
            }
            p = format_p(permutation_test(cells["saisons"], cells["neutre à saisons"], rng))
            print(f"   {m:16}" + "".join(f"{np.nanmean(c):8.1f}" for c in cells.values())
                  + f"{100 * LAW[m]:8.1f}   p = {p}")  # fmt: skip
        print("\nattracteurs et action (%), arcs de perception : saisons, sans saisons, neutre")
        for m in [*att.KINDS, *att.ACTION_KINDS]:
            cells = {
                reg: means(new[reg], m) for reg in ("saisons", "sans saisons", "neutre à saisons")
            }
            p = format_p(permutation_test(cells["saisons"], cells["neutre à saisons"], rng))
            print(
                f"   {m:18}"
                + "".join(f"{np.nanmean(c):8.1f}" for c in cells.values())
                + f"   p = {p}"
            )
    print("\nmotifs d'arcs (e → c1, c2, c3) dans les populations finales")
    final = np.load(OUT / f"{RULES['arcs de perception']}_final.npz")
    for reg in ("saisons", "sans saisons", "neutre à saisons"):
        pats, per_pop_neg = Counter(), []
        for key in final.files:
            if key.startswith(f"{reg}|") and key.endswith("|population"):
                P = final[key]
                if not len(P):
                    continue
                arcs = np.sign(P[:, 0, 1:4])
                pats.update(map(tuple, arcs.tolist()))
                per_pop_neg.append(np.mean((arcs == -1).all(axis=1)))
        total = sum(pats.values())
        top = ", ".join(f"{''.join('+' if s > 0 else '−' if s < 0 else '0' for s in p)} "
                        f"{100 * c / total:.1f} %" for p, c in pats.most_common(6))  # fmt: skip
        neg = pats.get((-1, -1, -1), 0) / total
        print(
            f"   {reg} ({total} agents) : trois arcs −E {100 * neg:.2f} % (moyenne par "
            f"population {100 * np.mean(per_pop_neg):.2f} %) ; motifs les plus fréquents : {top}"
        )
    print("\nrythme sur cohorte fixe (populations vivantes du régime saisons)")
    for k, stem in RULES.items():
        coh = cohort(stem)
        net = sorted(r for r, (_, amp, _) in coh.items() if amp >= 30)
        drops = sorted(r for r, (_, _, d) in coh.items() if d)
        print(f"   {k} ({len(coh)}) : période 2 nette {len(net)} ; « baisse » {len(drops)} {drops}")


if __name__ == "__main__":
    main()
