"""Balayage diffusion × énergie totale dans le monde à énergie constante (journal
2026-12-24_diffusion-energie) : résumé de la seconde moitié et trajectoires.

Lit les sorties de run.py (seuil de division 50, 100 ans) :

    for d in 0.02 0.1 0.5; do for E in 5500 11000 22000; do
      PYTHONPATH=src python experiments/modele/run.py --annees 100 --division 50 \\
        --energie $E --diffusion $d --depart $((300 * E / 11000)); done; done
    PYTHONPATH=src python experiments/conserve/balayage.py

Écrit `balayage.png` à côté des sorties.

Les noms de séries sont relatifs aux valeurs par défaut d'avant le résultat 70 (énergie
19 000, diffusion 0,1, hiver × 2, seuil 100) ; les sorties sont rangées dans
`experiments/modele/out/avant_reference/`.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "modele" / "out" / "avant_reference"
DIFFUSIONS, ENERGIES, ANNEES = (0.02, 0.1, 0.5), (5500, 11000, 22000), 100
RNG = np.random.default_rng(0)


def nom(d: float, e: int) -> str:
    out = f"modele_ete60_hiver30_energie{e}"
    if d != 0.1:
        out += f"_diffusion{d:g}"
    out += "_division50"
    if e != 11000:
        out += f"_depart{300 * e // 11000}"
    return f"{out}_{ANNEES}ans"


def permutation(a, b, n=20000) -> float:
    a, b = np.asarray(a), np.asarray(b)
    obs, pool = abs(a.mean() - b.mean()), np.concatenate([a, b])
    tirages = np.array([RNG.permutation(pool) for _ in range(n)])
    ecarts = np.abs(tirages[:, : len(a)].mean(1) - tirages[:, len(a) :].mean(1))
    return float((ecarts >= obs).mean())


def par_population(df: pd.DataFrame, regime: str) -> pd.DataFrame:
    """Moyennes de la seconde moitié, une ligne par population vivante à la fin."""
    sel = df[(df.regime == regime) & (df.annee >= ANNEES // 2)].copy()
    sel["ecart"] = sel.avance_ete - sel.avance_hiver
    sel["poids"] = sel.poids_genome - sel.poids_fantome
    sel["reflexe"] = sel.reflexe_h_genome - sel.reflexe_h_fantome
    return sel.groupby("population").mean(numeric_only=True).dropna(subset=["effectif_ete"])


def main():
    lignes, series, pops = [], {}, {}
    for d in DIFFUSIONS:
        for e in ENERGIES:
            df = pd.read_csv(OUT / f"{nom(d, e)}.csv")
            s, n = par_population(df, "saisons"), par_population(df, "sans saisons")
            pops[d, e] = (s, n)
            fin = df[df.annee == ANNEES - 1]
            morts = int((fin[fin.regime == "saisons"].effectif_hiver == 0).sum())
            lignes.append({
                "d": d, "E": e, "extinctions": morts, "été": s.effectif_ete.mean(),
                "hiver": s.effectif_hiver.mean(), "cases": s.energie_cases.mean(),
                "divisions": s.naissances.mean(),
                "gén. fin": fin[fin.regime == "saisons"].generation.mean(),
                "avancer été": s.avance_ete.mean(), "avancer hiver": s.avance_hiver.mean(),
                "écart": s.ecart.mean(), "écart sans s.": n.ecart.mean(),
                "pop. > 10 pts": int((s.ecart > 0.10).sum()), "virages été": s.tourne_ete.mean(),
                "h→A − fant.": s.reflexe.mean(), "h écouté été": s.ecoute_h_ete.mean(),
                "e écouté été": s.ecoute_e_ete.mean(), "nœuds hiver": s.noeuds_hiver.mean(),
                "Σ|w| − fant.": s.poids.mean(),
            })  # fmt: skip
            par_an = df.groupby(["regime", "annee"]).mean(numeric_only=True)
            series[d, e] = par_an
    table = pd.DataFrame(lignes)
    with pd.option_context("display.width", 250, "display.max_columns", 30, "display.precision", 3):
        print(table.to_string(index=False))

    print("\nTests (permutation sur les populations, seconde moitié, régime saisons) :")
    for e in ENERGIES:
        a, b = pops[0.02, e][0], pops[0.5, e][0]
        p1, p2 = permutation(a.avance_ete, b.avance_ete), permutation(a.naissances, b.naissances)
        p3 = permutation(a.ecart, b.ecart)
        print(f"  E = {e} : d 0,02 contre 0,5 : avancer été p {p1:.4f} ; divisions p {p2:.4f} ;"
              f" écart été − hiver p {p3:.4f}")  # fmt: skip
    for d in DIFFUSIONS:
        a, b = pops[d, 5500][0], pops[d, 22000][0]
        p1, p2 = permutation(a.avance_ete, b.avance_ete), permutation(a.ecart, b.ecart)
        p3 = permutation(a.naissances, b.naissances)
        print(f"  d = {d} : E 5 500 contre 22 000 : avancer été p {p1:.4f} ; écart p {p2:.4f} ;"
              f" divisions p {p3:.4f}")  # fmt: skip
    for d in DIFFUSIONS:
        for e in ENERGIES:
            s, n = pops[d, e]
            p1 = permutation(s.ecart, n.ecart)
            print(f"  d = {d}, E = {e} : écart saisons contre sans saisons p {p1:.4f}")

    figure(series)


def figure(series):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    couleurs = {0.02: "#84b9f3", 0.1: "#257de0", 0.5: "#0f4a96"}  # rampe ordinale, validée
    ink, muted, grille = "#191919", "#666666", "#e7e7e7"
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#c2c2c2",
                         "axes.labelcolor": muted, "xtick.color": muted,
                         "ytick.color": muted, "text.color": ink})  # fmt: skip
    rangs = [
        ("Écart d'avancer été − hiver,\nsaisons moins sans saisons (points)", None),
        ("Avancer l'été (part des pas, saisons)", "avance_ete"),
        ("Effectif de fin d'été (saisons)", "effectif_ete"),
    ]
    fig, axes = plt.subplots(3, 3, figsize=(12, 9.5), sharex=True, sharey="row")
    for j, e in enumerate(ENERGIES):
        for i, (titre, col) in enumerate(rangs):
            ax = axes[i, j]
            for d in DIFFUSIONS:
                s = series[d, e]
                sa, sn = s.loc["saisons"], s.loc["sans saisons"]
                if col is None:
                    ecart_s = sa.avance_ete - sa.avance_hiver
                    y = 100 * (ecart_s - (sn.avance_ete - sn.avance_hiver))
                elif col == "avance_ete":
                    y = 100 * sa[col]
                else:
                    y = sa[col]
                y = y.rolling(5, center=True, min_periods=1).mean()
                etiquette = f"d = {d:g}".replace(".", ",")
                ax.plot(y.index, y.values, color=couleurs[d], lw=2, label=etiquette)
            if col is None:
                ax.axhline(0, color="#c2c2c2", lw=1)
            ax.grid(axis="y", color=grille, lw=0.8)
            ax.spines[["top", "right"]].set_visible(False)
            if j == 0:
                ax.set_ylabel(titre)
            if i == 0:
                ax.set_title(f"énergie totale {e:,}".replace(",", " "), color=ink, fontsize=11)
            if i == 2:
                ax.set_xlabel("année")
    axes[0, 2].legend(frameon=False, title="diffusion", loc="upper right")
    fig.suptitle("Monde à énergie constante, seuil de division 50 : 24 populations par série, "
                 "moyennes glissantes sur 5 ans", color=ink, fontsize=12)  # fmt: skip
    fig.text(0.01, 0.005, "À 5 500, les moyennes d'avancer portent sur les populations vivantes "
             "(8 et 16 extinctions sur 24 à d = 0,1 et 0,5).", color=muted, fontsize=9)  # fmt: skip
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(OUT / "balayage.png", dpi=150)
    print(f"\nfigure : {OUT / 'balayage.png'}")


if __name__ == "__main__":
    main()
