"""Capteur dans le cerveau : témoin de la nouvelle version, contre le neutre.

    python experiments/capteur_interne/run.py    # écrit out/capteur_interne.png et .csv

Règle : SIMULATION.md, section 15. Protocole et hypothèses :
journal/2026-12-19_capteur-interne.md.
"""

from __future__ import annotations

import argparse
import csv
import warnings
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from simsbn.monde import Corps, Monde, Vie
from simsbn.stats import format_p, permutation_test
from simsbn.structure import (
    CERVEAU_KINDS,
    CerveauClassifier,
    exact_brain_kinds,
    exact_structural_parts,
)
from simsbn.viz import BLUE, INK, MUTED, apply_style

HERE = Path(__file__).parent
BOUND = 2
CORPS = Corps(("ingérer", "nord", "sud", "est", "ouest"), ticks=3, capteur_interne=True)
TEMOIN = Monde(divide_at=40)
REGIMES = {"témoin": TEMOIN, "neutre": replace(TEMOIN, neutral=True)}
ACTIVITY = ["naissances", "morts", "manger_0", "manger_1", "bouger_0", "bouger_1",
            "dependance", "persistance", "servies", "empoisonnees"]  # fmt: skip
EXTRA = ["effectif", "nourriture", "dechet", "imagination"]
NAMES = [*EXTRA, *ACTIVITY, *CERVEAU_KINDS]
PERCENT = {"imagination", "manger_0", "manger_1", "bouger_0", "bouger_1", "dependance",
           "servies", "empoisonnees", *CERVEAU_KINDS}  # fmt: skip
TESTED = ["effectif", "bouger_0", "bouger_1", "dependance", "persistance", "imagination",
          *CERVEAU_KINDS]  # fmt: skip
PANELS = [  # (mesure, titre, unité, loi uniforme ou None)
    ("effectif", "Effectif", "agents vivants", None),
    ("dependance", "Dépendance au stimulus", "points", None),
    ("persistance", "Persistance du déplacement", "cosinus", None),
    ("imagination", "Le cerveau peut allumer le capteur", "%", "imagination"),
    ("pc1_po2_poids", "PC de 1 nœud (poids)", "%", "pc1_po2_poids"),
    ("pc2_po1_poids", "PC de 2 nœuds (poids)", "%", "pc2_po1_poids"),
    ("controle_cerveau", "PTBN (stimulus absent)", "%", "controle_cerveau"),
    ("psbn_cerveau", "PSBN (stimulus absent)", "%", "psbn_cerveau"),
]
_classify = CerveauClassifier()  # un par processus


def imagination(population: np.ndarray, n: int = 3) -> float:
    """Part des agents dont un autre nœud du cerveau (c1, c2, …) peut allumer le capteur sans
    stimulus (poids > 0). ``n`` : nœuds du cerveau."""
    return float((population[:, 1:n, 0] > 0).any(axis=1).mean())


def boucles(population: np.ndarray, n: int = 3) -> float:
    """Part des nœuds du cerveau (s, c1, c2, …) qui ont une boucle positive sur eux-mêmes : un
    nœud allumé tend à le rester (une mémoire possible). Loi uniforme : BOUND / (2 BOUND + 1)."""
    return float((np.diagonal(population[:, :n, :n], axis1=1, axis2=2) > 0).mean())


def null_law() -> dict[str, float]:
    """Loi uniforme des mesures de structure, poids dans [-BOUND, BOUND]."""
    positive = BOUND / (2 * BOUND + 1)
    return (
        exact_brain_kinds(BOUND)
        | exact_structural_parts(BOUND)
        | {"imagination": 1 - (1 - positive) ** 2, "boucles": positive}
    )


