"""Le témoin du capteur interne (résultat 17), relu en générations plutôt qu'en pas.

    python experiments/generations/run.py    # écrit out/generations.png et .csv

Protocole et hypothèses : journal/2026-12-19_generations.md. Les populations sont celles
du résultat 17 (mêmes graines) ; les effectifs sont vérifiés identiques.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import warnings
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from simsbn.monde import Vie
from simsbn.stats import format_p, permutation_test
from simsbn.structure import CERVEAU_KINDS, CerveauClassifier
from simsbn.viz import BLUE, INK, MUTED, apply_style

HERE = Path(__file__).parent
SOURCE = HERE.parent / "capteur_interne" / "run.py"
_spec = importlib.util.spec_from_file_location("capteur_interne_run", SOURCE)
ci = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ci)

NAMES = ["effectif", "generation", "mutations", "naissances", "dependance", "persistance",
         "imagination", "boucles", *CERVEAU_KINDS]  # fmt: skip
PERCENT = {"dependance", "imagination", "boucles", *CERVEAU_KINDS}
TESTED = ["dependance", "persistance", "imagination", "boucles", *CERVEAU_KINDS]
COLORS = {"témoin": BLUE, "neutre": MUTED}
_classify = CerveauClassifier()


def one_population(task):
    regime, r, pop, steps, every, mu, seed = task
    rng = np.random.default_rng([seed, r, list(ci.REGIMES).index(regime), 10])  # comme ci
    vie = Vie(ci.CORPS.arch.random(rng, pop, ci.BOUND), ci.REGIMES[regime], rng, mu, ci.BOUND,
              ci.CORPS)  # fmt: skip
    return regime, r, record(vie, steps, every)


def record(vie, steps, every):
    """Relevés ``NAMES`` d'une population, une colonne par fenêtre de ``every`` pas."""
    series = np.full((len(NAMES), steps // every), np.nan)
    for k in range(steps // every):
        for _ in range(every):
            if len(vie):
                vie.step()
        if not len(vie):
            series[0, k:] = 0
            break
        stats = vie.stats()
        series[:8, k] = [len(vie), vie.generation.mean(), vie.mutations.mean(),
                         stats["naissances"], stats["dependance"], stats["persistance"],
                         ci.imagination(vie.population), ci.boucles(vie.population)]  # fmt: skip
        series[8:, k] = _classify(vie.population)
    return series


def scale(name):
    return 100 if name in PERCENT else 1


def on_grid(gen, values, grid):
    """Valeurs d'une population ramenées sur une grille de générations (nan au-delà)."""
    gen = np.maximum.accumulate(gen)
    out = np.interp(grid, gen, values)
    out[(grid < gen[0]) | (grid > gen[-1])] = np.nan
    return out


def figure(results, every, expected, path, suptitle):
    import matplotlib.pyplot as plt

    apply_style()
    fig, axes = plt.subplots(2, 3, figsize=(14.5, 7.4), layout="constrained")
    g = NAMES.index("generation")
    for regime, data in results.items():
        color = COLORS[regime]
        steps = every * np.arange(1, data.shape[2] + 1)
        low, high = np.nanpercentile(data[g], [25, 75], axis=0)
        axes[0, 0].fill_between(steps, low, high, color=color, alpha=0.15, linewidth=0)
        axes[0, 0].plot(steps, np.nanmean(data[g], axis=0), color=color, linewidth=1.8,
                        label=regime)  # fmt: skip
        grid = np.arange(0, np.nanmax(data[g]) + 1, 2.0)
        panels = [("mutations", axes[0, 1]), ("dependance", axes[0, 2]),
                  ("imagination", axes[1, 0]), ("pc1_po2_poids", axes[1, 1]),
                  ("pc1_po2", axes[1, 2])]  # fmt: skip
        for name, ax in panels:
            k = NAMES.index(name)
            curves = np.array([on_grid(data[g, r], scale(name) * data[k, r], grid)
                               for r in range(data.shape[1])])  # fmt: skip
            enough = (~np.isnan(curves)).sum(axis=0) >= data.shape[1] // 2
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                mean = np.nanmean(curves, axis=0)
                low, high = np.nanpercentile(curves, [25, 75], axis=0)
            ax.fill_between(grid[enough], low[enough], high[enough], color=color, alpha=0.15,
                            linewidth=0)  # fmt: skip
            ax.plot(grid[enough], mean[enough], color=color, linewidth=1.8, label=regime)
    null = ci.null_law()
    titles = {"mutations": ("Mutations portées par la lignée", "mutations"),
              "dependance": ("Dépendance au stimulus", "points"),
              "imagination": ("Le cerveau peut allumer le capteur", "%"),
              "pc1_po2_poids": ("PC de 1 nœud (poids)", "%"),
              "pc1_po2": ("PC de 1 nœud (dynamique)", "%")}  # fmt: skip
    for name, ax in panels:
        title, unit = titles[name]
        ax.set_title(title)
        ax.set_xlabel("génération moyenne")
        ax.set_ylabel(unit)
        if name in null:
            ax.axhline(100 * null[name], color=INK, linewidth=1, linestyle=(0, (1, 2)))
        if name == "mutations":
            top = ax.get_xlim()[1]
            ax.plot([0, top], [0, expected * top], color=INK, linewidth=1, linestyle=(0, (1, 2)))
            ax.text(top, expected * top, "attendu sans sélection", color=MUTED, fontsize=8,
                    ha="right", va="bottom")  # fmt: skip
        if unit == "points":
            ax.axhline(0, color=INK, linewidth=0.8)
    axes[0, 0].set_title("Génération moyenne")
    axes[0, 0].set_xlabel("pas")
    axes[0, 0].set_ylabel("génération")
    axes[0, 0].legend(loc="upper left")
    fig.suptitle(suptitle, x=0.01, ha="left", color=INK, fontsize=12)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def collect(one, tasks, regimes, rep, windows, jobs):
    """Fait tourner les populations ; ``one(task)`` renvoie ``(régime, r, série)``."""
    results = {g: np.full((len(NAMES), rep, windows), np.nan) for g in regimes}
    with Pool(jobs) as pool:
        for regime, r, series in pool.imap_unordered(one, tasks):
            results[regime][:, r] = series
    return results


def analyse(results, every, seed, expected, out, stem, suptitle, reference=None):
    """Contrôle d'identité (si ``reference``), rythme, mutations, comparaisons, figure.

    ``expected`` : mutations par génération attendues sans sélection.
    """
    rep, windows = next(iter(results.values())).shape[1:]
    if reference is not None and reference.exists():
        same = True
        with open(reference) as handle:
            for row in csv.DictReader(handle):
                r, k = int(row["replicate"]), int(row["window_end"]) // every - 1
                if row["regime"] in results and r < rep and k < windows:
                    same &= results[row["regime"]][0, r, k] == float(row["effectif"])
        print(f"effectifs identiques à {reference.name} :", "oui" if same else "NON")
        if not same:
            raise SystemExit("la simulation a changé")

    g, m = NAMES.index("generation"), NAMES.index("mutations")
    final = {regime: data[g, :, -1] for regime, data in results.items()}
    print("\ngénération moyenne à la fin (moyenne ± écart-type, min, max)")
    for regime, v in final.items():
        print(f"   {regime:8} {v.mean():7.1f} ± {v.std():5.1f}   [{v.min():.1f} ; {v.max():.1f}]")
    print(f"   rapport témoin / neutre : {final['témoin'].mean() / final['neutre'].mean():.2f}")
    ratio = {regime: data[m, :, -1] / data[g, :, -1] for regime, data in results.items()}
    rng = np.random.default_rng([seed, 11, 555])
    p = permutation_test(ratio["témoin"], ratio["neutre"], rng)
    print(f"mutations par génération à la fin (attendu sans sélection : {expected:.3f}) : "
          + " ; ".join(f"{k} {v.mean():.3f} ± {v.std():.3f}" for k, v in ratio.items())
          + f" (p = {format_p(p)})")  # fmt: skip

    star = min(v.min() for v in final.values())
    print(f"\nG* = {star:.1f} ; fenêtres retenues : génération moyenne dans [{star / 2:.1f} ; "
          f"{star:.1f}]")  # fmt: skip
    at_gen, by_step = {}, {}
    for regime, data in results.items():
        keep = (data[g] >= star / 2) & (data[g] <= star)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            at_gen[regime] = np.array([[np.nanmean(data[k, r][keep[r]]) for r in range(rep)]
                                       for k in range(len(NAMES))])  # fmt: skip
            by_step[regime] = np.nanmean(data[:, :, windows // 2 :], axis=2)
        idx = np.where(keep, np.arange(windows)[None], np.nan)
        lo, hi = every * (np.nanmin(idx, 1) + 1), every * (np.nanmax(idx, 1) + 1)
        print(f"   {regime:8} pas retenus : de {lo.mean():.0f} à {hi.mean():.0f} en moyenne")

    print("\nmesure (en % ou points)        à génération égale (G*/2 à G*)          |  à pas égal "
          "(seconde moitié)")  # fmt: skip
    print(f"{'':22}{'témoin':>12}{'neutre':>12}{'p':>12}   |{'témoin':>10}{'neutre':>10}{'p':>12}")
    for name in TESTED:
        k = NAMES.index(name)
        a, b = scale(name) * at_gen["témoin"][k], scale(name) * at_gen["neutre"][k]
        c, d = scale(name) * by_step["témoin"][k], scale(name) * by_step["neutre"][k]
        pa = permutation_test(a, b, rng)
        pb = permutation_test(c, d, rng)
        print(f"   {name:19}{np.nanmean(a):12.2f}{np.nanmean(b):12.2f}{format_p(pa):>12}   |"
              f"{np.nanmean(c):10.2f}{np.nanmean(d):10.2f}{format_p(pb):>12}")  # fmt: skip

    out.mkdir(exist_ok=True)
    with open(out / f"{stem}.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["regime", "replicate", "window_end", *NAMES])
        for regime, series in results.items():
            for r in range(rep):
                for k in range(windows):
                    writer.writerow([regime, r, (k + 1) * every, *series[:, r, k].round(5)])
    figure(results, every, expected, out / f"{stem}.png", suptitle)
    print(f"\nfigure : {out / f'{stem}.png'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--pop", type=int, default=300)
    parser.add_argument("--steps", type=int, default=20_000)
    parser.add_argument("--every", type=int, default=100)
    parser.add_argument("--rep", type=int, default=24)
    parser.add_argument("--mu", type=float, default=0.5)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    windows = args.steps // args.every
    tasks = [(g, r, args.pop, args.steps, args.every, args.mu, args.seed)
             for g in ci.REGIMES for r in range(args.rep)]  # fmt: skip
    results = collect(one_population, tasks, ci.REGIMES, args.rep, windows, args.jobs)
    suptitle = (
        f"Capteur dans le cerveau, relu en générations — {args.rep} populations par régime : "
        "moyenne et bande entre quartiles"
    )
    reference = SOURCE.parent / "out" / "capteur_interne.csv"
    analyse(results, args.every, args.seed, args.mu / 2, HERE / "out", "generations", suptitle,
            reference)  # fmt: skip


if __name__ == "__main__":
    main()
