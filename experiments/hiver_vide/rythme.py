"""Part des agents qui mangent selon le nombre exact de pas depuis leur dernier stimulus à 1,
en été et en hiver, populations vivantes de l'hiver vide (journaux 2026-12-19_hiver-impulsion
et 2026-12-19_couts).

    python experiments/hiver_vide/rythme.py --impulsion [--manger 2] [--bouger 2] [pop ...]

Sans liste de populations : toutes les populations vivantes à la fin. Lecture fixée d'avance
(journal des coûts), sur des fenêtres de longueur paire pour ne pas dépendre de la parité :
« compte » si la part qui mange en hiver aux pas 9 à 12 est inférieure d'au moins 10 points
à celle des pas 1 à 4.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location(
    "saisons_interne_run", HERE.parent / "saisons_interne" / "run.py"
)
si = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(si)

parser = argparse.ArgumentParser()
parser.add_argument("pops", type=int, nargs="*")
parser.add_argument("--impulsion", action="store_true")
parser.add_argument("--manger", type=int, default=1)
parser.add_argument("--bouger", type=int, default=1)
parser.add_argument("--cap", type=int, default=5)
parser.add_argument("--apport", type=float, default=200.0)
parser.add_argument("--hiver", type=int, default=14)
ARGS = parser.parse_args()
si.configure(winter=ARGS.hiver, vide=True, division=100, forcage=1 if ARGS.impulsion else None,
             eat_cost=ARGS.manger, move_cost=ARGS.bouger, cap=ARGS.cap,
             inflow=ARGS.apport)  # fmt: skip
LAST, MAX = 4000, max(16, ARGS.hiver + 2)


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
    pops = ARGS.pops
    if not pops:
        steps = round(20_000 / si.YEAR) * si.YEAR
        rows = csv.DictReader(open(HERE.parent / "saisons_interne" / "out" / f"{si.STEM}.csv"))
        pops = [int(x["replicate"]) for x in rows if x["regime"] == "saisons"
                and x["year_end"] == str(steps) and x["effectif_hiver"] not in ("", "nan")
                and float(x["effectif_hiver"]) > 0]  # fmt: skip
    with Pool(2) as pool:
        results = pool.map(one, pops)
    counting = 0
    for r, tally in results:
        for s, label in ((1, "hiver"), (0, "été  ")):
            n, e = tally[s, :, 0], tally[s, :, 1]
            share = 100 * e / np.maximum(n, 1)
            cells = " ".join(f"{share[k]:3.0f}" if n[k] > 30 else "  ." for k in range(MAX + 1))
            extra = ""
            if s == 1:
                early, late = share[1:5].mean(), share[9:13].mean()
                counts = late <= early - 10
                counting += counts
                extra = (
                    f"   pas 1-4 {early:4.0f} ; 9-12 {late:4.0f} : {'compte' if counts else '—'}"
                )
                if ARGS.hiver >= 24:  # rapporté sans test (journal 2026-12-19_hiver-long)
                    extra += f" ; 21-24 {share[21:25].mean():4.0f}"
            print(f"pop {r:2d} {label} {cells}{extra}")
    print("pas depuis le dernier stimulus : " + " ".join(f"{k:3d}" for k in range(MAX + 1)))
    print(f"« compte » (hiver, pas 9 à 12 au moins 10 points sous les pas 1 à 4) : "
          f"{counting} populations sur {len(results)}")  # fmt: skip


if __name__ == "__main__":
    main()
