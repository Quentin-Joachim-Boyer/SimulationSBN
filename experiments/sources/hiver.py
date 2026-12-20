"""Longueur de l'hiver dans le monde à une source, division à 50 (journal
2026-12-20_source-unique) : régime saisons, moteurs relatifs, 12 populations, 20 ans.

    PYTHONPATH=src python experiments/sources/hiver.py [8 10 12 15 25/100 …]
"""

from __future__ import annotations

import sys
import time
from dataclasses import replace
from multiprocessing import Pool

import numpy as np
from vitesse import run, year_mean

REG, POPS, YEARS = "saisons", 12, 20


def configure(winter: int, division: int = 50) -> None:
    run.configure(winter=winter, vide=True, division=division, forcage=1, inflow=400, summer=300,
                  rampe=1, depart=max(1, winter - 5), perception=True, relatif=True, sources=1,
                  rayon=8, diffusion=0.5, pourriture=0.03, dechet=0.5, tout=True)  # fmt: skip


def task(args):
    winter, division, poison, r = args
    configure(winter, division)
    if poison is not None:  # rôle du déchet : autre coût d'un empoisonnement
        w, color = run.REGIMES[REG]
        run.REGIMES[REG] = (replace(w, poison=poison), color)
    return r, run.one_population((REG, r, 300, YEARS, 0))[2]


def main(cases):
    for winter, division, poison in cases:
        configure(winter, division)
        cols = list(run.NAMES)
        start = time.time()
        with Pool(2) as pool:
            out = pool.map(task, [(winter, division, poison, r) for r in range(POPS)])
        series = np.array([s for _, s in sorted(out, key=lambda x: x[0])])
        last = series[:, cols.index("effectif_hiver"), -1]
        alive = ~np.isnan(last) & (np.nan_to_num(last) > 0)
        line = (f"hiver {winter} pas, division {division}, poison {4 if poison is None else poison}"
                f" ({time.time() - start:.0f} s) : "
                f"extinctions {(~alive).sum()}/{POPS}")
        if alive.any():
            live = series[alive]
            for m in ("effectif_ete", "effectif_hiver", "perte_hiver", "mange_oscille",
                      "cycle_visible", "dependance_virage", "persistance", "poison_ete",
                      "poison_hiver", "manger_hiver"):  # fmt: skip
                line += f"\n   {m:18} {year_mean(live, cols, m, (11, 20)):8.3f}"
        print(line, flush=True)


if __name__ == "__main__":
    # arguments : hiver[/division[/poison]], par exemple 8 10 25/100 8/50/0
    cases = []
    for a in sys.argv[1:]:
        parts = [int(x) for x in a.split("/")]
        cases.append((parts[0], parts[1] if len(parts) > 1 else 50,
                      parts[2] if len(parts) > 2 else None))  # fmt: skip
    main(cases or [(8, 50, None), (10, 50, None), (12, 50, None), (15, 50, None)])
