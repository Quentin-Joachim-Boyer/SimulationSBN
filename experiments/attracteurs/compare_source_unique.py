"""Une seule source de rayon 8 (journaux 2026-12-20_source-unique.md et
2026-12-20_monde-simplifie.md) : moteurs relatifs et directions absolues, régimes sans saisons
et saisons, neutre réduit ; convergence (dernier contre troisième quart) ; cohorte fixe.

    PYTHONPATH=src python experiments/attracteurs/compare_source_unique.py [--stem MODÈLE]

MODÈLE : nom des sorties de run.py, avec {} à la place de « _relatif ».
"""

from __future__ import annotations

import argparse
import warnings

import numpy as np
from compare import OUT, alive, load
from compare_sources import means, turning
from scipy.stats import fisher_exact
from suite_k import cohort

from simsbn import attracteurs as att
from simsbn.monde import Monde
from simsbn.stats import format_p, permutation_test

STEM = ("hiver_vide_25_division_50_ete300_impulsion_apport400_rampe1_depart20_perception{}"
        "_sources1r8_diffusion0.5_pourriture0.03_dechet0.5_toutmanger_6500pas")  # fmt: skip
RUNS = {"relatifs": STEM.format("_relatif"), "absolus": STEM.format("")}
LATE = ["dependance_virage", "cycle_visible", "persistance", "mange_oscille", "effectif_ete"]


def late_change(pops, m, rng):
    """Écart moyen entre le dernier quart des années et le troisième, par population vivante,
    et p bilatéral par inversion des signes."""
    d = []
    for r in alive(pops):
        x = np.array([float(row[m]) if row[m] not in ("", "nan") else np.nan for row in pops[r]])
        y = len(x)
        d.append(np.nanmean(x[3 * y // 4 :]) - np.nanmean(x[y // 2 : 3 * y // 4]))
    d = np.array(d)
    d = d[~np.isnan(d)]
    if not len(d):
        return np.nan, np.nan
    signs = rng.choice([-1.0, 1.0], size=(20_000, len(d)))
    null = np.abs((signs * d).mean(axis=1))
    return float(d.mean()), float((1 + (null >= abs(d.mean())).sum()) / 20_001)
RANDOM = float(Monde(sources=1, rayon_source=8).distance_source(np.arange(1024)).mean())
SHOW = ["effectif_ete", "effectif_hiver", "perte_hiver", "economie_hiver", "manger_ete",
        "manger_hiver", "bouger_ete", "dependance", "persistance", "tourner_ete",
        "dependance_virage", "chiralite", "distance_source", "cycle_visible", "oscille",
        "mange_oscille", "mange_p2", "controle_cerveau", "psbn_cerveau", "pc1_po2_poids",
        "pc2_po1_poids", "arcs_controles", "arcs_aucun", "generation"]  # fmt: skip


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stem", default=STEM)
    args = parser.parse_args()
    RUNS.update({"relatifs": args.stem.format("_relatif"), "absolus": args.stem.format("")})
    data = {k: load(OUT / f"{stem}.csv") for k, stem in RUNS.items()}
    print("extinctions : sans saisons ; saisons ; neutre")
    for k, d in data.items():
        cells = [f"{len(d[g]) - len(alive(d[g]))}/{len(d[g])}"
                 for g in ("sans saisons", "saisons", "neutre à saisons")]  # fmt: skip
        print(f"   {k:10} " + " ; ".join(cells))
    a, b = data["relatifs"]["saisons"], data["absolus"]["saisons"]
    table = [[len(a) - len(alive(a)), len(alive(a))], [len(b) - len(alive(b)), len(alive(b))]]
    print(f"   Fisher (saisons, relatifs contre absolus) : p = {fisher_exact(table).pvalue:.3f}")
    rng = np.random.default_rng([0, 46, 1])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for reg in ("sans saisons", "saisons"):
            print(f"\n{reg}, seconde moitié : relatifs, absolus, p ; neutre (relatifs)")
            for m in SHOW:
                x, y = means(data["relatifs"][reg], m), means(data["absolus"][reg], m)
                z = means(data["relatifs"]["neutre à saisons"], m)
                ok = len(x) and len(y) and not (np.isnan(x).all() or np.isnan(y).all())
                p = format_p(permutation_test(x, y, rng)) if ok else "n.d."
                print(f"   {m:20}{np.nanmean(x):9.2f}{np.nanmean(y):9.2f}   {p:>9}"
                      f"{np.nanmean(z):9.2f}")  # fmt: skip
        dist = means(data["relatifs"]["sans saisons"], "distance_source")
        print(f"\ndistance au centre (hasard {RANDOM:.2f}) : relatifs {np.nanmean(dist):.2f}, "
              f"sous le hasard {(dist < RANDOM).sum()}/{len(dist)}")  # fmt: skip
        for m in (*att.KINDS, *att.ACTION_KINDS):
            x = means(data["relatifs"]["sans saisons"], m)
            z = means(data["relatifs"]["neutre à saisons"], m)
            print(f"   {m:18} sans saisons {np.nanmean(x):6.1f} ; neutre {np.nanmean(z):6.1f} ; "
                  f"p = {format_p(permutation_test(x, z, rng))}")
        print("\nconvergence, moteurs relatifs : dernier − troisième quart (p)")
        for reg in ("sans saisons", "saisons"):
            cells = []
            for m in LATE:
                dm, p = late_change(data["relatifs"][reg], m, rng)
                cells.append(f"{m} {dm:+.3f} ({'n.d.' if np.isnan(p) else format_p(p)})")
            print(f"   {reg:13} " + " ; ".join(cells))
    try:
        coh = cohort(RUNS["relatifs"])
        net = sorted(r for r, (_, amp, _) in coh.items() if amp >= 30)
        drops = sorted(r for r, (_, _, d) in coh.items() if d)
        print(f"\ncohorte fixe, hiver (relatifs, {len(coh)} populations) : période 2 nette "
              f"{len(net)} ; « baisse » {len(drops)} {drops}")
    except FileNotFoundError:
        pass
    prof = turning(RUNS["relatifs"])
    if prof:
        print("\nvirages selon les pas depuis le dernier stimulus (relatifs, sans saisons)")
        hits = 0
        for r, share in sorted(prof.items()):
            early, late = np.nanmean(share[1:3]), np.nanmean(share[5:])
            hits += early >= late + 5
            cells = " ".join("  ." if np.isnan(c) else f"{c:3.0f}" for c in share[:12])
            print(f"   pop {r:2d} : {cells}   1-2 : {early:4.0f} ; 5+ : {late:4.0f}")
        print(f"   1-2 au-dessus de 5+ d'au moins 5 points : {hits}/{len(prof)}")


if __name__ == "__main__":
    main()
