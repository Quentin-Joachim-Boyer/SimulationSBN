"""Paysage de nourriture autour de la source, avec et sans plafond par case (question de
Quentin, 20 décembre, 20 h 04 ; journal 2026-12-20_signal-hiver). Nourriture moyenne par case
selon la distance au centre de la source, sur les pas 300 à 600 d'un long été, sans agents et
avec 300 agents évolués (S3), sans mutation.

    PYTHONPATH=src python experiments/signal/paysage.py [--plafond 5]
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import memoire  # noqa: E402

from simsbn.monde import Vie  # noqa: E402

run = memoire.run
S3 = (
    "hiver_vide_15_division_100_ete300_impulsion_apport400_manger5_rampe1_depart10_perception"
    "_relatif_sources1r8_diffusion0.5_pourriture0.03_toutmanger_sansdechet_signal_12600pas"
)
RINGS = [(0, 4), (4, 8), (8, 10), (10, 12), (12, 16), (16, 99)]


def profile(world, population, steps=600, start=300) -> tuple[list[float], int]:
    """Nourriture moyenne par case dans chaque anneau, et agents vivants à la fin."""
    rng = np.random.default_rng(0)
    vie = Vie(population, world, rng, 0.0, 2, run.CORPS, par_poids=True)
    vie.cue_world = run.REGIMES["saisons"][0]
    vie.food[:] = 0  # monde vide au départ (sinon, sans plafond, le stock initial domine)
    h, w = world.height, world.width
    yy, xx = np.divmod(np.arange(h * w), w)
    cy, cx = world.source_centers()[0]
    dy = np.minimum(abs(yy - cy), h - abs(yy - cy))
    dx = np.minimum(abs(xx - cx), w - abs(xx - cx))
    dist = np.sqrt(dy**2 + dx**2)
    total = np.zeros(h * w)
    most = 0
    for t in range(steps):
        vie.step()
        most = max(most, len(vie))
        if most > 20_000:  # garde-fou mémoire
            print(f"arrêt au pas {t} : {len(vie)} agents")
            return [np.nan] * len(RINGS), len(vie)
        if t >= start:
            total += vie.food
    total /= steps - start
    return [total[(dist >= a) & (dist < b)].mean() for a, b in RINGS], len(vie)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plafond", type=int, default=5, help="0 : aucun plafond")
    parser.add_argument("--agents", type=int, default=300, help="0 : sans agents")
    args = parser.parse_args()
    memoire.configure(3)
    base = run.REGIMES["saisons"][0]
    world = replace(base, summer=None, hiver_vide=False, hiver_rampe=0, hiver_depart=0,
                    food_cap=args.plafond or 10**6)  # fmt: skip
    data = np.load(run.HERE / "out" / f"{S3}_final.npz")
    keys = [k for k in data.files if k.startswith("saisons|") and k.endswith("|population")]
    pool = np.concatenate([data[k] for k in keys]).astype(np.int64)
    rng = np.random.default_rng(1)
    population = pool[rng.integers(0, len(pool), max(args.agents, 1))]
    if not args.agents:
        population = population * 0  # un agent sans moteur, qui meurt vite
    rings, alive = profile(world, population)
    label = " ".join(f"{a}-{b}: {v:.2f}" for (a, b), v in zip(RINGS, rings, strict=True))
    print(f"plafond {args.plafond or 'aucun'}, agents {args.agents} ({alive} vivants) : {label}")


if __name__ == "__main__":
    main()
