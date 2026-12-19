"""Choix de la durée de l'hiver vide selon le critère du journal (2026-12-19_hiver-vide).

python experiments/hiver_vide/choix.py
python experiments/hiver_vide/choix.py --division 80 100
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

CANDIDATES = (10, 15, 20, 25, 30, 35)
POPS, STEPS, START = 4, 6000, 3000


def one(task):
    division, winter, r = task
    si.configure(winter=winter, vide=True, division=division)
    rng = np.random.default_rng([0, r, winter, 18])  # flux à part, le même pour tout seuil
    vie = si.Vie(si.ci.CORPS.arch.random(rng, 300, si.ci.BOUND), si.REGIMES["saisons"][0], rng,
                 si.mp.RATE, si.ci.BOUND, si.ci.CORPS, par_poids=True)  # fmt: skip
    losses, before, size_summer = [], None, None
    while vie.t < STEPS:
        summer = vie.monde.is_summer(vie.t)
        vie.step()
        if not len(vie):
            return division, winter, r, None, -vie.t  # négatif : pas d'extinction
        if vie.t == START:
            before = {k: vie.counts[k + "_season"].copy() for k in ("agents", "eat", "move")}
        if vie.t > START:
            phase = vie.t % si.YEAR
            if phase == si.SUMMER:  # fin d'un été
                size_summer = len(vie)
            elif phase == 0 and summer is False and size_summer:  # fin d'un hiver entier
                losses.append(1 - len(vie) / size_summer)
    d = {k: vie.counts[k + "_season"] - before[k] for k in ("agents", "eat", "move")}
    rates = {k: d[k] / d["agents"] for k in ("eat", "move")}  # [hiver, été]
    return division, winter, r, (rates, np.mean(losses)), len(vie)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hiver", type=int, nargs="+", default=list(CANDIDATES))
    parser.add_argument("--division", type=int, nargs="+", default=[40])
    args = parser.parse_args()
    for division in args.division:
        choose(division, args.hiver)


def choose(division: int, candidates: list[int]) -> None:
    print(f"\n=== seuil de division {division} ===")
    tasks = [(division, w, r) for w in candidates for r in range(POPS)]
    with Pool(2) as pool:
        results = pool.map(one, tasks)
    chosen = None
    for winter in candidates:
        runs = [res[1:] for res in results if res[1] == winter]
        sizes = [max(n, 0) for *_, n in runs]
        dead = sorted(-n for *_, n in runs if n < 0)
        year = si.SUMMER + winter
        print(f"\nhiver de {winter} pas : effectif final {sizes} ; extinctions {len(dead)}/{POPS}"
              + (f" (pas {dead}, phases {[t % year for t in dead]})" if dead else ""))  # fmt: skip
        alive = [res[2] for res in runs if res[2] is not None]
        if alive:
            eat = np.mean([a[0]["eat"] for a in alive], axis=0)
            move = np.mean([a[0]["move"] for a in alive], axis=0)
            loss = np.mean([a[1] for a in alive])
            print(f"   manger : été {eat[1]:5.1%}, hiver {eat[0]:5.1%} ; "
                  f"bouger : été {move[1]:5.1%}, hiver {move[0]:5.1%} ; "
                  f"perte d'hiver {loss:5.1%}  ({len(alive)} pop.)")  # fmt: skip
        if not dead:
            chosen = winter  # le plus long sans extinction (candidats en ordre croissant)
    print(f"\nseuil {division}, retenu selon le critère : hiver de {chosen} pas")


if __name__ == "__main__":
    main()
