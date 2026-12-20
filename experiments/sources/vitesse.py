"""Vitesse de l'évolution dans le monde à sources, régime sans saisons (journal
2026-12-20_calibrage-court) : variantes de division, de mutation et de sources, 12 populations,
20 ans, moteurs relatifs.

    PYTHONPATH=src python experiments/sources/vitesse.py [V0 V1 …]
"""

from __future__ import annotations

import csv
import importlib.util
import sys
import time
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1] / "saisons_interne" / "run.py"
sys.path.insert(0, str(RUN.parent))
spec = importlib.util.spec_from_file_location("saisons_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)

REG, POPS, YEARS = "sans saisons", 12, 20
REFERENCE = RUN.parent / "out" / (
    "hiver_vide_25_division_100_ete300_impulsion_apport400_rampe1_depart20_perception_relatif"
    "_sources4r4_diffusion0.5_pourriture0.03_dechet0.5_toutmanger.csv"
)
VARIANTES = {  # nom : (réglages de configure, réglages du monde)
    "V0": ({}, {}),
    "V1": ({"division": 50}, {}),
    "V2": ({"taux": 2}, {}),
    "V3": ({"taux": 4}, {}),
    "V4": ({"division": 50, "taux": 2}, {}),
    "S1": ({}, {"sources": 1, "rayon_source": 8}),
    "S2": ({}, {"sources": 1, "rayon_source": 5}),
    "S1V1": ({"division": 50}, {"sources": 1, "rayon_source": 8}),
    # rôle du déchet (journal 2026-12-20_role-dechet) : sans poison, déchet qui ne diffuse pas
    "P0": ({"division": 50}, {"sources": 1, "rayon_source": 8, "poison": 0}),
    "D0": ({"division": 50}, {"sources": 1, "rayon_source": 8, "diffusion_dechet": 0.0}),
    "E5": ({"division": 50, "eat_cost": 5}, {"sources": 1, "rayon_source": 8, "poison": 0}),
}
MESURES = ["dependance_virage", "cycle_visible", "persistance", "distance_source", "effectif_ete",
           "tourner_ete", "dependance", "poison_ete"]  # fmt: skip
PLATEAU = {"dependance_virage": 0.3774, "cycle_visible": 0.8529}  # résultat 44, seconde moitié
DEPART = {"dependance_virage": -0.08, "cycle_visible": 0.2516}


def configure(reglages: dict) -> None:
    base = dict(winter=25, vide=True, division=100, forcage=1, inflow=400, summer=300, rampe=1,
                depart=20, perception=True, relatif=True, sources=4, rayon=4, diffusion=0.5,
                pourriture=0.03, dechet=0.5, tout=True)  # fmt: skip
    run.configure(**(base | reglages))


def task(args):
    name, r = args
    reglages, monde = VARIANTES[name]
    configure(reglages)
    if monde:  # autre géométrie des sources : on remplace le monde du régime
        w, color = run.REGIMES[REG]
        run.REGIMES[REG] = (replace(w, **monde), color)
    return name, r, run.one_population((REG, r, 300, YEARS, 0))[2]


def year_mean(series, names, m, years):
    k = names.index(m)
    return float(np.nanmean(series[:, k, years[0] - 1 : years[1]]))


def reached(series, names, m, frac=0.9):
    """Première année où la moyenne lissée sur 3 ans atteint 90 % du chemin vers le plateau."""
    k = names.index(m)
    curve = np.nanmean(series[:, k], axis=0)
    smooth = np.convolve(curve, np.ones(3) / 3, "same")
    smooth[0], smooth[-1] = curve[0], curve[-1]
    target = DEPART[m] + frac * (PLATEAU[m] - DEPART[m])
    hit = np.nonzero(smooth >= target)[0]
    return int(hit[0] + 1) if len(hit) else None


def main(names):
    configure({})
    cols = list(run.NAMES)
    for name in names:
        start = time.time()
        with Pool(2) as pool:
            out = pool.map(task, [(name, r) for r in range(POPS)])
        series = np.array([s for _, _, s in sorted(out, key=lambda x: x[1])])
        alive = int((~np.isnan(series[:, cols.index("effectif_hiver"), -1])).sum())
        gen = [year_mean(series, cols, "generation", (y, y)) for y in (10, 20)]
        line = f"{name} : {time.time() - start:5.0f} s ; vivantes {alive}/{POPS} ; générations à " \
               f"10 et 20 ans {gen[0]:.0f}, {gen[1]:.0f}"
        for m in MESURES:
            a, b = (year_mean(series, cols, m, y) for y in ((9, 10), (19, 20)))
            line += f"\n   {m:18} 10 ans {a:8.3f} ; 20 ans {b:8.3f}"
            if m in PLATEAU:
                line += f" ; 90 % du plateau à l'année {reached(series, cols, m)}"
        print(line, flush=True)
        if name == "V0" and REFERENCE.exists():  # contrôle : mêmes populations que le résultat 44
            ref = {}
            for row in csv.DictReader(open(REFERENCE)):
                if row["regime"] == REG and int(row["replicate"]) < POPS:
                    ref.setdefault(int(row["replicate"]), []).append(row)
            same = all(
                np.allclose(
                    [float(x["effectif_ete"]) for x in ref[r][:YEARS]],
                    series[r, cols.index("effectif_ete")],
                    equal_nan=True,
                )
                for r in range(POPS)
            )
            print(f"   contrôle : effectifs identiques au résultat 44 sur 20 ans : "
                  f"{'oui' if same else 'NON'}")  # fmt: skip


if __name__ == "__main__":
    main(sys.argv[1:] or list(VARIANTES))
