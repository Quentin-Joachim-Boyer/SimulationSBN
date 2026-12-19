"""Diagnostic : rodage sans saisons, puis saisons (journal 2026-12-19_nourriture-perissable).

python experiments/nourriture_perissable/rodage.py
"""

from __future__ import annotations

from dataclasses import replace
from multiprocessing import Pool

import numpy as np
from choix import si  # noqa: E402  (le module des saisons, déjà chargé par choix)

RHO, POPS = 0.1, 4
RODAGE, STEPS, START = 3000, 9000, 6000
KEYS = ("été", "hiver, 1re moitié", "hiver, 2e moitié", "tous les pas")


def phase_key(t: int) -> str:
    phase = t % si.YEAR
    return "été" if phase < si.SUMMER else "hiver, 1re moitié" if phase < 90 else "hiver, 2e moitié"


def one(task):
    regime, r = task
    si.configure(RHO)
    saisons = si.REGIMES["saisons"][0]
    sans = replace(saisons, summer=None, winter=0)
    assert sans == si.REGIMES["sans saisons"][0]
    rng = np.random.default_rng([0, r, ["rodage puis saisons", "contrôle"].index(regime), 16])
    vie = si.Vie(si.ci.CORPS.arch.random(rng, 300, si.ci.BOUND), sans, rng,
                 si.mp.RATE, si.ci.BOUND, si.ci.CORPS, par_poids=True)  # fmt: skip
    tally = {k: np.zeros(3) for k in KEYS}
    size_rodage = None
    for _ in range(STEPS):
        if vie.t == RODAGE:
            size_rodage = len(vie)
            if regime == "rodage puis saisons":
                vie.monde = saisons  # le pas 3 000 ouvre un été
        key = phase_key(vie.t) if vie.monde.summer else "tous les pas"
        e0, s0, p0 = vie.counts["eat"].sum(), vie.counts["served"], vie.counts["poisoned"]
        vie.step()
        if not len(vie):
            return regime, r, None, size_rodage, -vie.t
        if vie.t > START:
            tally[key] += [vie.counts["eat"].sum() - e0, vie.counts["served"] - s0,
                           vie.counts["poisoned"] - p0]  # fmt: skip
    return regime, r, tally, size_rodage, len(vie)


def main():
    tasks = [(g, r) for g in ("rodage puis saisons", "contrôle") for r in range(POPS)]
    with Pool(2) as pool:
        results = pool.map(one, tasks)
    w = si.ci.TEMOIN
    for regime in ("rodage puis saisons", "contrôle"):
        runs = [res for res in results if res[0] == regime]
        dead = sorted(-n for *_, n in runs if n < 0)
        print(f"\n{regime} (ρ = {RHO:g}) : effectif à la fin du rodage "
              f"{[res[3] for res in runs]}, à la fin {[max(n, 0) for *_, n in runs]}")  # fmt: skip
        if dead:
            print(f"   extinctions {len(dead)}/{POPS} : pas {dead}, "
                  f"phases {[t % si.YEAR for t in dead]}")  # fmt: skip
        alive = [res[2] for res in runs if res[2] is not None]
        for key in KEYS:
            a, s, p = sum(t[key] for t in alive) if alive else (0, 0, 0)
            if a:
                g = w.gain * s / a - w.eat_cost - w.poison * p / a
                print(f"   {key:18} servi {s / a:5.1%}  empoisonné {p / a:4.1%}  gain net {g:+.2f}"
                      f"  ({len(alive)} pop.)")  # fmt: skip


if __name__ == "__main__":
    main()
