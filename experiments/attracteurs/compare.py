"""Attracteurs de la face « stimulus absent » des génotypes évolués (résultats 31, 34, 35).

    python experiments/attracteurs/compare.py

Lit ../saisons_interne/out/<stem>.csv (relancés avec les mesures d'attracteurs) et
../hiver_vide/out/rythme_<stem>.txt (sortie de rythme.py). Pour chaque expérience :
moyenne des populations vivantes sur la seconde moitié des années, régime saisons contre
neutre à saisons et contre sans saisons (permutations), loi uniforme exacte. Puis, sur les
populations vivantes du régime saisons des trois expériences : ``oscille`` à la dernière
année contre l'amplitude du rythme de période 2 (corrélation de Spearman).
Journal : journal/2026-12-19_attracteurs.md.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from simsbn import attracteurs as att
from simsbn.stats import format_p, permutation_test

HERE = Path(__file__).parent
OUT = HERE.parent / "saisons_interne" / "out"
RYTHME = HERE.parent / "hiver_vide" / "out"
BASE = "hiver_vide_25_division_100_ete300_impulsion_apport800"
EXPERIENCES = {"résultat 31": BASE, "résultat 34": f"{BASE}_rampe5",
               "résultat 35": f"{BASE}_rampe1_depart20"}  # fmt: skip
REGIMES = ["saisons", "neutre à saisons", "sans saisons"]
GENOTYPE = ["cycle_absent", "cycle_visible", "multi_attracteurs"]


def load(path: Path) -> dict[str, dict[int, list[dict]]]:
    rows = defaultdict(lambda: defaultdict(list))
    for x in csv.DictReader(open(path)):
        rows[x["regime"]][int(x["replicate"])].append(x)
    return rows


def value(x: dict, name: str) -> float:
    v = x[name]
    return np.nan if v in ("", "nan") else float(v)


def alive(pops) -> list[int]:
    return [r for r, rows in pops.items() if value(rows[-1], "effectif_hiver") > 0]


def half(rows: list[dict]) -> list[dict]:
    return rows[len(rows) // 2 :]


def amplitudes(stem: str) -> dict[int, float]:
    """Amplitude du rythme de période 2 de chaque population, lue dans la sortie de rythme.py."""
    out = {}
    for line in open(RYTHME / f"rythme_{stem}.txt"):
        m = re.match(r"pop\s+(\d+) hiver .*amplitude\s+(\d+)", line)
        if m:
            out[int(m.group(1))] = float(m.group(2))
    return out


def main(k: int = 3):
    law = att.null_law(2, k)
    rng = np.random.default_rng([0, 36, 1])
    pairs = []  # (oscille, amplitude) des populations vivantes du régime saisons
    for name, stem in EXPERIENCES.items():
        data = load(OUT / f"{stem}.csv")
        print(f"\n{name} ({stem}) : seconde moitié, moyenne des vivantes (%)")
        print(f"{'':20}" + "".join(f"{r:>18}" for r in REGIMES) + f"{'loi uniforme':>14}"
              + f"{'p neutre':>11}{'p sans':>11}")  # fmt: skip
        for m in [*GENOTYPE, "oscille"]:
            v = {}
            for regime in REGIMES:
                pops = data[regime]
                v[regime] = np.array([np.nanmean([value(x, m) for x in half(pops[r])])
                                      for r in alive(pops)])  # fmt: skip
            cells = "".join(f"{100 * np.nanmean(v[r]):18.1f}" for r in REGIMES)
            cells += f"{100 * law[m]:14.1f}" if m in law else f"{'':14}"
            for other in ("neutre à saisons", "sans saisons"):
                cells += f"{format_p(permutation_test(v['saisons'], v[other], rng)):>11}"
            print(f"   {m:17}{cells}")
        pops = data["saisons"]
        amp = amplitudes(stem)
        for r in alive(pops):
            if r in amp:
                pairs.append((name, r, value(pops[r][-1], "oscille"), amp[r]))
    print("\npopulations vivantes du régime saisons : oscille (dernière année) et amplitude")
    for name, r, osc, a in sorted(pairs, key=lambda p: -p[3]):
        print(f"   {name}, pop {r:2d} : oscille {100 * osc:5.1f} %, amplitude {a:3.0f}")
    osc = np.array([p[2] for p in pairs])
    amp = np.array([p[3] for p in pairs])
    rho, p = spearmanr(osc, amp)
    print(f"Spearman (n = {len(pairs)}) : rho = {rho:.2f}, p = {p:.2g}")
    net = amp >= 30
    print(f"rythme net (amplitude ≥ 30) : {net.sum()} populations, dont {np.sum(osc[net] >= 0.5)} "
          f"avec oscille ≥ 50 % ; oscille moyen {100 * osc[net].mean():.0f} % contre "
          f"{100 * osc[~net].mean():.0f} % pour les autres")  # fmt: skip


if __name__ == "__main__":
    main(*map(int, sys.argv[1:]))
