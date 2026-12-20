"""Ce qu'un cerveau de 3 nœuds peut faire en hiver, et ce que font les agents évolués
(journal 2026-12-20_convergence, protocole 2).

1. Calcul exact sur les 5^9 cerveaux de 3 nœuds (poids entiers dans [−2, 2]), k = 3 : pour
   chaque attracteur de la face « stimulus absent » et chaque phase, la suite des états lus
   par les moteurs (un tous les k pas internes, avec un pas de retard comme dans la
   simulation) ; puis la plus petite part de pas où « ingérer » peut être allumé, au moins
   une fois par période (sinon l'énergie ne monte jamais et le stimulus ne revient pas),
   sur les 125 lectures possibles (moteur à seuil sans biais, poids dans [−2, 2]).
2. Agents évolués (populations finales, régime saisons, fin d'hiver : ils sont sur leur
   attracteur d'hiver) : période, part des pas à manger, nombre de moteurs de direction
   allumés, coût d'un pas d'hiver = 1 + ingérer + directions (hors poison).

    PYTHONPATH=src python experiments/convergence/hiver_possible.py
"""

from __future__ import annotations

from itertools import product
from pathlib import Path

import numpy as np

from simsbn import attracteurs as att

N, B, K = 3, 2, 3
S = 1 << N
OUT = Path(__file__).resolve().parents[1] / "saisons_interne" / "out"
BASE = "hiver_vide_25_division_100_ete300_impulsion_apport800_rampe1_depart20"
CHUNK = 250_000


def readout_masks() -> np.ndarray:
    """Ensemble des états où « ingérer » est allumé, pour chacune des 125 lectures."""
    bits = att.state_bits(N)
    weights = np.array(list(product(range(-B, B + 1), repeat=N)))
    on = (bits @ weights.T > 0).T  # (125, 8)
    return (on * (1 << np.arange(S))).sum(axis=1)


def min_fraction_table(masks: np.ndarray) -> np.ndarray:
    """Pour chaque ensemble R d'états lus (masque sur 8 bits) : plus petite part
    |lecture ∩ R| / |R| non nulle ; 0 si aucune lecture ne mange jamais sur R (piège)."""
    pop = np.array([bin(x).count("1") for x in range(256)])
    table = np.zeros(256)
    for r in range(1, 256):
        inter = pop[masks & r]
        inter = inter[inter > 0]
        table[r] = inter.min() / pop[r] if len(inter) else 0.0
    return table


def read_sets(maps: np.ndarray) -> np.ndarray:
    """``(M, 8)`` : masque des états lus sur le cycle atteint depuis chaque état de départ,
    pour la phase où le pas du monde commence sur l'état du cycle f^S(x)."""
    rows = np.arange(len(maps))[:, None]
    x = np.tile(np.arange(S), (len(maps), 1))
    for _ in range(S):
        x = maps[rows, x]
    mask = np.zeros_like(x)
    state = x
    for _ in range(S):  # S pas du monde couvrent toute période (≤ 7)
        for _ in range(K):
            before, state = state, maps[rows, state]
        mask |= 1 << before
    return mask


def enumerate_brains() -> dict:
    masks = readout_masks()
    table = min_fraction_table(masks)
    values = np.arange(-B, B + 1)
    total = B * 2 + 1
    count = total ** (N * N)
    best = np.ones(count)  # plus petite part de repas sur un attracteur non nul
    period_max = np.zeros(count, dtype=np.int64)
    all_weights = np.array(list(product(values, repeat=N * N)), dtype=np.int64)
    pop = np.array([bin(x).count("1") for x in range(256)])
    for start in range(0, count, CHUNK):
        w = all_weights[start : start + CHUNK].reshape(-1, N, N)
        maps = att.absent_maps(w, N)
        r = read_sets(maps)  # les départs couvrent toutes les phases de chaque cycle
        frac = table[r]
        frac[r == 1] = np.inf  # l'état nul seul : piège, pas une stratégie
        frac[frac == 0] = np.inf  # aucune lecture ne mange : piège
        best[start : start + CHUNK] = frac.min(axis=1)
        period = np.where(r == 1, 0, pop[r])
        period_max[start : start + CHUNK] = period.max(axis=1)
    return {"best": best, "period_max": period_max, "masks": masks}


