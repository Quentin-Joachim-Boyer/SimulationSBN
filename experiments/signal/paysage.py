"""Paysage de nourriture autour de la source, avec et sans plafond par case (question de
Quentin, 20 décembre, 20 h 04 ; journal 2026-12-20_signal-hiver). Nourriture moyenne par case
selon la distance au centre de la source, sur les pas 300 à 600 d'un long été, sans agents et
avec 300 agents évolués (S3), sans mutation.

    PYTHONPATH=src python experiments/signal/paysage.py
"""

import sys
from dataclasses import replace

import numpy as np

sys.path.insert(0, "experiments/signal")
import memoire

from simsbn.monde import Vie

memoire.configure(3)
run = memoire.run
P = "hiver_vide_15_division_100_ete300_impulsion_apport400_manger5_rampe1_depart10_perception_relatif_sources1r8_diffusion0.5_pourriture0.03_toutmanger_sansdechet_signal_12600pas"
d = np.load(run.HERE / "out" / f"{P}_final.npz")
pool = np.concatenate(
    [d[k] for k in d.files if k.startswith("saisons|") and k.endswith("|population")]
).astype(np.int64)
base = run.REGIMES["saisons"][0]
flat = replace(base, summer=None, hiver_vide=False, hiver_rampe=0, hiver_depart=0)  # un long été
centers = base.source_centers()
H, W = base.height, base.width
yy, xx = np.divmod(np.arange(H * W), W)
cy, cx = centers[0]
dy = np.minimum(abs(yy - cy), H - abs(yy - cy))
dx = np.minimum(abs(xx - cx), W - abs(xx - cx))
dist = np.sqrt(dy**2 + dx**2)
rings = [(0, 4), (4, 8), (8, 10), (10, 12), (12, 16), (16, 99)]
for cap in (5, 10**6):
    for with_agents in (False, True):
        w = replace(flat, food_cap=cap)
        rng = np.random.default_rng(0)
        pop = pool[rng.integers(0, len(pool), 300 if with_agents else 1)]
        v = Vie(pop, w, rng, 0.0, 2, run.CORPS, par_poids=True)
        v.cue_world = base
        if not with_agents:
            v.energy[:] = 0  # pas d'agent : il meurt au premier pas
        acc = np.zeros(H * W)
        n = 0
        served = []
        meals = []
        for t in range(600):
            before = v.energy.copy() if len(v) else None
            v.step()
            if t >= 300:
                acc += v.food
                n += 1
        prof = [acc[(dist >= a) & (dist < b)].mean() / n for a, b in rings]
        print(
            f"plafond {cap if cap < 1000 else 'aucun':>5}, {'avec agents' if with_agents else 'sans agents'} ({len(v):3d} vivants) : "
            + "  ".join(f"d {a}-{b}: {p:7.2f}" for (a, b), p in zip(rings, prof))
        )
