"""Longueur de l'hiver dans le monde à une source, division à 50 (journal
2026-12-20_source-unique) : régime saisons, moteurs relatifs, 12 populations, 20 ans.

    PYTHONPATH=src python experiments/sources/hiver.py [8 10 12 15]
"""

from __future__ import annotations

import sys
import time
from multiprocessing import Pool

import numpy as np
from vitesse import run, year_mean

REG, POPS, YEARS = "saisons", 12, 20


def configure(winter: int) -> None:
    run.configure(winter=winter, vide=True, division=50, forcage=1, inflow=400, summer=300,
                  rampe=1, depart=max(1, winter - 5), perception=True, relatif=True, sources=1,
                  rayon=8, diffusion=0.5, pourriture=0.03, dechet=0.5, tout=True)  # fmt: skip


def task(args):
    winter, r = args
    configure(winter)
    return r, run.one_population((REG, r, 300, YEARS, 0))[2]


def main(winters):
    for winter in winters:
        configure(winter)
        cols = list(run.NAMES)
        start = time.time()
        with Pool(2) as pool:
            out = pool.map(task, [(winter, r) for r in range(POPS)])
        series = np.array([s for _, s in sorted(out, key=lambda x: x[0])])
        last = series[:, cols.index("effectif_hiver"), -1]
        alive = ~np.isnan(last) & (np.nan_to_num(last) > 0)
        line = f"hiver {winter} pas ({time.time() - start:.0f} s) : extinctions {(~alive).sum()}/{POPS}"
        if alive.any():
            live = series[alive]
            for m in ("effectif_ete", "effectif_hiver", "perte_hiver", "mange_oscille",
                      "cycle_visible", "dependance_virage", "persistance"):  # fmt: skip
                line += f"\n   {m:18} {year_mean(live, cols, m, (11, 20)):8.3f}"
        print(line, flush=True)


if __name__ == "__main__":
    main([int(w) for w in sys.argv[1:]] or [8, 10, 12, 15])
