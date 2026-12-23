"""Ce que rapporterait une hibernation (journal 2026-12-23_cout-differencie, 12 h 53).

Rejoue des populations du régime saisons jusqu'à la dernière année, relève l'énergie de chaque
agent au dernier pas de l'été et en déduit la survie à l'hiver qui suit pour deux conduites de
coût constant : rester actif et hiberner. Vérifie la prévision active sur l'hiver observé.

    PYTHONPATH=src python experiments/couts/potentiel_hiver.py --annees 20 [--echelle 10 ...]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "saisons_interne"))
import run  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--annees", type=int, required=True, help="durée de la série")
    parser.add_argument("--echelle", type=int, default=1)
    parser.add_argument("--cout-noeud", type=int, default=0)
    parser.add_argument("--populations", type=int, default=8)
    args = parser.parse_args()
    run.configure(winter=15, vide=True, division=100, forcage=1, eat_cost=1, inflow=800,
                  summer=300, rampe=1, depart=10, perception=True, relatif=True, tout=True,
                  sans_dechet=True, signal=True, commandee=True, saison_continue=True,
                  cout_noeud=args.cout_noeud, echelle=args.echelle)  # fmt: skip
    w = run.REGIMES["saisons"][0]
    active = w.upkeep + w.eat_cost + w.move_cost + w.node_cost  # manger, avancer, un nœud
    asleep = w.upkeep + 2 * w.node_cost  # un nœud du cerveau et h ouverts, aucun moteur
    y = args.annees - 1  # on rejoue les années 0 à y - 1, puis l'été de l'année y
    length = run.winter_of(y)
    print(f"coût par pas : actif {active}, hibernant {asleep} ; hiver de {length} pas")
    rows = []
    for r in range(args.populations):
        vie = run.naissance("saisons", r)
        run.live_years(vie, 0, y)
        for _ in range(run.SUMMER):
            vie.step()
        energy = vie.energy.copy()
        before = len(vie)
        for _ in range(length):
            vie.step()
        observed = len(vie) / before
        pred_active = np.mean(energy - length * active > 0)
        pred_asleep = np.mean(energy - length * asleep > 0)
        rows.append((observed, pred_active, pred_asleep))
        q = np.percentile(energy, [10, 50, 90]) / w.divide_at
        print(f"pop {r} : {before} agents ; énergie / seuil (10e, 50e, 90e centiles) "
              f"{q[0]:.2f} {q[1]:.2f} {q[2]:.2f} ; survie observée {observed:.2f}, prévue "
              f"active {pred_active:.2f}, hibernant {pred_asleep:.2f}")  # fmt: skip
    m = np.array(rows).mean(axis=0)
    print(f"moyenne : observée {m[0]:.3f}, active {m[1]:.3f}, hibernant {m[2]:.3f}, "
          f"rapport hibernant / active {m[2] / m[1]:.2f}")  # fmt: skip


if __name__ == "__main__":
    main()
