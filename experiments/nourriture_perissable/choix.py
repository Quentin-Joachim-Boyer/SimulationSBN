"""Choix de la pourriture ρ selon le critère du journal (2026-12-19_nourriture-perissable).

python experiments/nourriture_perissable/choix.py
python experiments/nourriture_perissable/choix.py --rho 0.06 0.07 0.08 0.09
"""

from __future__ import annotations

import argparse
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

CANDIDATES = (0.05, 0.1, 0.2)
# Ordre de mesure : l'indice fixe le flux de nombres aléatoires de chaque valeur
# (0,05, 0,1, 0,2 : première mesure ; 0,06 à 0,09 : valeurs intermédiaires).
STREAMS = (*CANDIDATES, 0.06, 0.07, 0.08, 0.09)
POPS, STEPS, START = 4, 6000, 3000


def one(task):
    rho, r = task
    si.configure(rho)
    rng = np.random.default_rng([0, r, STREAMS.index(rho), 15])  # flux à part
    vie = si.Vie(si.ci.CORPS.arch.random(rng, 300, si.ci.BOUND), si.REGIMES["saisons"][0], rng,
                 si.mp.RATE, si.ci.BOUND, si.ci.CORPS, par_poids=True)  # fmt: skip
    tally = {k: np.zeros(3) for k in ("été", "hiver, 1re moitié", "hiver, 2e moitié")}
    for _ in range(STEPS):
        phase = vie.t % si.YEAR
        e0, s0, p0 = vie.counts["eat"].sum(), vie.counts["served"], vie.counts["poisoned"]
        vie.step()
        if not len(vie):
            return rho, r, None, -vie.t  # négatif : pas d'extinction
        if vie.t > START:
            key = (
                "été"
                if phase < si.SUMMER
                else "hiver, 1re moitié"
                if phase < 90
                else "hiver, 2e moitié"
            )
            tally[key] += [vie.counts["eat"].sum() - e0, vie.counts["served"] - s0,
                           vie.counts["poisoned"] - p0]  # fmt: skip
    return rho, r, tally, len(vie)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rho", type=float, nargs="+", default=list(CANDIDATES))
    candidates = parser.parse_args().rho
    tasks = [(rho, r) for rho in candidates for r in range(POPS)]
    with Pool(2) as pool:
        results = pool.map(one, tasks)
    w = si.ci.TEMOIN
    chosen = None
    for rho in candidates:
        runs = [(t, n) for g, _, t, n in results if g == rho]
        sizes = [max(n, 0) for _, n in runs]
        dead = sorted(-n for _, n in runs if n < 0)
        print(f"\nρ = {rho:g} : effectif final {sizes} ; extinctions {len(dead)}/{POPS}"
              + (f" (pas {dead})" if dead else ""))  # fmt: skip
        if any(t is None for t, _ in runs):
            continue
        gains = {}
        for key in runs[0][0]:
            a, s, p = sum(t[key] for t, _ in runs)
            gains[key] = w.gain * s / a - w.eat_cost - w.poison * p / a
            print(
                f"   {key:18} servi {s / a:5.1%}  empoisonné {p / a:5.1%}  "
                f"gain net {gains[key]:+.2f}"
            )
        if chosen is None and gains["été"] > 0 and gains["hiver, 2e moitié"] < 0:
            chosen = rho
    print(f"\nretenu selon le critère : ρ = {chosen}")


if __name__ == "__main__":
    main()
