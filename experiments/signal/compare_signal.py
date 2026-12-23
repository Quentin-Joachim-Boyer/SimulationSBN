"""Série du signal d'hiver (journal 2026-12-20_signal-hiver) : moyennes de la seconde moitié
par régime, avec intervalle à 95 % sur les populations, et tests de permutation entre deux
séries (avec et sans signal) et entre régimes d'une même série.

    PYTHONPATH=src python experiments/signal/compare_signal.py AVEC SANS

AVEC, SANS : noms des sorties de run.py (sans « .csv »), dans experiments/saisons_interne/out.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats as st

from simsbn.stats import format_p, permutation_test

OUT = Path(__file__).resolve().parents[1] / "saisons_interne" / "out"
MEASURES = ["effectif_ete", "effectif_hiver", "perte_hiver", "manger_ete", "manger_hiver",
            "bouger_ete", "bouger_hiver", "tourner_ete", "mange_oscille", "dependance_virage",
            "cycle_visible", "multi_attracteurs", "controle_cerveau", "signal_arcs", "verrou",
            "verrou_lu", "verrou_h", "ecoute_e_ete", "ecoute_e_hiver", "ecoute_h_ete",
            "ecoute_h_hiver", "ecoute_signal", "noeuds_ete", "noeuds_hiver"]  # fmt: skip
TESTED = ["effectif_hiver", "perte_hiver", "bouger_hiver", "manger_hiver", "mange_oscille",
          "controle_cerveau", "verrou_lu", "ecoute_h_ete", "ecoute_h_hiver"]  # fmt: skip


def load(stem: str, years: int | None = None) -> dict[str, dict[int, list[dict]]]:
    """Lignes par régime et population ; ``years`` : seulement les premières années."""
    rows = defaultdict(lambda: defaultdict(list))
    with open(OUT / f"{stem}.csv") as handle:
        for x in csv.DictReader(handle):
            rows[x["regime"]][int(x["replicate"])].append(x)
    if years:
        for pops in rows.values():
            for r in pops:
                pops[r] = pops[r][:years]
    return rows


def value(x: dict, name: str) -> float:
    v = x.get(name, "")
    return np.nan if v in ("", "nan", None) else float(v)


def second_half(pops, m: str) -> np.ndarray:
    """Moyenne de la seconde moitié des années, par population vivante à la fin."""
    out = []
    for rows in pops.values():
        if not value(rows[-1], "effectif_hiver") > 0:
            continue
        x = np.array([value(r, m) for r in rows[len(rows) // 2 :]])
        out.append(np.nanmean(x) if (~np.isnan(x)).any() else np.nan)
    return np.array(out)


def ci(x: np.ndarray) -> str:
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return "n.d."
    if len(x) == 1:
        return f"{x[0]:.3f}"
    half = st.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return f"{x.mean():.3f} [{x.mean() - half:.3f} ; {x.mean() + half:.3f}]"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("avec")
    parser.add_argument("sans", nargs="?")
    parser.add_argument("--annees", type=int, help="seulement les premières années de chaque série")
    args = parser.parse_args()
    rng = np.random.default_rng(0)
    runs = {"avec": load(args.avec, args.annees)}
    if args.sans:
        runs["sans"] = load(args.sans, args.annees)
    for name, run in runs.items():
        years = max(len(rows) for pops in run.values() for rows in pops.values())
        print(f"\n=== {name} signal : {years} ans ; seconde moitié ===")
        for regime, pops in run.items():
            n = len(pops)
            dead = sum(not value(rows[-1], "effectif_hiver") > 0 for rows in pops.values())
            print(f"-- {regime} : {n} populations, {dead} éteintes")
            for m in MEASURES:
                x = second_half(pops, m)
                if (~np.isnan(x)).any():
                    print(f"   {m:18} {ci(x)}")
    a = runs["avec"]
    for m in ("verrou_lu", "controle_cerveau"):
        x = second_half(a["saisons"], m)
        print(f"\n{m}, saisons, par population vivante : {' '.join(f'{v:.2f}' for v in x)}")
    print("\n=== Tests (permutation, populations) ===")
    for m in TESTED:
        line = f"{m:18}"
        if "sans saisons" in a:
            p = permutation_test(second_half(a["saisons"], m), second_half(a["sans saisons"], m),
                                 rng)  # fmt: skip
            line += f"  saisons/sans saisons p {format_p(p)}"
        neutral = [k for k in a if k.startswith("neutre")]
        if neutral:
            p = permutation_test(second_half(a["saisons"], m), second_half(a[neutral[0]], m), rng)
            line += f"  saisons/neutre p {format_p(p)}"
        if "sans" in runs:
            b = runs["sans"]
            p = permutation_test(second_half(a["saisons"], m), second_half(b["saisons"], m), rng)
            line += f"  avec/sans signal (saisons) p {format_p(p)}"
        print(line)


if __name__ == "__main__":
    sys.exit(main())
