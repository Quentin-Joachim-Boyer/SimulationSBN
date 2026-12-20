"""Calibrage du monde à sources fixes (journal 2026-12-20_sources-diffusion) : essais courts
sur quatre populations, moteurs relatifs, arcs de perception, rampe lente.

    PYTHONPATH=src python experiments/sources/calibrage.py

Pour chaque variante : effectifs aux pas 50, 300, 600… et distance moyenne à la source la plus
proche à la fin (comparée à celle d'une case tirée au hasard).
"""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1] / "saisons_interne" / "run.py"
sys.path.insert(0, str(RUN.parent))
spec = importlib.util.spec_from_file_location("saisons_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)

FONDATEURS = RUN.parent / "out" / (
    "hiver_vide_25_division_100_ete300_impulsion_apport800_rampe1_depart20_perception_relatif"
    "_final.npz"
)
VARIANTES = [  # (nom, régime, pas, réglages du monde, fondateurs évolués ?)
    ("4 sources r2", "sans saisons", 1200, {}, False),
    ("4 sources r2, déchet 0,5", "sans saisons", 1200, {"diffusion_dechet": 0.5}, False),
    ("4 sources r3", "sans saisons", 1200, {"rayon_source": 3}, False),
    ("fond 50 %", "sans saisons", 1200, {"part_sources": 0.5}, False),
    ("fond 50 %, déchet 0,5", "sans saisons", 1200,
     {"part_sources": 0.5, "diffusion_dechet": 0.5}, False),
    ("fond 25 %, déchet 0,5", "sans saisons", 1200,
     {"part_sources": 0.75, "diffusion_dechet": 0.5}, False),
    ("fondateurs du résultat 42, déchet 0,5", "sans saisons", 1200,
     {"diffusion_dechet": 0.5}, True),
    ("4 sources r4, déchet 0,5", "sans saisons", 1200,
     {"rayon_source": 4, "diffusion_dechet": 0.5}, False),
    ("4 sources r4", "sans saisons", 1200, {"rayon_source": 4}, False),
    ("9 sources r2, déchet 0,5", "sans saisons", 1200,
     {"sources": 9, "diffusion_dechet": 0.5}, False),
    ("4 sources r3, déchet 0,5, tox 40", "sans saisons", 1200,
     {"rayon_source": 3, "diffusion_dechet": 0.5, "tox": 40.0}, False),
    ("4 sources r2, déchet 0,5, tox 80", "sans saisons", 1200,
     {"diffusion_dechet": 0.5, "tox": 80.0}, False),
    ("4 sources r4, déchet 0,5, tox 40", "sans saisons", 2600,
     {"rayon_source": 4, "diffusion_dechet": 0.5, "tox": 40.0}, False),
    ("4 sources r4, déchet 0,5, tox 40", "saisons", 2600,
     {"rayon_source": 4, "diffusion_dechet": 0.5, "tox": 40.0}, False),
]  # fmt: skip


def essai(regime: str, steps: int, reglages: dict, fondateurs: bool, detail: bool = False) -> str:
    run.configure(winter=25, vide=True, division=100, forcage=1, inflow=800, summer=300,
                  rampe=1, depart=20, perception=True, relatif=True, sources=4, rayon=2,
                  diffusion=0.5, pourriture=0.03)  # fmt: skip
    w = replace(run.REGIMES[regime][0], **reglages)
    founders = None
    if fondateurs:
        d = np.load(FONDATEURS)
        founders = np.concatenate([d[k] for k in d.files if k.startswith("saisons|")
                                   and k.endswith("|population") and len(d[k])])  # fmt: skip
    out = []
    for r in range(4):
        vie = run.naissance(regime, r)
        if founders is not None:
            pick = np.random.default_rng(r).integers(0, len(founders), len(vie))
            vie.population = founders[pick].astype(np.int64)
        vie.monde, vie.source = w, w.source_cells()
        sizes = []
        for t in range(1, steps + 1):
            if len(vie):
                vie.step()
            if t % 300 == 0 or t == 50:
                sizes.append(len(vie))
            if t == steps - 300:
                vie.stats()  # remise à zéro : l'activité des 300 derniers pas
        d = w.distance_source(vie.cell).mean() if len(vie) else np.nan
        more = ""
        if detail and len(vie):
            st = vie.stats()
            more = (f", avance {100 * st['bouger_1']:.0f} %, virage {100 * st['tourner_1']:.0f} %"
                    f", servi {100 * st['servies']:.0f} %")
        out.append(f"{'/'.join(map(str, sizes))} (distance {d:.1f}{more})")
    rand = w.distance_source(np.arange(w.cells)).mean()
    return f"[hasard {rand:.1f}, {len(w.source_cells())} cases] " + " ; ".join(out)


if __name__ == "__main__":
    for nom, regime, steps, reglages, fondateurs in VARIANTES:
        print(f"{nom}, {regime} : {essai(regime, steps, reglages, fondateurs)}")
