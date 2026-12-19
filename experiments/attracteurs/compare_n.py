"""Rampe lente, k = 3 : cerveau de 3, 4 et 5 nœuds (journal 2026-12-19_cerveau-4-5.md).

    python experiments/attracteurs/compare_n.py

Le cerveau de 3 nœuds est la relance de l'analyse sur k (k = 3, avec les mêmes mesures),
copiée dans ../saisons_interne/out. Régime saisons : extinctions (Fisher contre 3 nœuds),
premières années, puis moyennes des populations vivantes sur la seconde moitié des années
(permutations contre 3 nœuds) ; à chaque taille, régime saisons contre neutre à saisons et
loi uniforme (estimée sur 200 000 cerveaux). Rythme sur cohorte fixe (rythme.py) : rythme de
période 2 net, « compte » (pas 9 à 12 au moins 10 points sous les pas 1 à 4), « baisse »
(pas 17 à 20 au moins 10 points sous les pas 5 à 8).
"""

from __future__ import annotations

import warnings

import numpy as np
from compare import OUT, alive, half, load, value
from scipy.stats import fisher_exact
from suite_k import cohort

from simsbn import attracteurs as att
from simsbn.stats import format_p, permutation_test
from simsbn.structure import exact_brain_kinds, sampled_brain_law

STEM = "hiver_vide_25_division_100_ete300_impulsion_apport800_rampe1_depart20"
NS = {3: STEM, 4: f"{STEM}_cerveau4", 5: f"{STEM}_cerveau5"}
SHARED = ["effectif_ete", "effectif_hiver", "perte_hiver", "economie_hiver", "manger_ete",
          "manger_hiver", "bouger_hiver_moins_ete", "dependance", "diversite", "imagination",
          "boucles", "controle_cerveau", "psbn_cerveau", *att.KINDS, *att.ACTION_KINDS]  # fmt: skip
FRACTION = {"perte_hiver", "economie_hiver", "manger_ete", "manger_hiver",
            "bouger_hiver_moins_ete", "dependance", "diversite", "imagination", "boucles",
            "controle_cerveau", "psbn_cerveau", "pc_poids", "pc1_poids", "pc2_poids",
            "pc3_poids", "pc4_poids", "pc1_po2_poids", "pc2_po1_poids", *att.KINDS,
            *att.ACTION_KINDS}  # fmt: skip


def v(x, name):
    if name not in x:  # mesure ajoutée après la simulation de 3 nœuds
        return np.nan
    return value(x, name) * (100 if name in FRACTION else 1)


def law(n: int) -> dict[str, float]:
    if n == 3:
        out = exact_brain_kinds(2) | att.null_law(2, 3)
    else:
        out = sampled_brain_law(n, 2) | att.sampled_law(2, 3, n)
    return out | att.sampled_action_law(2, 3, n)


def main():
    data = {
        n: load(OUT / f"{stem}.csv") for n, stem in NS.items() if (OUT / f"{stem}.csv").exists()
    }
    sais = {n: d["saisons"] for n, d in data.items()}
    live = {n: alive(p) for n, p in sais.items()}
    for n, d in data.items():
        dead = len(sais[n]) - len(live[n])
        line = f"{n} nœuds : extinctions {dead}/{len(sais[n])}"
        for other in ("sans saisons", "neutre à saisons"):
            line += f" ; {other} {len(d[other]) - len(alive(d[other]))}"
        if n != 3:
            ref = len(sais[3]) - len(live[3])
            p = fisher_exact([[dead, len(sais[n]) - dead], [ref, len(sais[3]) - ref]]).pvalue
            line += f" ; Fisher contre 3 nœuds : p = {p:.3f}"
        print(line)
    for n, pops in sais.items():
        print(f"\n{n} nœuds : année, populations, fin d'été, fin d'hiver, perte, économie, "
              "manger en hiver, cycle visible")  # fmt: skip
        for y in range(8):
            rows = [pops[r][y] for r in pops if value(pops[r][y], "effectif_ete") > 0]
            e = np.mean([value(x, "effectif_ete") for x in rows])
            h = np.mean([np.nan_to_num(value(x, "effectif_hiver")) for x in rows])
            cells = [np.nanmean([v(x, m) for x in rows])
                     for m in ("economie_hiver", "manger_hiver", "cycle_visible")]  # fmt: skip
            print(f"   {y + 1} {len(rows):3d} {e:6.0f} {h:6.0f} {1 - h / e:6.1%}"
                  + "".join(f"{c:7.1f}" for c in cells))  # fmt: skip
    rng = np.random.default_rng([0, 39, 1])
    print("\nseconde moitié, moyenne des vivantes du régime saisons (p contre 3 nœuds)")
    print(f"{'':26}" + "".join(f"{str(n) + ' nœuds':>20}" for n in sais))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for m in SHARED:
            vals = {n: np.array([np.nanmean([v(x, m) for x in half(p[r])]) for r in live[n]])
                    for n, p in sais.items()}  # fmt: skip
            cells = f"{np.nanmean(vals[3]):20.2f}"
            for n in list(sais)[1:]:
                p = format_p(permutation_test(vals[n], vals[3], rng)) if len(vals[n]) else "n.d."
                cells += f"{np.nanmean(vals[n]):10.2f} ({p:>7})"
            print(f"   {m:23}{cells}")
        print("\nà chaque taille : saisons, sans saisons, neutre à saisons, loi uniforme (%)")
        for n, d in data.items():
            u = law(n)
            names = ["controle_cerveau", "psbn_cerveau"]
            names += (
                ["pc1_po2_poids", "pc2_po1_poids"]
                if n == 3
                else ["pc_poids", *[f"pc{s}_poids" for s in range(1, n)]]
            )  # noqa: E501
            names += [*att.KINDS, *att.ACTION_KINDS]
            for m in names:
                a = {reg: np.array([np.nanmean([v(x, m) for x in half(d[reg][r])])
                                    for r in alive(d[reg])])
                     for reg in ("saisons", "sans saisons", "neutre à saisons")}  # fmt: skip
                p = format_p(permutation_test(a["saisons"], a["neutre à saisons"], rng))
                lu = f"{100 * u[m]:6.2f}" if m in u else "      "
                print(f"   {n} {m:18}" + "".join(f"{np.nanmean(a[r]):8.2f}" for r in a)
                      + f"  {lu}   p saisons/neutre = {p}")  # fmt: skip
    print("\nrythme sur cohorte fixe (populations vivantes du régime saisons)")
    for n, stem in NS.items():
        try:
            coh = cohort(stem)
        except FileNotFoundError:
            continue
        net = sorted(r for r, (_, a, _) in coh.items() if a >= 30)
        counts = sorted(
            r for r, (s, _, _) in coh.items() if np.mean(s[1:5]) - np.mean(s[9:13]) >= 10
        )
        drops = sorted(r for r, (_, _, d) in coh.items() if d)
        print(
            f"   {n} nœuds ({len(coh)} populations) : période 2 nette {len(net)} {net} ; "
            f"« compte » {len(counts)} {counts} ; « baisse » {len(drops)} {drops}"
        )
        for r in counts + [r for r in drops if r not in counts]:
            print(f"      pop {r:2d} : " + " ".join(f"{s:3.0f}" for s in coh[r][0]))


if __name__ == "__main__":
    main()
