"""Fin de l'analyse sur k (journal 2026-12-19_rythme-k-suite.md).

    python experiments/attracteurs/suite_k.py

1. Les relances (k = 1, 3, 4, 5) sont-elles identiques aux simulations d'avant (copies dans
   le dossier donné par AVANT) sur les colonnes communes ?
2. Mesures de l'action dans le neutre, contre la loi uniforme.
3. Lien action–rythme : `mange_p2` (dernière année) contre l'amplitude du rythme de
   période 2 sur la cohorte fixe (rythme.py), populations vivantes du régime saisons, k
   réunis ; part de repas `mange_part` contre la part qui mange aux pas 5 à 20 de la cohorte.
4. Cohorte fixe : « baisse » par k.
5. k = 4 : cycle visible aux années 1 et 2, populations qui s'éteignent contre survivantes.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

import numpy as np
from compare import OUT, RYTHME, alive, load, value
from scipy.stats import spearmanr

from simsbn import attracteurs as att
from simsbn.stats import format_p, permutation_test

AVANT = Path("/home/claude/patches/avant_k")
STEM = "hiver_vide_25_division_100_ete300_impulsion_apport800_rampe1_depart20"
KS = {3: STEM, 1: f"{STEM}_k1", 2: f"{STEM}_k2", 4: f"{STEM}_k4", 5: f"{STEM}_k5"}


def cohort(stem: str) -> dict[int, tuple[list[float], float, bool]]:
    """Profil de la cohorte (parts, pas 0 à 24), amplitude et « baisse », par population."""
    out = {}
    for line in open(RYTHME / f"rythme_{stem}.txt"):
        m = re.match(r"pop\s+(\d+) cohorte \((\d+) suites\) (.*?)\s+pas 5-8", line)
        if m:
            shares = [float(v) for v in m.group(3).split()]
            amp = float(re.search(r"amplitude\s+(\d+)", line).group(1))
            out[int(m.group(1))] = (shares, amp, "baisse" in line.split("17-20")[1])
    return out


def identical(stem: str) -> str:
    old_path = AVANT / f"{stem}.csv"
    if not old_path.exists():
        return "pas de simulation d'avant"
    old = list(csv.DictReader(open(old_path)))
    new = list(csv.DictReader(open(OUT / f"{stem}.csv")))
    cols = [c for c in old[0] if c in new[0]]
    diff = sum(1 for a, b in zip(old, new, strict=True) for c in cols if a[c] != b[c])
    return f"{len(old)} lignes, {len(cols)} colonnes communes, {diff} cellules différentes"


def main():
    print("1. relances")
    for k, stem in KS.items():
        print(f"   k = {k} : {identical(stem)}")
    print("\n2. mesures de l'action, neutre à saisons (seconde moitié) contre loi uniforme (%)")
    for k, stem in KS.items():
        pops = load(OUT / f"{stem}.csv")["neutre à saisons"]
        law = att.sampled_action_law(2, k, 3)
        cells = []
        for m in att.ACTION_KINDS:
            v = np.nanmean([np.nanmean([value(x, m) for x in rows[len(rows) // 2 :]])
                            for r, rows in pops.items() if r in alive(pops)])  # fmt: skip
            cells.append(f"{m} {100 * v:5.1f} ({100 * law[m]:4.1f})")
        print(f"   k = {k} : " + " ; ".join(cells))
    print("\n3. lien action–rythme (populations vivantes du régime saisons)")
    rows_out = []
    for k, stem in KS.items():
        pops = load(OUT / f"{stem}.csv")["saisons"]
        coh = cohort(stem)
        for r in alive(pops):
            if r not in coh:
                continue
            shares, amp, _ = coh[r]
            last = pops[r][-1]
            rows_out.append((k, r, value(last, "mange_p2"), amp, value(last, "mange_part"),
                             np.mean(shares[5:21]) / 100, value(last, "mange_p3")))  # fmt: skip
    p2 = np.array([x[2] for x in rows_out])
    amp = np.array([x[3] for x in rows_out])
    rho, p = spearmanr(p2, amp)
    print(f"   Spearman mange_p2 / amplitude sur la cohorte (n = {len(rows_out)}) : "
          f"rho = {rho:.2f}, p = {p:.2g}")  # fmt: skip
    for k in KS:
        sub = [x for x in rows_out if x[0] == k]
        if sub:
            rho_k = (
                spearmanr([x[2] for x in sub], [x[3] for x in sub])[0] if len(sub) > 3 else np.nan
            )
            print(f"      k = {k} : n = {len(sub)}, rho = {rho_k:.2f}")
    net = [x for x in rows_out if x[3] >= 30]
    bad = [(x[0], x[1], round(100 * x[2])) for x in net if x[2] < 0.5]
    print(f"   amplitude ≥ 30 sur la cohorte : {len(net)} populations ; mange_p2 < 50 % : {bad}")
    diff = np.array([abs(x[4] - x[5]) for x in rows_out])
    print(f"   |mange_part − part de la cohorte (pas 5 à 20)| < 10 points : "
          f"{np.sum(diff < 0.10)} sur {len(diff)} ({100 * np.mean(diff < 0.10):.0f} %) ; "
          f"écart médian {100 * np.median(diff):.1f} points")  # fmt: skip
    for x in sorted(rows_out, key=lambda x: -abs(x[4] - x[5]))[:6]:
        print(f"      k = {x[0]}, pop {x[1]:2d} : mange_part {100 * x[4]:5.1f}, cohorte "
              f"{100 * x[5]:5.1f}, p2 {100 * x[2]:5.1f}, p3 {100 * x[6]:5.1f}")  # fmt: skip
    print("\n4. cohorte fixe : « baisse » (pas 17-20 au moins 10 points sous les pas 5-8)")
    for k, stem in KS.items():
        coh = cohort(stem)
        drops = sorted(r for r, (_, _, d) in coh.items() if d)
        print(f"   k = {k} : {len(drops)} sur {len(coh)} {drops}")
    print("\n5. k = 4 : cycle visible aux années 1 et 2 (%), éteintes contre survivantes")
    pops = load(OUT / f"{KS[4]}.csv")["saisons"]
    live = set(alive(pops))
    early = {r: np.nanmean([value(rows[y], "cycle_visible") for y in (0, 1)])
             for r, rows in pops.items()}  # fmt: skip
    dead = np.array([v for r, v in early.items() if r not in live])
    surv = np.array([v for r, v in early.items() if r in live])
    p = permutation_test(dead, surv, np.random.default_rng([0, 38, 1]))
    print(f"   éteintes ({len(dead)}) : {100 * np.nanmean(dead):.1f} ; survivantes ({len(surv)}) : "
          f"{100 * np.nanmean(surv):.1f} ; p = {format_p(p)}")  # fmt: skip
    for k in (3, 4, 2):
        pk = load(OUT / f"{KS[k]}.csv")["saisons"]
        series = [np.nanmean([value(rows[y], "cycle_visible") for r, rows in pk.items()
                              if y < len(rows) and value(rows[y], "effectif_ete") > 0])
                  for y in range(6)]  # fmt: skip
        print(
            f"   k = {k}, cycle visible années 1 à 6 (populations vivantes) : "
            + " ".join(f"{100 * s:4.0f}" for s in series)
        )


if __name__ == "__main__":
    main()
