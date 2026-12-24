"""Un hiver plus différent de l'été (journal 2026-12-24_hiver-different) : facteur de dépense et
durée de l'hiver, et la conduite X (vagabondes l'été, immobiles l'hiver).

    B="--annees 100 --division 50 --energie 11000 --diffusion 0.5 --rep 48"
    for v in "" "--hiver-cout 3" "--hiver-cout 4" "--hiver 45" "--hiver 60" \\
             "--hiver 60 --hiver-cout 4"; do
      PYTHONPATH=src python experiments/modele/run.py $B $v; done
    PYTHONPATH=src python experiments/conserve/hiver.py

Écrit `hiver.png` à côté des sorties. La variante × 3, 30 pas est devenue la référence
(résultat 70) : sa série est `modele_ete60_hiver30_100ans`, liée sous son ancien nom.

Les noms de séries sont relatifs aux valeurs par défaut d'avant le résultat 70 (énergie
19 000, diffusion 0,1, hiver × 2, seuil 100) ; les sorties sont rangées dans
`experiments/modele/out/avant_reference/`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from mutation import OUT, est_x, permutation
from scipy.stats import fisher_exact

ANNEES = 100
VARIANTES = {  # (facteur, hiver) → étiquette
    (2, 30): "base (× 2, 30 pas)", (3, 30): "× 3, 30 pas", (4, 30): "× 4, 30 pas",
    (2, 45): "× 2, 45 pas", (2, 60): "× 2, 60 pas", (4, 60): "× 4, 60 pas",
}  # fmt: skip


def nom(f: int, h: int) -> str:
    cout = "" if f == 2 else f"_cout{f}"
    return f"modele_ete60_hiver{h}_energie11000_diffusion0.5{cout}_division50_{ANNEES}ans"


RNG = np.random.default_rng(1)


def signes(x, n=20000) -> float:
    """Test des signes par permutation : la moyenne de x est-elle différente de 0 ?"""
    x = np.asarray(x)
    t = RNG.choice([-1, 1], size=(n, len(x))) * x
    return float((np.abs(t.mean(1)) >= abs(x.mean())).mean())


def main():
    lignes, pops, trajectoires = [], {}, {}
    for (f, h), etiquette in VARIANTES.items():
        df = pd.read_csv(OUT / f"{nom(f, h)}.csv")
        par = {}
        for regime in ("saisons", "sans saisons"):
            s = df[(df.regime == regime) & (df.annee >= ANNEES // 2)]
            g = s.groupby("population").mean(numeric_only=True).dropna(subset=["avance_ete"])
            g["ecart"] = g.avance_ete - g.avance_hiver
            g["x"] = est_x(g.avance_ete, g.avance_hiver)
            par[regime] = g
        s = df[df.regime == "saisons"]
        large = s.pivot(index="annee", columns="population", values=["avance_ete", "avance_hiver"])
        lisse = large.rolling(5, min_periods=5).mean()
        dans_x = est_x(lisse["avance_ete"], lisse["avance_hiver"])
        trajectoires[f, h] = dans_x.mean(axis=1)
        fin = s[s.annee == ANNEES - 1]
        g, n = par["saisons"], par["sans saisons"]
        pops[f, h] = g
        reflexe = g.reflexe_h_genome - g.reflexe_h_fantome
        lignes.append({
            "variante": etiquette, "extinctions": int((fin.effectif_hiver == 0).sum()),
            "X": int(g.x.sum()), "trouvée un jour": int(dans_x.any().sum()),
            "perdue": int((dans_x.any() & ~dans_x.iloc[-1]).sum()),
            "écart (saisons)": g.ecart.mean(), "écart (sans s.)": n.ecart.mean(),
            "avancer été": g.avance_ete.mean(), "avancer hiver": g.avance_hiver.mean(),
            "perte d'hiver": g.perte_hiver.mean(), "été": g.effectif_ete.mean(),
            "hiver": g.effectif_hiver.mean(), "h→A − fantôme": reflexe.mean(),
            "p (h→A)": signes(reflexe), "h écouté été": g.ecoute_h_ete.mean(),
            "divisions": g.naissances.mean(), "générations": fin.generation.mean(),
        })  # fmt: skip
    table = pd.DataFrame(lignes)
    with pd.option_context("display.width", 260, "display.max_columns", 20, "display.precision", 3):
        print(table.to_string(index=False))
    base = pops[2, 30]
    print("\nContre la base (populations X : Fisher ; écart : permutation) :")
    for cle, etiquette in VARIANTES.items():
        if cle == (2, 30):
            continue
        a = pops[cle]
        na, nb = int(a.x.sum()), int(base.x.sum())
        _, p = fisher_exact([[na, len(a) - na], [nb, len(base) - nb]])
        print(f"  {etiquette} : X {int(a.x.sum())}/{len(a)}, p = {p:.4f} ;"
              f" écart p = {permutation(a.ecart, base.ecart):.4f}")  # fmt: skip
    figure(trajectoires)


def figure(trajectoires):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rampe = ("#84b9f3", "#1b64be", "#0e3d7e")  # rampe ordinale validée (3 pas)
    panneaux = [
        ("Facteur d'hiver (30 pas)", [((2, 30), "× 2"), ((3, 30), "× 3"), ((4, 30), "× 4")]),
        ("Durée de l'hiver (× 2)", [((2, 30), "30 pas"), ((2, 45), "45 pas"), ((2, 60), "60 pas")]),
        ("Les deux", [((2, 30), "× 2, 30 pas"), ((4, 60), "× 4, 60 pas")]),
    ]
    ink, muted = "#191919", "#666666"
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.3), sharey=True)
    for ax, (titre, series) in zip(axes, panneaux, strict=True):
        couleurs = rampe if len(series) == 3 else (rampe[0], rampe[2])
        for (cle, etiquette), c in zip(series, couleurs, strict=True):
            y = 100 * trajectoires[cle]
            ax.plot(y.index, y.values, color=c, lw=2, label=etiquette)
        ax.set_title(titre, color=ink, fontsize=11)
        ax.set_xlabel("année", color=muted)
        ax.tick_params(colors=muted)
        ax.grid(axis="y", color="#e7e7e7", lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#c2c2c2")
        ax.legend(frameon=False, loc="upper left")
    axes[0].set_ylabel("populations à conduite X (%)", color=muted)
    fig.suptitle("Vagabondes l'été (avancer ≥ 80 %), immobiles l'hiver (≤ 20 %) : part des "
                 "48 populations ; d = 0,5, énergie 11 000, seuil 50",
                 color=ink, fontsize=11)  # fmt: skip
    fig.tight_layout()
    fig.savefig(OUT / "hiver.png", dpi=150)
    print(f"\nfigure : {OUT / 'hiver.png'}")


if __name__ == "__main__":
    main()
