"""Réflexe ou mémoire ? Part des agents qui mangent selon le nombre de pas depuis leur dernier
stimulus à 1, dans les populations survivantes de l'hiver vide (journal/2026-12-19_hiver-vide.md).

    python experiments/hiver_vide/memoire.py
    python experiments/hiver_vide/memoire.py --years 1064    # simulation prolongée
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location(
    "saisons_interne_run", HERE.parent / "saisons_interne" / "run.py"
)
si = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(si)
si.configure(winter=14, vide=True, division=100)
if "--impulsion" in sys.argv:  # perception en impulsion (journal 2026-12-19_hiver-impulsion)
    si.configure(winter=14, vide=True, division=100, forcage=1)

LAST = 2000
BINS = [(0, 0, "0"), (1, 2, "1 à 2"), (3, 5, "3 à 5"), (6, 10, "6 à 10"), (11, 10**9, "> 10")]


def one(task):
    r, steps = task
    vie = si.naissance("saisons", r)
    eat_j = vie.corps.motors.index("ingérer")
    run: dict[int, int] = {}  # agent -> pas depuis son dernier stimulus à 1
    tally = np.zeros((2, len(BINS), 2))  # (toutes saisons, hiver seul) × classe × (agents, mangent)
    while vie.t < steps:
        if vie.t >= steps - LAST:
            idents = vie.ident.tolist()
            for k, ident in enumerate(idents):
                run[ident] = 0 if vie.sensor[k] else run.get(ident, 0) + 1
            runs = np.array([run[i] for i in idents])
            eats = vie.motor[:, eat_j]
            winter = not vie.monde.is_summer(vie.t)
            for b, (lo, hi, _) in enumerate(BINS):
                sel = (runs >= lo) & (runs <= hi)
                tally[0, b] += [sel.sum(), eats[sel].sum()]
                if winter:  # mêmes agents d'une classe à l'autre (presque aucun mort)
                    tally[1, b] += [sel.sum(), eats[sel].sum()]
        vie.step()
    return r, len(vie), tally


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--years", type=int, default=round(20_000 / si.YEAR))
    parser.add_argument("--impulsion", action="store_true", help="perception en impulsion")
    steps = parser.parse_args().years * si.YEAR
    stem = si.STEM + (f"_{steps}pas" if steps != round(20_000 / si.YEAR) * si.YEAR else "")
    rows = list(csv.DictReader(open(HERE.parent / "saisons_interne" / "out" / f"{stem}.csv")))
    final = {int(x["replicate"]): x for x in rows
             if x["regime"] == "saisons" and x["year_end"] == str(steps)}  # fmt: skip
    alive = [r for r, x in sorted(final.items()) if x["effectif_hiver"] not in ("", "nan")]
    with Pool(2) as pool:
        results = pool.map(one, [(r, steps) for r in alive])
    for season in (0, 1):
        show(results, final, season)


def show(results, final, season):
    print("\n" + ("toutes saisons" if season == 0 else "hiver seulement (vérification après coup)"))
    print("pop  économie  effectif   part qui mange selon les pas depuis le dernier stimulus à 1")
    print(" " * 26 + "".join(f"{label:>10}" for *_, label in BINS) + "     lecture")
    for r, size, both in results:
        tally = both[season]
        x = final[r]
        assert size == int(float(x["effectif_hiver"])), "population rejouée différente"
        economy = 100 * float(x["economie_hiver"])
        share = 100 * tally[:, 1] / np.maximum(tally[:, 0], 1)
        drop = share[1] - share[4]
        reading = "compte" if drop >= 10 else "réflexe" if abs(drop) < 10 else "monte"
        cells = "".join(
            f"{v:9.0f}%" if n else f"{'—':>10}" for v, n in zip(share, tally[:, 0], strict=True)
        )
        print(f"{r:3d}  {economy:7.1f}  {size:7d}   {cells}     {reading} ({drop:+.0f})")
    print("(économie : dernière année ; nombres d'agents par classe en bas)")
    for r, _, both in results:
        print(f"{r:3d}" + " " * 23 + "".join(f"{int(n):10d}" for n in both[season][:, 0]))


if __name__ == "__main__":
    main()
