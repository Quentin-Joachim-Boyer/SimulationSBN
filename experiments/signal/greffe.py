"""Greffe d'un verrou d'hiver (quatrième nœud f) sur les génotypes évolués du résultat 49
(journal 2026-12-20_signal-hiver) : seuls, puis en compétition avec les mêmes génotypes sans
verrou. Sans mutation.

    PYTHONPATH=src python experiments/signal/greffe.py [--competition]
"""

from __future__ import annotations

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plafond  # noqa: E402

from simsbn.monde import Vie  # noqa: E402

run = plafond.run
YEARS, POPS, N = 10, 6, 300
F, GO, RIGHT, LEFT = 5, 7, 8, 9  # cerveau 2 à 5 (f = 5), moteurs 6 à 9
OLD = [0, 2, 3, 4, 6, 7, 8, 9]  # e, cerveau du résultat 49, moteurs ; h (1) sans arcs
E = 4 * 2 + 1  # arcs de perception ±E, E = n·B + 1 (7 à 3 nœuds, 9 à 4)


def configure():
    plafond.configure()
    run.configure(winter=15, vide=True, division=100, forcage=1, eat_cost=5, inflow=400,
                  summer=300, rampe=1, depart=10, perception=True, relatif=True, sources=1,
                  rayon=8, diffusion=0.5, pourriture=0.03, tout=True, sans_dechet=True,
                  signal=True, cerveau=4)  # fmt: skip


def graft(pick: np.ndarray, latch: bool) -> np.ndarray:
    out = np.zeros((len(pick), 10, 10), dtype=np.int64)
    out[np.ix_(range(len(pick)), OLD, OLD)] = pick
    out[:, 0] = np.sign(out[:, 0]) * E  # mêmes arcs e → cerveau, à la nouvelle valeur de E
    if latch:
        out[:, F, F] = 2  # f s'entretient
        out[:, 1, F], out[:, 0, F] = E, -E  # le signal l'allume, un repas l'éteint
        out[:, F, [GO, RIGHT, LEFT]] = -2  # f retient le mouvement
    return out


def picks(rng, size):
    configure()
    return plafond.evolved(rng)[:size][:, [0, 2, 3, 4, 5, 6, 7, 8]][:, :, [0, 2, 3, 4, 5, 6, 7, 8]]


def life(population, rng):
    vie = Vie(population, run.REGIMES["saisons"][0], rng, 0.0, 2, run.CORPS, par_poids=True)
    vie.cue_world = run.REGIMES["saisons"][0]
    return vie


def alone(args):
    latch, r = args
    rng = np.random.default_rng([2026, 12, 20, 7, r])
    population = graft(picks(rng, N), latch)
    return latch, r, run.live_years(life(population, rng), 0, YEARS)


def duel(r):
    rng = np.random.default_rng([2026, 12, 20, 8, r])
    pick = picks(rng, N // 2)
    vie = life(np.concatenate([graft(pick, True), graft(pick, False)]), rng)
    share = []
    for year in range(YEARS):
        run.live_years(vie, year, 1)
        share.append((vie.population[:, F, F] == 2).mean() if len(vie) else np.nan)
    return share


def main():
    configure()
    cols = list(run.NAMES)
    with Pool(2) as pool:
        out = pool.map(alone, [(k, r) for k in (False, True) for r in range(POPS)])
    for latch in (False, True):
        series = np.array([s for k, _, s in sorted(out, key=lambda x: x[1]) if k == latch])
        last = np.nan_to_num(series[:, cols.index("effectif_hiver"), -1])
        line = f"{'greffés' if latch else 'témoins'} : extinctions {(last == 0).sum()}/{POPS}"
        live = series[last > 0][:, :, 5:]
        for m in ("effectif_ete", "effectif_hiver", "perte_hiver", "manger_ete", "manger_hiver",
                  "bouger_ete", "bouger_hiver", "verrou_lu"):  # fmt: skip
            line += f"\n   {m:16} {np.nanmean(live[:, cols.index(m)]):8.3f}"
        print(line, flush=True)


def competition():
    with Pool(2) as pool:
        rows = np.array(pool.map(duel, range(POPS)))
    print("greffés contre témoins : part des greffés par année (6 populations)")
    print("   moyenne", " ".join(f"{v:.2f}" for v in np.nanmean(rows, axis=0)))
    print("   fin    ", " ".join(f"{v:.2f}" for v in rows[:, -1]))


if __name__ == "__main__":
    competition() if "--competition" in sys.argv else main()
