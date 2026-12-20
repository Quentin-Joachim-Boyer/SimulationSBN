"""Monde à sources fixes, sans hiver : moteurs relatifs et directions absolues, comparés entre
eux et au monde uniforme (journal 2026-12-20_sources-diffusion.md, série complète).

    PYTHONPATH=src python experiments/attracteurs/compare_sources.py

Régime sans saisons, populations vivantes, moyennes de la seconde moitié des années ; tests de
permutation. Distance aux sources contre sa valeur au hasard ; virages selon le temps depuis
le dernier stimulus (sortie de ``rythme.py --regime "sans saisons"``).
"""

from __future__ import annotations

import re
import warnings

import numpy as np
from compare import OUT, RYTHME, alive, half, load, value
from compare_n import FRACTION
from scipy.stats import fisher_exact

from simsbn import attracteurs as att
from simsbn.monde import Monde
from simsbn.stats import format_p, permutation_test

BASE = "hiver_vide_25_division_100_ete300_impulsion"
UNIFORME = f"{BASE}_apport800_rampe1_depart20_perception"
SOURCES = (f"{BASE}_apport400_rampe1_depart20_perception{{}}_sources4r4_diffusion0.5"
           "_pourriture0.03_dechet0.5_toutmanger")  # fmt: skip
RUNS = {
    "sources, relatifs": SOURCES.format("_relatif"),
    "sources, absolus": SOURCES.format(""),
    "uniforme, relatifs": f"{UNIFORME}_relatif",
    "uniforme, absolus": UNIFORME,
}
REG = "sans saisons"
TURNS = ["tourner_ete", "dependance_virage", "chiralite"]
SHARED = ["effectif_ete", "manger_ete", "bouger_ete", "dependance", "persistance", "gain_ete",
          "diversite", "boucles", "controle_cerveau", "psbn_cerveau", "pc1_po2_poids",
          "pc2_po1_poids", "arcs_controles", "arcs_aucun", "arcs_tous", "cycle_visible",
          "multi_non_nul", "mange_oscille", "mange_part", "mange_p2"]  # fmt: skip
PERCENT = FRACTION | {"bouger_ete", "arcs_controles", "arcs_aucun", "arcs_tous", *TURNS}
RANDOM = float(Monde(sources=4, rayon_source=4).distance_source(np.arange(1024)).mean())


def v(x, name):
    if name not in x:
        return np.nan
    return value(x, name) * (100 if name in PERCENT else 1)


def means(pops, m):
    return np.array([np.nanmean([v(x, m) for x in half(pops[r])]) for r in alive(pops)])


def turning(stem: str) -> dict[int, np.ndarray]:
    """Part des pas avec un virage (%) selon les pas depuis le dernier stimulus, par population."""
    out = {}
    path = RYTHME / f"rythme_{stem}_sans-saisons.txt"
    if not path.exists():
        return out
    for line in open(path):
        m = re.match(r"pop\s+(\d+) virage été (.*)", line)
        if m:
            out[int(m.group(1))] = np.array(
                [np.nan if c == "." else float(c) for c in m.group(2).split()]
            )
    return out


def main():
    data = {k: load(OUT / f"{stem}.csv") for k, stem in RUNS.items()}
    print("extinctions (sans saisons ; saisons ; neutre)")
    for k, d in data.items():
        dead = [len(d[g]) - len(alive(d[g])) for g in (REG, "saisons", "neutre à saisons")]
        print(f"   {k:20} {dead[0]}/24 ; {dead[1]}/24 ; {dead[2]}/24")
    for a, b in (("sources, relatifs", "sources, absolus"),):
        x = [len(data[a][REG]) - len(alive(data[a][REG])), len(alive(data[a][REG]))]
        y = [len(data[b][REG]) - len(alive(data[b][REG])), len(alive(data[b][REG]))]
        print(f"   Fisher, {a} contre {b} : p = {fisher_exact([x, y]).pvalue:.3f}")
    rng = np.random.default_rng([0, 43, 1])
    pairs = [("sources, relatifs", "uniforme, relatifs"), ("sources, absolus", "uniforme, absolus"),
             ("sources, relatifs", "sources, absolus")]  # fmt: skip
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        print(f"\nrégime {REG}, seconde moitié : moyennes, puis p pour "
              + " ; ".join(f"{a} / {b}" for a, b in pairs))
        print(f"   {'':22}" + "".join(f"{k:>20}" for k in RUNS))
        for m in [*SHARED, *TURNS, "distance_source"]:
            cells = {k: means(d[REG], m) for k, d in data.items()}
            ps = []
            for a, b in pairs:
                x, y = cells[a], cells[b]
                ok = not (np.isnan(x).all() or np.isnan(y).all())
                ps.append(format_p(permutation_test(x, y, rng)) if ok else "n.d.")
            print(f"   {m:22}" + "".join(f"{np.nanmean(c):20.2f}" for c in cells.values())
                  + "   " + " ; ".join(ps))  # fmt: skip
        print(f"\ndistance moyenne aux sources en fin d'été (hasard {RANDOM:.2f})")
        for k in ("sources, relatifs", "sources, absolus"):
            dist = means(data[k][REG], "distance_source")
            print(f"   {k:20} {np.nanmean(dist):.2f} ; populations sous le hasard "
                  f"{(dist < RANDOM).sum()}/{len(dist)} ; plage {np.nanmin(dist):.2f} à "
                  f"{np.nanmax(dist):.2f}")
        neutral = means(data["sources, relatifs"]["neutre à saisons"], "tourner_ete")
        mine = means(data["sources, relatifs"][REG], "tourner_ete")
        print(f"\nvirages (moteurs relatifs, sources) : {np.nanmean(mine):.1f} % contre neutre "
              f"{np.nanmean(neutral):.1f} % ; p = {format_p(permutation_test(mine, neutral, rng))}")
        print("\nvirages selon les pas depuis le dernier stimulus (moteurs relatifs, sources)")
        prof = turning(RUNS["sources, relatifs"])
        hits = 0
        for r, share in sorted(prof.items()):
            early, late = np.nanmean(share[1:3]), np.nanmean(share[5:])
            hits += early >= late + 5
            cells = " ".join("  ." if np.isnan(c) else f"{c:3.0f}" for c in share[:12])
            print(f"   pop {r:2d} : {cells}   1-2 : {early:4.0f} ; 5+ : {late:4.0f}")
        if prof:
            print(f"   populations où 1-2 dépasse 5+ d'au moins 5 points : {hits}/{len(prof)}")
        for k in ("sources, relatifs", "sources, absolus"):
            print(f"\nattracteurs et action, {k} : {REG}, neutre")
            for m in [*att.KINDS, *att.ACTION_KINDS]:
                a, b = means(data[k][REG], m), means(data[k]["neutre à saisons"], m)
                print(f"   {m:18}{np.nanmean(a):8.1f}{np.nanmean(b):8.1f}   "
                      f"p = {format_p(permutation_test(a, b, rng))}")


if __name__ == "__main__":
    main()