def evolved(suffix: str, n_in: int) -> dict[str, np.ndarray]:
    """Comportement d'hiver des agents finaux du régime saisons."""
    data = np.load(OUT / f"{BASE}{suffix}_final.npz")
    eat, dirs, period = [], [], []
    for key in data.files:
        if not key.startswith("saisons|") or not key.endswith("|population"):
            continue
        population = data[key].astype(np.int64)
        if not len(population):
            continue
        brain = data[key.replace("population", "brain")].astype(np.int64)
        core = population[:, n_in:, n_in:]
        maps = att.absent_maps(core, N)
        rows = np.arange(len(core))
        x = att.state_index(brain)
        for _ in range(S):
            x = maps[rows, x]
        length = att.analyse(maps)["length"][rows, x]
        bits = att.state_bits(N)
        motors = np.einsum("si,nim->nsm", bits, core[:, :N, N:]) > 0  # (agents, états, 5)
        e = np.zeros(len(core))
        d = np.zeros(len(core))
        state = x
        steps = 140  # multiple commun des périodes possibles (1, 2, 4, 5, 7)
        for _ in range(steps):
            for _ in range(K):
                before, state = state, maps[rows, state]
            e += motors[rows, before, 0]
            d += motors[rows, before, 1:].sum(axis=1)
        eat.append(e / steps)
        dirs.append(d / steps)
        period.append(length // np.gcd(length, K))
    return {"eat": np.concatenate(eat), "dirs": np.concatenate(dirs),
            "period": np.concatenate(period)}  # fmt: skip


def main() -> None:
    res = enumerate_brains()
    best, pmax = res["best"], res["period_max"]
    print("1. Tous les cerveaux de 3 nœuds (loi uniforme, 5^9), k = 3")
    print("   période visible maximale (pas du monde) sur un attracteur non nul :")
    for p in range(1, S):
        share = (pmax == p).mean()
        if share:
            print(f"     {p} : {100 * share:6.2f} % des cerveaux")
    print(f"   plus petite part de repas possible (au moins un repas par période) : "
          f"{best[np.isfinite(best)].min():.3f}")
    for cut, name in ((1.0, "1"), (0.5, "1/2"), (1 / 3, "1/3"), (0.25, "1/4"), (0.2, "1/5")):
        share = (best <= cut + 1e-9).mean()
        print(f"     cerveaux qui permettent de manger au plus {name:>3} des pas : "
              f"{100 * share:6.2f} %")
    print(f"     cerveaux sans attracteur non nul où manger (piège seul) : "
          f"{100 * np.isinf(best).mean():.2f} %")

    for label, suffix, n_in in (("référence", "", 0), ("arcs de perception", "_perception", 1)):
        ev = evolved(suffix, n_in)
        cost = 1 + ev["eat"] + ev["dirs"]
        print(f"\n2. Agents évolués, {label} (régime saisons, {len(cost)} agents finaux)")
        print(f"   part des pas à manger {ev['eat'].mean():.3f} ; moteurs de direction allumés "
              f"par pas {ev['dirs'].mean():.2f} ; coût d'un pas d'hiver {cost.mean():.2f} "
              f"(médiane {np.median(cost):.2f})")
        for p in np.unique(ev["period"]):
            sel = ev["period"] == p
            print(f"     période {p} : {100 * sel.mean():5.1f} % des agents, manger "
                  f"{ev['eat'][sel].mean():.2f}, directions {ev['dirs'][sel].mean():.2f}, "
                  f"coût {cost[sel].mean():.2f}")
        print(f"   agents qui mangent au plus 1/4 des pas (et au moins une fois) : "
              f"{100 * ((ev['eat'] <= 0.25) & (ev['eat'] > 0)).mean():.1f} % ; "
              f"sans aucun repas : {100 * (ev['eat'] == 0).mean():.1f} % ; "
              f"sans direction : {100 * (ev['dirs'] == 0).mean():.1f} %")


if __name__ == "__main__":
    main()
