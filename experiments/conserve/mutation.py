"""Taux de mutation et conduite X (journal 2026-12-24_taux-mutation) : combien de populations
deviennent vagabondes l'été et immobiles l'hiver, et quand ?

    for m in 1 2 4 0.5; do PYTHONPATH=src python experiments/modele/run.py --annees 100 \\
      --division 50 --energie 11000 --diffusion 0.5 --rep 48 --mutation $m; done
    PYTHONPATH=src python experiments/conserve/mutation.py

Écrit `mutation.png` à côté des sorties.

Les noms de séries sont relatifs aux valeurs par défaut d'avant le résultat 70 (énergie
19 000, diffusion 0,1, hiver × 2, seuil 100) ; les sorties sont rangées dans
`experiments/modele/out/avant_reference/`.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

OUT = Path(__file__).resolve().parents[1] / "modele" / "out" / "avant_reference"
TAUX, ANNEES = (0.5, 1, 2, 4), 100
RNG = np.random.default_rng(0)


def nom(m: float) -> str:
    suffixe = "" if m == 1 else f"_mutation{m:g}"
    return f"modele_ete60_hiver30_energie11000_diffusion0.5_division50{suffixe}_{ANNEES}ans"


def est_x(ete, hiver):
    """La conduite X : avancer au moins 80 % des pas l'été, au plus 20 % l'hiver."""
    return (ete >= 0.8) & (hiver <= 0.2)


def permutation(a, b, n=20000) -> float:
    a, b = np.asarray(a), np.asarray(b)
    obs, pool = abs(a.mean() - b.mean()), np.concatenate([a, b])
    tirages = np.array([RNG.permutation(pool) for _ in range(n)])
    ecarts = np.abs(tirages[:, : len(a)].mean(1) - tirages[:, len(a) :].mean(1))
    return float((ecarts >= obs).mean())


def main():
    resume, trajectoires, pops = [], {}, {}
    for m in TAUX:
        df = pd.read_csv(OUT / f"{nom(m)}.csv")
        s = df[df.regime == "saisons"]
        moitie = s[s.annee >= ANNEES // 2].groupby("population").mean(numeric_only=True)
        moitie = moitie.dropna(subset=["avance_ete"])
        moitie["x"] = est_x(moitie.avance_ete, moitie.avance_hiver)
        moitie["ecart"] = moitie.avance_ete - moitie.avance_hiver
        pops[m] = moitie
        # première année où la moyenne glissante sur 5 ans remplit le critère
        large = s.pivot(index="annee", columns="population", values=["avance_ete", "avance_hiver"])
        lisse = large.rolling(5, min_periods=5).mean()
        dans_x = est_x(lisse["avance_ete"], lisse["avance_hiver"])
        trajectoires[m] = dans_x.mean(axis=1)
        premieres = [dans_x.index[dans_x[c]].min() for c in dans_x.columns if dans_x[c].any()]
        x = moitie[moitie.x]
        resume.append({
            "mutation": f"×{m:g}", "populations": len(moitie), "X": int(moitie.x.sum()),
            "1re année (médiane)": np.median(premieres) if premieres else np.nan,
            "écart été − hiver": moitie.ecart.mean(),
            "réflexe h→A (X)": x.reflexe_h_genome.mean() if len(x) else np.nan,
            "réflexe h→A fantôme (X)": x.reflexe_h_fantome.mean() if len(x) else np.nan,
            "divisions": moitie.naissances.mean(),
            "générations": s[s.annee == ANNEES - 1].generation.mean(),
            "Σ|w| − fantôme": (moitie.poids_genome - moitie.poids_fantome).mean(),
            "avancer été": moitie.avance_ete.mean(), "avancer hiver": moitie.avance_hiver.mean(),
        })  # fmt: skip
    table = pd.DataFrame(resume)
    with pd.option_context("display.width", 250, "display.max_columns", 20, "display.precision", 3):
        print(table.to_string(index=False))
    base = pops[1]
    print("\nTests contre ×1 (populations X : Fisher ; écart : permutation) :")
    for m in TAUX:
        if m == 1:
            continue
        a, b = pops[m], base
        _, p = fisher_exact([[a.x.sum(), len(a) - a.x.sum()], [b.x.sum(), len(b) - b.x.sum()]])
        na, nb = int(a.x.sum()), int(b.x.sum())
        print(f"  ×{m:g} : X {na}/{len(a)} contre {nb}/{len(b)}, p = {p:.4f} ;"
              f" écart p = {permutation(a.ecart, b.ecart):.4f}")  # fmt: skip
    figure(trajectoires)


def figure(trajectoires):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    couleurs = {0.5: "#84b9f3", 1: "#338ced", 2: "#1b64be", 4: "#0e3d7e"}  # rampe validée
    ink, muted = "#191919", "#666666"
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for m in TAUX:
        y = 100 * trajectoires[m]
        ax.plot(y.index, y.values, color=couleurs[m], lw=2, label=f"×{m:g}".replace(".", ","))
    ax.set_xlabel("année", color=muted)
    ax.set_ylabel("populations à conduite X (%)", color=muted)
    ax.tick_params(colors=muted)
    ax.grid(axis="y", color="#e7e7e7", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#c2c2c2")
    ax.legend(frameon=False, title="taux de mutation", loc="upper left")
    ax.set_title("Vagabondes l'été (avancer ≥ 80 %), immobiles l'hiver (≤ 20 %) : part des 48 "
                 "populations\nd = 0,5, énergie 11 000, seuil 50 ; moyenne glissante sur 5 ans",
                 color=ink, fontsize=10.5)  # fmt: skip
    fig.tight_layout()
    fig.savefig(OUT / "mutation.png", dpi=150)
    print(f"\nfigure : {OUT / 'mutation.png'}")


if __name__ == "__main__":
    main()
