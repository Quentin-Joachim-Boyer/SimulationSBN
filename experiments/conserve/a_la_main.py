"""Agents construits à la main dans le monde à énergie constante (journal
2026-12-23_monde-conserve) : qui l'emporte, sans mutation ?

Cinq types, 60 agents chacun au départ, au hasard des cases : S (sédentaire : un nœud qui
s'entretient commande « ingérer »), V (vagabond : le même commande aussi « avancer »), X (V qui
ouvre h, h → avancer à −2 : vagabond l'été, sédentaire l'hiver), Y (S qui ouvre h, h → avancer
à +2 : l'inverse), P (deux nœuds en cycle, l'un commande « ingérer » : mange un pas sur deux).
Part de chaque type (par lignée de départ) et naissances par agent et par an.

    PYTHONPATH=src python experiments/conserve/a_la_main.py
"""

from __future__ import annotations

from dataclasses import replace
from multiprocessing import Pool

import numpy as np

from simsbn.modele import AVANCER, INGERER, Corps, K, Monde, Vie

TYPES = "SVXYP"
PAR_TYPE, ANNEES, REPS, RELEVES = 60, 60, 4, (10, 30, 60)
# le monde de l'essai (résultat 65), d'avant la référence du résultat 70
MONDE = Monde(energie_totale=19_000.0, division=100.0, hiver_cout=2.0)
CORPS = Corps()
C1, C2, H, I_, A_ = K, K + 1, 1, K + 3 + INGERER, K + 3 + AVANCER


def genome(t: str) -> np.ndarray:
    g = np.zeros((CORPS.d, CORPS.d), dtype=np.int64)
    if t == "P":
        g[C1, C2] = g[C2, C1] = g[C1, I_] = 1
        return g
    g[C1, C1] = g[C1, I_] = 1
    if t in "VX":
        g[C1, A_] = 1
    if t in "XY":
        g[C1, H] = 1
        g[H, A_] = -2 if t == "X" else 2
    return g


def une(tache):
    monde, r = tache
    rng = np.random.default_rng([7, r])
    g = np.array([genome(t) for t in TYPES for _ in range(PAR_TYPE)])
    v = Vie(g, monde, CORPS, rng, taux=0.0)
    v.cerveau[:] = 0
    v.cerveau[:, 0] = 1
    v.perception[:] = 0
    v.moteurs[:] = 0
    parts, naissances, pas_agents = {}, 0, 0
    for annee in range(1, ANNEES + 1):
        for _ in range(monde.annee):
            if annee > 10:
                pas_agents += len(v)
            v.step()
            if annee > 10:
                naissances += len(v.nes) // 2
        if annee in RELEVES:
            types = v.lignee // PAR_TYPE
            parts[annee] = np.bincount(types, minlength=len(TYPES)) / max(len(v), 1)
    return parts, naissances / (pas_agents / monde.annee), len(v)


def main():
    configs = []
    for d in (0.1, 0.5):
        for saisons in (False, True):
            monde = replace(MONDE, diffusion=d, saisons=saisons)
            configs.append((d, saisons, monde))
    with Pool(2) as pool:
        for d, saisons, monde in configs:
            out = pool.map(une, [(monde, r) for r in range(REPS)])
            regime = "saisons (hiver × 2)" if saisons else "sans saisons"
            print(f"d = {d}, {regime} :")
            for y in RELEVES:
                parts = np.mean([o[0][y] for o in out], axis=0)
                texte = "  ".join(f"{t} {p:.2f}" for t, p in zip(TYPES, parts, strict=True))
                print(f"  année {y:>2} : {texte}")
            naissances, effectif = np.mean([o[1] for o in out]), np.mean([o[2] for o in out])
            print(f"  naissances par agent et par an (années 11 à {ANNEES}) : {naissances:.3f} ;"
                  f" effectif final {effectif:.0f}")  # fmt: skip


if __name__ == "__main__":
    main()