def one_population(task):
    regime, r, pop, steps, every, mu, seed = task
    rng = np.random.default_rng([seed, r, list(REGIMES).index(regime), 10])
    vie = Vie(CORPS.arch.random(rng, pop, BOUND), REGIMES[regime], rng, mu, BOUND, CORPS)
    series = np.full((len(NAMES), steps // every), np.nan)
    for k in range(steps // every):
        for _ in range(every):
            if len(vie):
                vie.step()
        if not len(vie):
            series[0, k:] = 0
            break
        stats = vie.stats()
        series[: len(EXTRA), k] = [
            len(vie), vie.food.mean(), vie.waste.mean(), imagination(vie.population)
        ]  # fmt: skip
        series[len(EXTRA) : len(EXTRA) + len(ACTIVITY), k] = [stats[n] for n in ACTIVITY]
        series[-len(CERVEAU_KINDS) :, k] = _classify(vie.population)
    return regime, r, series, len(vie)


def scale(name):
    return 100 if name in PERCENT else 1


def figure(per_pop, null, path, suptitle):
    """Une valeur par population (seconde moitié) et par régime ; trait : la moyenne."""
    import matplotlib.pyplot as plt

    apply_style()
    fig, axes = plt.subplots(2, 4, figsize=(15, 7), layout="constrained")
    names = list(REGIMES)
    jitter = np.random.default_rng(0).uniform(-0.18, 0.18, size=200)
    for ax, (measure, title, unit, law) in zip(axes.flat, PANELS, strict=True):
        m = NAMES.index(measure)
        for i, regime in enumerate(names):
            values = scale(measure) * per_pop[regime][m]
            values = values[~np.isnan(values)]
            color = BLUE if regime == "témoin" else MUTED
            ax.scatter(i + jitter[: len(values)], values, s=16, color=color, alpha=0.6,
                       linewidths=0)  # fmt: skip
            if len(values):
                ax.plot([i - 0.3, i + 0.3], [values.mean()] * 2, color=INK, linewidth=2)
        if law is not None:
            ax.axhline(100 * null[law], color=INK, linewidth=1, linestyle=(0, (1, 2)))
            ax.text(-0.45, 100 * null[law], "loi uniforme", color=MUTED, fontsize=8,
                    va="bottom", ha="left")  # fmt: skip
        if unit == "points":
            ax.axhline(0, color=INK, linewidth=0.8)
        elif unit != "cosinus":
            ax.set_ylim(bottom=0)
        ax.set_xticks(range(len(names)), names)
        ax.set_xlim(-0.6, len(names) - 0.4)
        ax.set_ylabel(unit)
        ax.set_title(title)
    fig.suptitle(suptitle, x=0.01, ha="left", color=INK, fontsize=12)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--pop", type=int, default=300, help="effectif de départ")
    parser.add_argument("--steps", type=int, default=20_000)
    parser.add_argument("--every", type=int, default=100, help="pas par fenêtre de relevé")
    parser.add_argument("--rep", type=int, default=24)
    parser.add_argument("--mu", type=float, default=0.5, help="mutations par naissance")
    parser.add_argument("--regimes", nargs="*", default=list(REGIMES), choices=list(REGIMES))
    parser.add_argument("--jobs", type=int, default=2, help="processus en parallèle")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    out = HERE / "out"
    out.mkdir(exist_ok=True)
    null = null_law()
    windows = args.steps // args.every
    tasks = [
        (regime, r, args.pop, args.steps, args.every, args.mu, args.seed)
        for regime in args.regimes
        for r in range(args.rep)
    ]
    results = {g: np.full((len(NAMES), args.rep, windows), np.nan) for g in args.regimes}
    alive = {g: np.zeros(args.rep, dtype=bool) for g in args.regimes}
    with Pool(args.jobs) as pool:
        for regime, r, series, size in pool.imap_unordered(one_population, tasks):
            results[regime][:, r] = series
            alive[regime][r] = size > 0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        per_pop = {g: np.nanmean(v[:, :, windows // 2 :], axis=2) for g, v in results.items()}
        first = {g: np.nanmean(v[:, :, :5], axis=(1, 2)) for g, v in results.items()}

    print("seconde moitié, moyenne ± écart-type entre populations (en % ou points pour les")
    print("fréquences) ; entre crochets : moyenne des 5 premières fenêtres")
    print(f"{'':18}" + "".join(f"{g:>26}" for g in args.regimes) + f"{'uniforme':>10}")
    for name in NAMES:
        m = NAMES.index(name)
        cells = []
        for g in args.regimes:
            v = scale(name) * per_pop[g][m]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                cells.append(f"{np.nanmean(v):8.2f}±{np.nanstd(v):<6.2f}"
                             f"[{scale(name) * first[g][m]:8.2f}]")  # fmt: skip
        uniform = f"{100 * null[name]:10.2f}" if name in null else ""
        print(f"{name:18}" + "".join(c.rjust(26) for c in cells) + uniform)
    for g in args.regimes:
        print(f"extinctions, {g} : {(~alive[g]).sum()}/{args.rep}")

    if set(REGIMES) <= set(per_pop):
        rng = np.random.default_rng([args.seed, 10, 555])
        print("\ntest par permutation (valeur p bilatérale) : témoin contre neutre")
        for name in TESTED:
            m = NAMES.index(name)
            p = permutation_test(per_pop["témoin"][m], per_pop["neutre"][m], rng)
            print(f"   {name:18}{format_p(p):>12}")

    np.savez_compressed(out / "par_population.npz", mesures=NAMES, **per_pop)
    with open(out / "capteur_interne.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["regime", "replicate", "window_end", *NAMES])
        for g, series in results.items():
            for r in range(args.rep):
                for k in range(windows):
                    writer.writerow([g, r, (k + 1) * args.every, *series[:, r, k].round(5)])
    if set(args.regimes) == set(REGIMES):
        suptitle = (
            f"Capteur dans le cerveau, {args.rep} populations par régime, {args.steps} pas : "
            "un point par population (seconde moitié), trait : moyenne"
        )
        figure(per_pop, null, out / "capteur_interne.png", suptitle)
        print(f"\nfigure : {out / 'capteur_interne.png'}")


if __name__ == "__main__":
    main()
