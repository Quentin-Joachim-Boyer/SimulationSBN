"""Loi uniforme de la face « stimulus absent » et des mesures de structure, cerveaux de 3, 4
et 5 nœuds (poids dans [-2, 2]) : transitoires, longueurs de cycle, cycles visibles selon k,
mesures de l'action, PTBN, PSBN, parties contrôle par les poids.

    python experiments/attracteurs/loi_n.py

3 nœuds : sur 200 000 cerveaux tirés au hasard (la loi exacte est dans SIMULATION.md,
section 17) ; 4 et 5 nœuds : sur 200 000 cerveaux tirés au hasard. Journal :
journal/2026-12-20_cerveau-4-5.md.
"""

from __future__ import annotations

import numpy as np

from simsbn import attracteurs as att
from simsbn.structure import sampled_brain_law

SIZE = 200_000


def main():
    for n in (3, 4, 5):
        rng = np.random.default_rng([0, n, 99])
        brains = rng.integers(-2, 3, size=(SIZE, n, n))
        a = att.analyse(att.absent_maps(brains, n))
        longest_t = a["transient"].max(axis=1)
        longest_c = a["length"].max(axis=1)
        print(f"\n{n} nœuds ({1 << n} états) : plus long transitoire possible "
              f"{(1 << n) - 1} pas internes")  # fmt: skip
        share = {int(t): f"{100 * np.mean(longest_t == t):.1f} %" for t in np.unique(longest_t)}
        print("   plus long transitoire (pas internes) :", share)
        print(f"   transitoire d'au moins 7 pas internes : {100 * np.mean(longest_t >= 7):.2f} % ; "
              f"d'au moins 10 : {100 * np.mean(longest_t >= 10):.2f} %")  # fmt: skip
        share = {int(c): f"{100 * np.mean(longest_c == c):.2f} %" for c in np.unique(longest_c)}
        print("   plus long cycle :", share)
        print(f"   au moins deux attracteurs : {100 * np.mean(a['n_attractors'] >= 2):.1f} %")
        for k in (2, 3, 4, 5):
            law = att.sampled_law(2, k, n)
            act = att.sampled_action_law(2, k, n)
            print(
                f"   k = {k} : cycle visible {100 * law['cycle_visible']:5.1f} % ; "
                f"transitoire max en pas du milieu {-(-((1 << n) - 1) // k)} ; "
                + " ; ".join(f"{m} {100 * v:4.1f} %" for m, v in act.items())
            )
        law = sampled_brain_law(n, 2, SIZE)
        cells = [f"{m} {100 * v:.2f} % (± {100 * law[m + '_se']:.2f})"
                 for m, v in law.items() if not m.endswith("_se")]  # fmt: skip
        print("   structure :", " ; ".join(cells))


if __name__ == "__main__":
    main()
