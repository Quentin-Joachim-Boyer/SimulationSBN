"""Une PO de deux nœuds qui refait le comportement des agents évolués du résultat 49
(journal 2026-12-20_signal-hiver, demande de Quentin, 19 h 21).

Comportement d'un cerveau : ce que décident ses moteurs à chaque pas, après un repas, pour
toutes les suites de repas et d'échecs des ``L`` pas suivants (2^L suites), calculé avec les
fonctions de la simulation (k = 3, impulsion, lecture retardée). Il n'est défini que si la
réponse ne dépend pas de l'état du cerveau avant le repas (on essaie les 2^n états).

On regroupe les agents évolués (régime saisons, populations finales) par comportement, puis on
cherche, pour les comportements les plus fréquents, une PO de deux nœuds a, b (poids internes
dans [−2, 2], arcs de e −E, 0 ou +E, moteurs lisant a et b avec des poids dans [−2, 2]) qui
donne exactement le même comportement.

    PYTHONPATH=src python experiments/signal/po2.py
"""

from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np

from simsbn.monde import read_motors, step_brains_perception

OUT = Path(__file__).resolve().parents[1] / "saisons_interne" / "out"
STEM49 = ("hiver_vide_15_division_100_ete300_impulsion_apport400_manger5_rampe1_depart10"
          "_perception_relatif_sources1r8_diffusion0.5_pourriture0.03_toutmanger_sansdechet"
          "_18900pas")  # fmt: skip
L, TICKS, E, B = 7, 3, 7, 2
SEQS = np.array(list(itertools.product((0, 1), repeat=L)), dtype=np.int64)  # (2^L, L)
INPUTS = np.concatenate([np.ones((len(SEQS), 1), np.int64), SEQS], axis=1)  # repas, puis la suite


