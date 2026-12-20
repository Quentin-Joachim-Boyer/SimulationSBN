"""Part des agents qui mangent selon le nombre exact de pas depuis leur dernier stimulus à 1,
en été et en hiver, populations vivantes de l'hiver vide (journaux 2026-12-19_hiver-impulsion
et 2026-12-19_couts).

    python experiments/hiver_vide/rythme.py --impulsion [--manger 2] [--bouger 2] [pop ...]

Sans liste de populations : toutes les populations vivantes à la fin. Lecture fixée d'avance
(journal des coûts), sur des fenêtres de longueur paire pour ne pas dépendre de la parité :
« compte » si la part qui mange en hiver aux pas 9 à 12 est inférieure d'au moins 10 points
à celle des pas 1 à 4.

Cohorte fixe (journal 2026-12-19_rythme-k-suite) : la lecture ci-dessus mélange des agents
qui meurent en cours de route ; sa baisse peut venir de qui meurt, pas de ce que fait chaque
agent. La lecture « cohorte » ne garde que les suites sans stimulus qui atteignent COHORT pas
avec l'agent vivant (et commencées dans la fenêtre relevée) : chaque pas depuis le stimulus
y compte les mêmes agents. Lecture : « baisse » si la part qui mange aux pas 17 à 20 est
inférieure d'au moins 10 points à celle des pas 5 à 8 (les deux fenêtres après le plus long
transitoire possible d'un cerveau de 3 nœuds à k ≥ 2).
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
parser.add_argument("--ete", type=int, default=80)
parser.add_argument("--taux", type=int, default=1)
parser.add_argument("--premier-ete", type=int, default=0)
parser.add_argument("--rampe", type=int, default=0)
parser.add_argument("--depart", type=int, default=0)
parser.add_argument("--ticks", type=int, default=3)
parser.add_argument("--cerveau", type=int, default=3)
parser.add_argument("--perception", action="store_true")
parser.add_argument("--relatif", action="store_true")
parser.add_argument("--sources", type=int, default=0)
parser.add_argument("--rayon", type=int, default=2)
parser.add_argument("--diffusion", type=float, default=0.0)
parser.add_argument("--pourriture", type=float, default=0.0)
parser.add_argument("--dechet", type=float, default=0.0)
parser.add_argument("--tout-manger", action="store_true")
parser.add_argument("--regime", default="saisons", help="régime lu (saisons ou sans saisons)")
parser.add_argument("--years", type=int, default=0, help="durée de la simulation lue, en années")
parser.add_argument("--division", type=int, default=100)
parser.add_argument("--sans-dechet", action="store_true")
ARGS = parser.parse_args()
si.configure(winter=ARGS.hiver, vide=True, division=ARGS.division,
             forcage=1 if ARGS.impulsion else None,
             eat_cost=ARGS.manger, move_cost=ARGS.bouger, cap=ARGS.cap,
             inflow=ARGS.apport, summer=ARGS.ete, taux=ARGS.taux,
             premier=ARGS.premier_ete, rampe=ARGS.rampe, depart=ARGS.depart,
             ticks=ARGS.ticks, cerveau=ARGS.cerveau,
             perception=ARGS.perception, relatif=ARGS.relatif, sources=ARGS.sources,
             rayon=ARGS.rayon, diffusion=ARGS.diffusion, pourriture=ARGS.pourriture,
             dechet=ARGS.dechet, tout=ARGS.tout_manger,
             sans_dechet=ARGS.sans_dechet)  # fmt: skip
LAST, MAX = 4000, max(16, ARGS.hiver + 2)
COHORT = 24  # longueur des suites sans stimulus gardées dans la cohorte


def one(r: int):
    vie = si.naissance(ARGS.regime, r)
    steps = si.year_end((ARGS.years or round(20_000 / si.YEAR)) - 1)
    eat_j = vie.corps.motors.index("ingérer")
    motors = vie.corps.motors
    turn_j = [motors.index(m) for m in ("droite", "gauche") if m in motors]
    move_j = [j for j, m in enumerate(motors) if m != "ingérer" and j not in turn_j]
    # moteurs relatifs : (agents, virage net, avance) par pas depuis le stimulus, en été
    ways = np.zeros((MAX + 1, 3))
    run: dict[int, int] = {}
    tally = np.zeros((2, MAX + 1, 2))  # (été, hiver) × pas depuis le stimulus × (agents, mangent)
    cohort = np.zeros((COHORT + 1, 2))  # pas depuis le stimulus × (suites, mangent)
    pending: dict[int, list[int]] = {}  # suite en cours de chaque agent, pas encore gardée
    while vie.t < steps:
        if vie.t >= steps - LAST:
            ids = vie.ident.tolist()
            for k, i in enumerate(ids):
                run[i] = 0 if vie.sensor[k] else run.get(i, 0) + 1
            rr = np.minimum([run[i] for i in ids], MAX)
            s = 0 if vie.monde.is_summer(vie.t) else 1
            np.add.at(tally[s, :, 0], rr, 1)
            np.add.at(tally[s, :, 1], rr, vie.motor[:, eat_j])
            if s == 0 and turn_j:
                net = vie.motor[:, turn_j[0]] != vie.motor[:, turn_j[-1]]  # un seul virage
                np.add.at(ways[:, 0], rr, 1)
                np.add.at(ways[:, 1], rr, net)
                np.add.at(ways[:, 2], rr, vie.motor[:, move_j].any(axis=1))
            alive = set(ids)
            for i in [i for i in pending if i not in alive]:  # mort ou division : suite perdue
                del pending[i]
            for k, i in enumerate(ids):
                if run[i] == 0:
                    pending[i] = [int(vie.motor[k, eat_j])]
                elif i in pending:
                    pending[i].append(int(vie.motor[k, eat_j]))
                    if run[i] == COHORT:  # la suite est gardée : mêmes agents à chaque pas
                        cohort[:, 0] += 1
                        cohort[:, 1] += pending.pop(i)
        vie.step()
    return r, tally, cohort, ways


def main():
    pops = ARGS.pops
    if not pops:
        steps = si.year_end((ARGS.years or round(20_000 / si.YEAR)) - 1)
        stem = si.STEM
        if ARGS.years and ARGS.years != round(20_000 / si.YEAR):  # simulation d'une autre durée
            stem += f"_{ARGS.years * si.YEAR}pas"
        rows = csv.DictReader(open(HERE.parent / "saisons_interne" / "out" / f"{stem}.csv"))
        pops = [int(x["replicate"]) for x in rows if x["regime"] == ARGS.regime
                and x["year_end"] == str(steps) and x["effectif_hiver"] not in ("", "nan")
                and float(x["effectif_hiver"]) > 0]  # fmt: skip
    with Pool(2) as pool:
        results = pool.map(one, pops)
    counting, counting_late, rhythm, drops = 0, 0, [], 0
    for r, tally, cohort, ways in results:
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
                if ARGS.hiver >= 24:  # « compte tard » (journal 2026-12-19_ete-long)
                    tard = share[21:25].mean()
                    late_counts = tard <= early - 10
                    counting_late += late_counts
                    extra += f" ; 21-24 {tard:4.0f} : {'compte tard' if late_counts else '—'}"
                amplitude = abs(share[2:9:2].mean() - share[1:9:2].mean())  # pairs - impairs
                rhythm.append(amplitude)
                extra += f" ; amplitude {amplitude:3.0f}"
            print(f"pop {r:2d} {label} {cells}{extra}")
        n, e = cohort[:, 0], cohort[:, 1]
        share = 100 * e / np.maximum(n, 1)
        if n[0] >= 30:
            early, late = share[5:9].mean(), share[17:21].mean()
            drop = late <= early - 10
            drops += drop
            amp = abs(share[2:9:2].mean() - share[1:9:2].mean())
            cells = " ".join(f"{v:3.0f}" for v in share)
            print(
                f"pop {r:2d} cohorte ({int(n[0])} suites) {cells}   pas 5-8 {early:4.0f} ; "
                f"17-20 {late:4.0f} : {'baisse' if drop else '—'} ; amplitude {amp:3.0f}"
            )
        else:
            print(f"pop {r:2d} cohorte : {int(n[0])} suites seulement")
        if ways[:, 0].sum():  # moteurs relatifs : virages et avances selon le temps sans repas
            n = ways[:, 0]
            for col, label in ((1, "virage"), (2, "avance")):
                share = 100 * ways[:, col] / np.maximum(n, 1)
                cells = " ".join(f"{share[k]:3.0f}" if n[k] > 30 else "  ." for k in range(MAX + 1))
                print(f"pop {r:2d} {label} été {cells}")
    print("pas depuis le dernier stimulus : " + " ".join(f"{k:3d}" for k in range(MAX + 1)))
    print(f"« compte » (hiver, pas 9 à 12 au moins 10 points sous les pas 1 à 4) : "
          f"{counting} populations sur {len(results)}")  # fmt: skip
    if ARGS.hiver >= 24:
        print(f"« compte tard » (pas 21 à 24 au moins 10 points sous les pas 1 à 4) : "
              f"{counting_late} sur {len(results)}")  # fmt: skip
    print(f"amplitude du rythme (pas 1 à 8, pairs moins impairs) inférieure à 30 points : "
          f"{sum(a < 30 for a in rhythm)} sur {len(results)}")  # fmt: skip
    print(f"cohorte fixe : « baisse » (pas 17 à 20 au moins 10 points sous les pas 5 à 8) : "
          f"{drops} sur {len(results)}")  # fmt: skip


if __name__ == "__main__":
    main()
