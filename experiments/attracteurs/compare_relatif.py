"""Moteurs relatifs (avancer, droite, gauche) contre directions absolues, rampe lente, k = 3,
3 nœuds, arcs de perception (journal 2026-12-20_moteurs-relatifs.md).

    PYTHONPATH=src python experiments/attracteurs/compare_relatif.py

Extinctions (Fisher) ; moyennes des populations vivantes sur la seconde moitié des années,
régime saisons (permutations, moteurs relatifs contre directions absolues) ; mesures de
virage dans les trois régimes ; chiralité par population ; coût d'un pas d'hiver sur les
génotypes finaux ; rythme sur cohorte fixe.
"""

from __future__ import annotations

import importlib.util
import warnings
from pathlib import Path

import numpy as np
from compare import OUT, alive, half, load, value
from compare_n import FRACTION
from scipy.stats import fisher_exact
from suite_k import cohort

from simsbn import attracteurs as att
from simsbn.stats import format_p, permutation_test

STEM = "hiver_vide_25_division_100_ete300_impulsion_apport800_rampe1_depart20_perception"
RULES = {"directions absolues": STEM, "moteurs relatifs": f"{STEM}_relatif"}
REGIMES = ("saisons", "sans saisons", "neutre à saisons")
TURNS = ["tourner_ete", "tourner_hiver", "dependance_virage", "chiralite"]
SHARED = ["effectif_ete", "effectif_hiver", "perte_hiver", "economie_hiver", "manger_ete",
          "manger_hiver", "bouger_ete", "bouger_hiver", "bouger_hiver_moins_ete", "dependance",
          "persistance", "diversite", "boucles", "controle_cerveau", "psbn_cerveau",
          "pc1_po2_poids", "pc2_po1_poids", "arcs_controles", "arcs_aucun", "arcs_tous",
          *att.KINDS, *att.ACTION_KINDS]  # fmt: skip
PERCENT = FRACTION | {"bouger_ete", "bouger_hiver", "arcs_controles", "arcs_aucun",
                      "arcs_tous", *TURNS}  # fmt: skip
HIVER = Path(__file__).resolve().parents[1] / "convergence" / "hiver_possible.py"


def v(x, name):
    if name not in x:
        return np.nan
    return value(x, name) * (100 if name in PERCENT else 1)


def means(pops, m):
    return np.array([np.nanmean([v(x, m) for x in half(pops[r])]) for r in alive(pops)])


def main():
    data = {k: load(OUT / f"{stem}.csv") for k, stem in RULES.items()}
    old, new = data["directions absolues"], data["moteurs relatifs"]
    for k, d in data.items():
        line = f"{k} : extinctions {len(d['saisons']) - len(alive(d['saisons']))}/24"
        for reg in REGIMES[1:]:
            line += f" ; {reg} {len(d[reg]) - len(alive(d[reg]))}"
        print(line)
    a = [len(old["saisons"]) - len(alive(old["saisons"])), len(alive(old["saisons"]))]
    b = [len(new["saisons"]) - len(alive(new["saisons"])), len(alive(new["saisons"]))]
    print(f"Fisher, extinctions : p = {fisher_exact([a, b]).pvalue:.3f}")
    rng = np.random.default_rng([0, 42, 1])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        print("\nseconde moitié, régime saisons : directions absolues, moteurs relatifs, p")
        for m in SHARED:
            x, y = means(old["saisons"], m), means(new["saisons"], m)
            print(f"   {m:24}{np.nanmean(x):9.2f}{np.nanmean(y):9.2f}   "
                  f"{format_p(permutation_test(y, x, rng))}")  # fmt: skip
        print("\npersistance, sans saisons et neutre : directions absolues, moteurs relatifs, p")
        for reg in REGIMES[1:]:
            x, y = means(old[reg], "persistance"), means(new[reg], "persistance")
            print(f"   {reg:24}{np.nanmean(x):9.2f}{np.nanmean(y):9.2f}   "
                  f"{format_p(permutation_test(y, x, rng))}")  # fmt: skip
        print("\nvirages (%), moteurs relatifs : saisons, sans saisons, neutre ; p saisons/neutre")
        for m in TURNS:
            cells = {reg: means(new[reg], m) for reg in REGIMES}
            p = format_p(permutation_test(cells["saisons"], cells["neutre à saisons"], rng))
            print(f"   {m:18}" + "".join(f"{np.nanmean(c):8.1f}" for c in cells.values())
                  + f"   p = {p}")  # fmt: skip
        print("\nchiralité par population (seconde moitié, %), moteurs relatifs")
        for reg in REGIMES:
            c = means(new[reg], "chiralite")
            print(f"   {reg:18} |chiralité| moyenne {np.nanmean(np.abs(c)):5.1f} ; "
                  f"> 50 : {(np.abs(c) > 50).sum()}/{len(c)} ; à droite {(c > 0).sum()}, "
                  f"à gauche {(c < 0).sum()} ; valeurs {np.round(np.sort(c)).astype(int).tolist()}")
        x = np.abs(means(new["saisons"], "chiralite"))
        y = np.abs(means(new["neutre à saisons"], "chiralite"))
        print(f"   |chiralité| saisons contre neutre : p = {format_p(permutation_test(x, y, rng))}")
        print("\nattracteurs et action (%), moteurs relatifs : saisons, sans saisons, neutre")
        for m in [*att.KINDS, *att.ACTION_KINDS]:
            cells = {reg: means(new[reg], m) for reg in REGIMES}
            p = format_p(permutation_test(cells["saisons"], cells["neutre à saisons"], rng))
            print(f"   {m:18}" + "".join(f"{np.nanmean(c):8.1f}" for c in cells.values())
                  + f"   p = {p}")  # fmt: skip
    spec = importlib.util.spec_from_file_location("hiver_possible", HIVER)
    hp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hp)
    print("\ncoût d'un pas d'hiver, génotypes finaux du régime saisons (sur l'attracteur d'hiver)")
    for k, suffix in (("directions absolues", "_perception"),
                      ("moteurs relatifs", "_perception_relatif")):  # fmt: skip
        ev = hp.evolved(suffix, 1)
        cost = 1 + ev["eat"] + ev["dirs"]
        periods = ", ".join(f"{p} : {100 * (ev['period'] == p).mean():.1f} %"
                            for p in np.unique(ev["period"]))  # fmt: skip
        print(f"   {k} ({len(cost)} agents) : manger {ev['eat'].mean():.3f}, moteurs de "
              f"déplacement {ev['dirs'].mean():.2f} par pas, coût {cost.mean():.2f} "
              f"(médiane {np.median(cost):.2f}) ; périodes {periods}")
    print("\nrythme sur cohorte fixe (populations vivantes du régime saisons)")
    for k, stem in RULES.items():
        coh = cohort(stem)
        net = sorted(r for r, (_, amp, _) in coh.items() if amp >= 30)
        drops = sorted(r for r, (_, _, d) in coh.items() if d)
        print(f"   {k} ({len(coh)}) : période 2 nette {len(net)} ; « baisse » {len(drops)} {drops}")


if __name__ == "__main__":
    main()
