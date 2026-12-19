"""Part des agents qui mangent selon le nombre exact de pas depuis leur dernier stimulus à 1,
en été et en hiver (analyse décidée après coup, journal 2026-12-19_hiver-impulsion.md).

    python experiments/hiver_vide/rythme.py --impulsion 18 4 0
"""

from __future__ import annotations

import sys
from multiprocessing import Pool

import numpy as np
from memoire import si  # configuré par --impulsion

LAST, MAX = 4000, 16


def one(r: int):
    vie = si.naissance("saisons", r)
    steps = round(20_000 / si.YEAR) * si.YEAR
    eat_j = vie.corps.motors.index("ingérer")
    run: dict[int, int] = {}
    tally = np.zeros((2, MAX + 1, 2))  # (été, hiver) × pas depuis le stimulus × (agents, mangent)
    while vie.t < steps:
        if vie.t >= steps - LAST:
            ids = vie.ident.tolist()
            for k, i in enumerate(ids):
                run[i] = 0 if vie.sensor[k] else run.get(i, 0) + 1
            rr = np.minimum([run[i] for i in ids], MAX)
            s = 0 if vie.monde.is_summer(vie.t) else 1
            np.add.at(tally[s, :, 0], rr, 1)
            np.add.at(tally[s, :, 1], rr, vie.motor[:, eat_j])
        vie.step()
    return r, tally


def main():
    pops = [int(a) for a in sys.argv[1:] if a.isdigit()]
    with Pool(2) as pool:
        results = pool.map(one, pops)
    for r, tally in results:
        for s, label in ((1, "hiver"), (0, "été  ")):
            n, e = tally[s, :, 0], tally[s, :, 1]
            cells = " ".join(
                f"{100 * e[k] / n[k]:3.0f}" if n[k] > 30 else "  ." for k in range(MAX + 1)
            )
            print(f"pop {r:2d} {label} {cells}")
    print("pas depuis le dernier stimulus : " + " ".join(f"{k:3d}" for k in range(MAX + 1)))


if __name__ == "__main__":
    main()
