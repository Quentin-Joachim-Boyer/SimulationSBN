"""Test du plafond du signal d'hiver (journal 2026-12-20_signal-hiver) : l'agent pluripotent
construit à la main (une PC d'un nœud, une PO de deux), le même sans PC, et les génotypes
évolués du résultat 49, dans le monde simplifié avec signal, sans mutation.

    PYTHONPATH=src python experiments/signal/plafond.py
"""

from __future__ import annotations

import importlib.util
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RUN = Path(__file__).resolve().parents[1] / "saisons_interne" / "run.py"
sys.path.insert(0, str(RUN.parent))
spec = importlib.util.spec_from_file_location("saisons_run", RUN)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)

from simsbn.monde import Vie  # noqa: E402

EVOLVED = (
    RUN.parent
    / "out"
    / (
        "hiver_vide_15_division_100_ete300_impulsion_apport400_manger5_rampe1_depart10_perception"
        "_relatif_sources1r8_diffusion0.5_pourriture0.03_toutmanger_sansdechet_18900pas_final.npz"
    )
)
YEARS, POPS, N = 10, 6, 300
E, F, A, B = 0, 2, 3, 4  # entrées e (0) et h (1), cerveau f, a, b
EAT, GO, RIGHT = 5, 6, 7


def configure():
    run.configure(winter=15, vide=True, division=100, forcage=1, eat_cost=5, inflow=400,
                  summer=300, rampe=1, depart=10, perception=True, relatif=True, sources=1,
                  rayon=8, diffusion=0.5, pourriture=0.03, tout=True, sans_dechet=True,
                  signal=True)  # fmt: skip


def hand_built(with_control: bool) -> np.ndarray:
    w = np.zeros((9, 9), dtype=np.int64)
    w[F, F] = 2  # f s'entretient : nœud de contrôle
    w[B, A] = w[A, B] = 1  # a lit b, b lit a : battement de période 2
    w[E, F], w[1, F] = -7, 7  # un repas éteint f, le signal d'hiver l'allume
    w[E, A], w[E, B] = -7, 7  # un repas remet le battement en phase
    w[A, EAT] = 1  # manger quand a est allumé
    w[B, GO] = w[B, RIGHT] = 1  # tourner et avancer quand b est allumé…
    if with_control:
        w[F, GO] = w[F, RIGHT] = -1  # … sauf l'hiver (f allumé)
    return w


def evolved(rng) -> np.ndarray:
    data = np.load(EVOLVED)
    pops = [data[k] for k in data.files if k.startswith("saisons|") and k.endswith("|population")]
    pool = np.concatenate([p for p in pops if len(p)]).astype(np.int64)
    pick = pool[rng.integers(0, len(pool), N)]
    out = np.zeros((N, 9, 9), dtype=np.int64)
    old = [0, 2, 3, 4, 5, 6, 7, 8]  # e, cerveau, moteurs ; h (ligne 1) sans arcs
    out[np.ix_(range(N), old, old)] = pick
    return out


def task(args):
    name, r = args
    configure()
    rng = np.random.default_rng([2026, 12, 20, r])
    if name == "D évolués (résultat 49)":
        population = evolved(rng)
    else:
        population = np.repeat(hand_built(name.startswith("A"))[None], N, axis=0)
    vie = Vie(population, run.REGIMES["saisons"][0], rng, 0.0, 2, run.CORPS, par_poids=True)
    vie.cue_world = run.REGIMES["saisons"][0]
    if name != "D évolués (résultat 49)":
        vie.brain[:] = [0, 0, 1]  # le battement est lancé
    return name, r, run.live_years(vie, 0, YEARS)


def main():
    configure()
    cols = list(run.NAMES)
    names = ["A pluripotent (PC f)", "B sans PC", "D évolués (résultat 49)"]
    with Pool(2) as pool:
        out = pool.map(task, [(n, r) for n in names for r in range(POPS)])
    for name in names:
        series = np.array([s for n, _, s in sorted(out, key=lambda x: x[1]) if n == name])
        last = series[:, cols.index("effectif_hiver"), -1]
        alive = ~np.isnan(last) & (np.nan_to_num(last) > 0)
        line = f"{name} : extinctions {(~alive).sum()}/{POPS}"
        if alive.any():
            live = series[alive][:, :, 5:]  # années 6 à 10
            for m in ("effectif_ete", "effectif_hiver", "perte_hiver", "manger_hiver",
                      "bouger_hiver", "tourner_hiver", "bouger_ete", "tourner_ete",
                      "dependance_virage", "verrou"):  # fmt: skip
                if m in cols:
                    line += f"\n   {m:18} {np.nanmean(live[:, cols.index(m)]):8.3f}"
        print(line, flush=True)


def duel(args):
    rival, r = args
    configure()
    rng = np.random.default_rng([2026, 12, 20, 99, r])
    a = hand_built(True)
    if rival == "D":
        other = evolved(rng)[: N // 2]
    else:
        other = np.repeat(hand_built(False)[None], N // 2, 0)
    population = np.concatenate([np.repeat(a[None], N // 2, 0), other])
    vie = Vie(population, run.REGIMES["saisons"][0], rng, 0.0, 2, run.CORPS, par_poids=True)
    vie.cue_world = run.REGIMES["saisons"][0]
    vie.brain[: N // 2] = [0, 0, 1]  # le battement de A est lancé
    if rival == "B":
        vie.brain[N // 2 :] = [0, 0, 1]
    share = []
    for year in range(YEARS):
        run.live_years(vie, year, 1)
        is_a = (vie.population == a).all(axis=(1, 2))
        share.append(is_a.mean() if len(vie) else np.nan)
    return rival, r, share


def competition():
    with Pool(2) as pool:
        out = pool.map(duel, [(k, r) for k in ("B", "D") for r in range(POPS)])
    for rival in ("B", "D"):
        rows = np.array([s for k, _, s in sorted(out, key=lambda x: x[1]) if k == rival])
        print(f"A contre {rival} : part de A par année (6 populations)")
        print("   moyenne", " ".join(f"{v:.2f}" for v in np.nanmean(rows, axis=0)))
        print("   fin    ", " ".join(f"{v:.2f}" for v in rows[:, -1]))


if __name__ == "__main__":
    competition() if "--competition" in sys.argv else main()