def tables(pop: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pour chaque génotype et chaque état (entier, bit i = nœud i) : état après un pas
    interne sans stimulus (``T0``) et avec stimulus (``T1``), et moteurs lus sur cet état
    (``M``), calculés avec les fonctions de la simulation."""
    pop = np.asarray(pop, dtype=np.int64)
    n, s = 3, 8
    bits = (np.arange(s)[:, None] >> np.arange(n)) & 1
    big = np.repeat(pop, s, axis=0)
    brain = np.tile(bits, (len(pop), 1))
    code = lambda b: (b * (1 << np.arange(n))).sum(axis=1).reshape(len(pop), s)  # noqa: E731
    t0 = code(step_brains_perception(big, np.zeros(len(big), np.int64), brain))
    t1 = code(step_brains_perception(big, np.ones(len(big), np.int64), brain))
    motors = read_motors(big, brain, 1).reshape(len(pop), s, -1)
    return t0, t1, motors


def responses(pop: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Moteurs décidés ``(N, départs, suites, L + 1, moteurs)`` et états lus par les moteurs
    ``(N, départs, suites, L + 1)``, pour les 8 états de départ. Un pas du milieu : le
    stimulus au premier pas interne, puis deux sans ; les moteurs lisent l'état après le
    deuxième pas interne (lecture retardée, k = 3)."""
    t0, t1, m = tables(pop)
    rows = np.arange(len(pop))[:, None, None]
    state = np.broadcast_to(np.arange(8)[None, :, None], (len(pop), 8, len(SEQS))).copy()
    reads = []
    for t in range(L + 1):
        e = INPUTS[None, None, :, t]
        state = np.where(e == 1, t1[rows, state], t0[rows, state])  # premier pas interne
        read = t0[rows, state]  # deuxième pas interne : état lu par les moteurs
        state = t0[rows, read]  # troisième
        reads.append(read)
    reads = np.stack(reads, axis=-1)  # (N, départs, suites, L + 1)
    return m[rows[..., None], reads], reads


def behaviour(pop: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Comportement de chaque génotype (``(N, suites, L + 1, moteurs)``) et s'il est défini
    (le même pour tous les états de départ)."""
    motors, _ = responses(pop)
    defined = (motors == motors[:, :1]).all(axis=(1, 2, 3, 4))
    return motors[:, 0], defined


def po2_dynamics() -> tuple[np.ndarray, np.ndarray]:
    """Toutes les PO de deux nœuds (a = nœud 2, b = nœud 3 ; nœud 1 isolé, toujours éteint),
    sans moteurs, et les états (a, b) lus par les moteurs, quand ils ne dépendent pas de
    l'état de départ."""
    values = range(-B, B + 1)
    configs = []
    for w in itertools.product(values, repeat=4):
        for ea, eb in itertools.product((-E, 0, E), repeat=2):
            g = np.zeros((8, 8), dtype=np.int64)
            g[2, 2], g[2, 3], g[3, 2], g[3, 3] = w
            g[0, 2], g[0, 3] = ea, eb
            configs.append(g)
    configs = np.array(configs)
    _, reads = responses(configs)
    ab = np.stack([(reads >> 1) & 1, (reads >> 2) & 1], axis=-1)  # (N, départs, suites, pas, 2)
    defined = (ab == ab[:, :1]).all(axis=(1, 2, 3, 4))
    return configs[defined], ab[defined, 0]


def match(target: np.ndarray, configs: np.ndarray, ab: np.ndarray) -> list[np.ndarray]:
    """PO de deux nœuds (moteurs compris) dont le comportement est ``target``
    (``(suites, L + 1, moteurs)``)."""
    pairs = np.array(list(itertools.product(range(-B, B + 1), repeat=2)))  # (25, 2)
    lit = np.einsum("nstk,pk->npst", ab, pairs) > 0  # (N, 25, suites, pas)
    found = []
    choice = []
    for m in range(target.shape[-1]):
        ok = (lit == target[None, None, :, :, m].astype(bool)).all(axis=(2, 3))  # (N, 25)
        choice.append(ok)
    good = np.flatnonzero(np.all([c.any(axis=1) for c in choice], axis=0))
    for i in good:
        g = configs[i].copy()
        for m, c in enumerate(choice):
            wa, wb = pairs[np.flatnonzero(c[i])[0]]
            g[2, 4 + m], g[3, 4 + m] = wa, wb
        found.append(g)
    return found


def word(motors_row) -> str:
    """Moteurs décidés pas à pas, en lettres : I ingérer, A avancer, D droite, G gauche."""
    return " ".join("".join(c for c, v in zip("IADG", m, strict=True) if v) or "–"
                    for m in motors_row)  # fmt: skip


def main(stem: str = STEM49, out: str = "po2_comportements.npz"):
    data = np.load(OUT / f"{stem}_final.npz")
    keys = [k for k in data.files if k.startswith("saisons|") and k.endswith("|population")]
    pool = np.concatenate([data[k] for k in keys if len(data[k])]).astype(np.int64)
    if pool.shape[1] == 9:  # avec le nœud h du signal : l'été, h est éteint, on l'enlève
        keep = [0, 2, 3, 4, 5, 6, 7, 8]
        pool = pool[:, keep][:, :, keep]
    motors, defined = behaviour(pool)
    print(f"agents évolués : {len(pool)} ; comportement défini après un repas : "
          f"{defined.mean():.1%}")  # fmt: skip
    flat = motors[defined].reshape(defined.sum(), -1)
    kinds, inverse, counts = np.unique(flat, axis=0, return_inverse=True, return_counts=True)
    order = np.argsort(-counts)
    print(f"comportements distincts : {len(kinds)} ; les plus fréquents : {counts[order[:8]]}")
    configs, ab = po2_dynamics()
    print(f"PO de deux nœuds à réponse définie : {len(configs)}")
    shape = motors.shape[1:]
    replicable = np.zeros(len(kinds), dtype=bool)
    for j in range(len(kinds)):
        replicable[j] = bool(match(kinds[j].reshape(shape), configs, ab))
    share = counts[replicable].sum() / len(pool)
    print(f"comportements qu'une PO de deux nœuds refait : {replicable.sum()} sur {len(kinds)}, "
          f"portés par {share:.1%} des agents évolués")  # fmt: skip
    fail = int(np.flatnonzero((SEQS == 0).all(axis=1))[0])
    for rank, j in enumerate(order[:5]):
        found = match(kinds[j].reshape(shape), configs, ab)
        print(f"comportement {rank + 1} ({counts[j]} agents) : {len(found)} PO de deux nœuds ;"
              f" repas puis échecs : {word(kinds[j].reshape(shape)[fail])}")  # fmt: skip
    np.savez(OUT / out, kinds=kinds, counts=counts, replicable=replicable,
             shape=np.array(shape), pool=pool, defined=defined, inverse=inverse)  # fmt: skip


def same_behaviour(rank: int = 2) -> np.ndarray:
    """Génotypes évolués (9 × 9, h sans arcs) du comportement de rang ``rank``."""
    z = np.load(OUT / "po2_comportements.npz")
    j = np.argsort(-z["counts"])[rank - 1]
    agents = np.flatnonzero(z["defined"])[z["inverse"] == j]
    pick = z["pool"][agents]
    out = np.zeros((len(pick), 9, 9), dtype=np.int64)
    old = [0, 2, 3, 4, 5, 6, 7, 8]
    out[np.ix_(range(len(pick)), old, old)] = pick
    return out


def duel(args):
    """Sans mutation : 150 clones de A (ou de B, sans verrou) contre 150 évolués du même
    comportement d'été ; part de A (ou B) à la fin de chaque année."""
    import plafond

    from simsbn.monde import Vie

    mine, r = args
    plafond.configure()
    run = plafond.run
    rng = np.random.default_rng([2026, 12, 20, 21, r])
    g = plafond.hand_built(mine == "A")
    rivals = same_behaviour()
    half = plafond.N // 2
    population = np.concatenate([np.repeat(g[None], half, 0),
                                 rivals[rng.integers(0, len(rivals), half)]])  # fmt: skip
    vie = Vie(population, run.REGIMES["saisons"][0], rng, 0.0, 2, run.CORPS, par_poids=True)
    vie.cue_world = run.REGIMES["saisons"][0]
    share = []
    for year in range(plafond.YEARS):
        run.live_years(vie, year, 1)
        share.append((vie.population == g).all(axis=(1, 2)).mean() if len(vie) else np.nan)
    return mine, r, share


def competition():
    import sys
    from multiprocessing import Pool

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    with Pool(2) as pool:
        out = pool.map(duel, [(k, r) for k in ("B", "A") for r in range(6)])
    for mine in ("B", "A"):
        rows = np.array([s for k, _, s in sorted(out, key=lambda x: x[1]) if k == mine])
        label = "A (verrou)" if mine == "A" else "B (sans verrou)"
        print(f"{label} contre les évolués du même comportement d'été : part par année")
        print("   moyenne", " ".join(f"{v:.2f}" for v in np.nanmean(rows, axis=0)))
        print("   fin    ", " ".join(f"{v:.2f}" for v in rows[:, -1]))


if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if "--competition" in sys.argv:
        competition()
    elif len(sys.argv) > 1:  # PYTHONPATH=src python po2.py SORTIE [FICHIER]
        main(sys.argv[1], *(sys.argv[2:3] or ["po2_" + sys.argv[1][-40:] + ".npz"]))
    else:
        main()
