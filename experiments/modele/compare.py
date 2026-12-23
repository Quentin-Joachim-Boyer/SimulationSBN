"""Résumé d'une série de run.py, et comparaison avec une autre.

Moyenne de la seconde moitié des années, par population vivante à la fin, avec intervalle à
95 % (loi de Student sur les populations) ; tests de permutation sur les populations : saisons
contre sans saisons, génotype contre fantôme (appariés : signes permutés), série A contre B.

    PYTHONPATH=src python experiments/modele/compare.py A [B]

A, B : noms des sorties (sans « .csv ») dans experiments/modele/out.
"""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from simsbn.stats import format_p, permutation_test

OUT = Path(__file__).resolve().parent / "out"
T95 = {n: t for n, t in [(2, 12.71), (3, 4.30), (4, 3.18), (5, 2.78), (6, 2.57), (8, 2.36),
                         (10, 2.26), (15, 2.14), (20, 2.09), (24, 2.07), (30, 2.05)]}  # fmt: skip
TESTEES = ["perte_hiver", "hibernants", "poids_genome", "avance_hiver", "mange_hiver",
           "ecoute_e_ete", "ecoute_e_hiver", "ecoute_h_ete", "ecoute_h_hiver",
           "noeuds_hiver"]  # fmt: skip


def charger(stem: str) -> dict[str, dict[int, list[dict]]]:
    lignes = defaultdict(lambda: defaultdict(list))
    with open(OUT / f"{stem}.csv") as handle:
        for x in csv.DictReader(handle):
            lignes[x["regime"]][int(x["population"])].append(x)
    return lignes


def seconde_moitie(pops, m: str) -> np.ndarray:
    """Moyenne de la seconde moitié des années, par population vivante à la fin."""
    out = []
    for rows in pops.values():
        if not float(rows[-1]["effectif_hiver"]) > 0:
            continue
        x = np.array([float(r[m]) for r in rows[len(rows) // 2 :]])
        out.append(np.nanmean(x) if (~np.isnan(x)).any() else np.nan)
    return np.array(out)


def ic(x: np.ndarray) -> str:
    x = x[~np.isnan(x)]
    if len(x) < 2:
        return f"{x.mean():.3f}" if len(x) else "n.d."
    t = T95[min(T95, key=lambda k: abs(k - len(x)))]
    half = t * x.std(ddof=1) / math.sqrt(len(x))
    return f"{x.mean():.3f} [{x.mean() - half:.3f} ; {x.mean() + half:.3f}]"


def signes(d: np.ndarray, rng, n: int = 20_000) -> float:
    """Test apparié : signes des écarts permutés au hasard."""
    d = d[~np.isnan(d)]
    if len(d) == 0:
        return float("nan")
    flips = rng.choice([-1, 1], size=(n, len(d)))
    return float((1 + (np.abs((flips * d).mean(1)) >= abs(d.mean()) - 1e-12).sum()) / (n + 1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("a")
    parser.add_argument("b", nargs="?")
    args = parser.parse_args()
    rng = np.random.default_rng(0)
    series = {"A": charger(args.a)} | ({"B": charger(args.b)} if args.b else {})
    mesures = None
    for nom, serie in series.items():
        annees = max(len(rows) for pops in serie.values() for rows in pops.values())
        stem = args.a if nom == "A" else args.b
        print(f"\n=== {nom} ({stem}) : {annees} ans ; seconde moitié ===")
        for regime, pops in serie.items():
            mesures = [m for m in next(iter(pops.values()))[0] if m not in
                       ("regime", "population", "annee")]  # fmt: skip
            mortes = sum(not float(rows[-1]["effectif_hiver"]) > 0 for rows in pops.values())
            print(f"-- {regime} : {len(pops)} populations, {mortes} éteintes")
            for m in mesures:
                print(f"   {m:16} {ic(seconde_moitie(pops, m))}")
    a = series["A"]
    print("\n=== Tests (populations) ===")
    for regime in a:
        for m in ("hiberne", "poids", "reflexe_h"):
            if f"{m}_genome" not in next(iter(a[regime].values()))[0]:
                continue  # série d'avant cette mesure
            fantome = seconde_moitie(a[regime], f"{m}_fantome")
            d = seconde_moitie(a[regime], f"{m}_genome") - fantome
            print(f"{m}, génotype − fantôme ({regime}) : {np.nanmean(d):+.3f}, "
                  f"p {format_p(signes(d, rng))}")  # fmt: skip
    colonnes = {nom: set(next(iter(serie["saisons"].values()))[0]) for nom, serie in series.items()}
    for m in TESTEES:
        if m not in colonnes["A"]:
            continue
        p = permutation_test(seconde_moitie(a["saisons"], m), seconde_moitie(a["sans saisons"], m),
                             rng)  # fmt: skip
        ligne = f"{m:16} saisons/sans saisons p {format_p(p)}"
        if "B" in series and m in colonnes["B"]:
            p = permutation_test(seconde_moitie(a["saisons"], m),
                                 seconde_moitie(series["B"]["saisons"], m), rng)  # fmt: skip
            ligne += f"  A/B (saisons) p {format_p(p)}"
        print(ligne)


if __name__ == "__main__":
    main()
