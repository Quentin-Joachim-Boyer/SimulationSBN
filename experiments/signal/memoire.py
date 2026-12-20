"""Le signal d'hiver est-il gardé en mémoire ? (journal 2026-12-20_signal-hiver)

Pour chaque agent des populations finales : son cerveau part de chacun de ses 2^n états, vit
``BURN`` pas du milieu d'un été où un repas réussit au hasard une fois sur deux (``MEAL``), puis
reçoit, ou non, le signal d'hiver, et vit ``STEPS`` pas sans stimulus (un hiver sans repas).
Mesures par agent :

- ``effet`` : mouvement (avancer ou tourner) sans signal moins mouvement avec signal, sur les
  ``STEPS`` pas ;
- ``memoire`` : part des départs pour lesquels le signal retient durablement le mouvement :
  entre les pas 3 et 14 après le signal (12 pas, un multiple des périodes 2, 3 et 4, pour
  qu'un simple décalage de phase d'un cycle ne compte pas), l'agent bouge au moins 0,2 de
  moins que sans signal ; un agent « retient » le signal si c'est vrai pour la moitié des
  départs au moins ;
- ``economie`` et ``memoire_cout`` (ajoutées après la lecture de S4, où le signal fait surtout
  manger moins l'hiver) : la même chose sur le coût d'un pas (manger 5, chaque moteur de
  mouvement 1) ; l'agent « économise » si, pour la moitié des départs au moins, un pas coûte
  au moins 0,5 de moins avec le signal entre les pas 3 et 14 ;
- ``verrou_lu`` : la même mesure que dans run.py, agent par agent ; ``controle`` : le cerveau
  a au moins un nœud de contrôle (qui garde sa valeur sans entrée), verrou ou non.

Les mêmes mesures sur des génotypes tirés au hasard donnent la loi.

    PYTHONPATH=src python experiments/signal/memoire.py SORTIE [--cerveau 4]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plafond  # noqa: E402

from simsbn.monde import read_motors, step_brains_perception  # noqa: E402
from simsbn.stats import format_p, permutation_test  # noqa: E402

run = plafond.run
BURN, STEPS, LATE, MEAL = 30, 15, slice(3, 15), 0.5


def configure(cerveau: int, printemps: bool = False) -> None:
    run.configure(winter=15, vide=True, division=100, forcage=1, eat_cost=5, inflow=400,
                  summer=300, rampe=1, depart=10, perception=True, relatif=True, sources=1,
                  rayon=8, diffusion=0.5, pourriture=0.03, tout=True, sans_dechet=True,
                  signal=True, cerveau=cerveau, printemps=printemps)  # fmt: skip


def world_step(pop, brain, cue, stimulus=None):
    corps = run.CORPS
    silent = np.zeros(len(pop), dtype=np.int64)
    stimulus = silent if stimulus is None else stimulus
    motor = None
    for tick in range(corps.ticks):
        forced = tick < corps.forced_ticks
        previous = brain
        sense, pulse = (stimulus, cue) if forced else (silent, silent)
        brain = step_brains_perception(pop, sense, previous, pulse)
        read = previous if corps.delay else brain
        motor = read_motors(pop, read, corps.arch.n_in)
    return brain, motor


def memory(population: np.ndarray, chunk: int = 4000, seed: int = 0) -> dict[str, np.ndarray]:
    corps = run.CORPS
    n = corps.arch.n_brain
    states = (np.arange(2**n)[:, None] >> np.arange(n)) & 1
    moving = [i for i, m in enumerate(corps.motors) if m in ("avancer", "droite", "gauche")]
    effect, kept, saving, kept_cost = [], [], [], []
    world = run.REGIMES["saisons"][0]
    eat = corps.motors.index("ingérer")
    rng = np.random.default_rng(seed)
    for start in range(0, len(population), chunk):
        pop = np.repeat(population[start : start + chunk], 2**n, axis=0)
        brain = np.tile(states, (len(pop) // 2**n, 1))
        zero = np.zeros(len(pop), dtype=np.int64)
        for _ in range(BURN):  # un été : repas au hasard
            meals = (rng.random(len(pop)) < MEAL).astype(np.int64)
            brain, _ = world_step(pop, brain, zero, meals)
        runs = []
        for pulse in (0, 1):
            b, seq = brain.copy(), []
            for t in range(STEPS):
                b, motor = world_step(pop, b, zero + pulse * (t == 0))
                seq.append(motor)
            runs.append(np.stack(seq, axis=1))  # (agents × états, pas, moteurs)
        moves = [r[:, :, moving].any(axis=2) for r in runs]
        move = [m.mean(axis=1) for m in moves]
        differ = moves[0][:, LATE].mean(axis=1) - moves[1][:, LATE].mean(axis=1) >= 0.2
        effect.append((move[0] - move[1]).reshape(-1, 2**n).mean(axis=1))
        kept.append(differ.reshape(-1, 2**n).mean(axis=1))
        costs = [world.eat_cost * r[:, :, eat] + world.move_cost * r[:, :, moving].sum(axis=2)
                 for r in runs]  # fmt: skip
        late = costs[0][:, LATE].mean(axis=1) - costs[1][:, LATE].mean(axis=1)
        saving.append(late.reshape(-1, 2**n).mean(axis=1))
        kept_cost.append((late >= 0.5).reshape(-1, 2**n).mean(axis=1))
    k = corps.arch.n_in
    e, h = population[:, 0, k : k + n], population[:, 1, k : k + n]
    core = population[:, k:, k:]
    control = run.control_nodes(core, n)
    out = core[:, :n, :] != 0
    out[:, np.arange(n), np.arange(n)] = False
    latch = (control & (h * e < 0) & out.any(axis=2)).any(axis=1)
    return {"effet": np.concatenate(effect), "memoire": np.concatenate(kept), "verrou_lu": latch,
            "controle": control.any(axis=1), "economie": np.concatenate(saving),
            "memoire_cout": np.concatenate(kept_cost)}  # fmt: skip


WINTER, QUIET, WAKE = 15, 5, 3


def wake(population: np.ndarray, chunk: int = 4000, seed: int = 0) -> dict[str, np.ndarray]:
    """Signal de printemps (journal 2026-12-20_signal-hiver, 19 h 39) : un été à repas au
    hasard, ``WINTER`` pas sans repas ni signal, puis le signal ou non, sans repas. Par
    agent : part des départs où il dort (aucun moteur pendant les ``QUIET`` derniers pas
    d'hiver), et où le signal le réveille (il dort, tente de manger dans les ``WAKE`` pas
    après le signal, et pas sans le signal)."""
    corps = run.CORPS
    n = corps.arch.n_brain
    states = (np.arange(2**n)[:, None] >> np.arange(n)) & 1
    eat = corps.motors.index("ingérer")
    asleep, woken = [], []
    rng = np.random.default_rng(seed)
    for start in range(0, len(population), chunk):
        pop = np.repeat(population[start : start + chunk], 2**n, axis=0)
        brain = np.tile(states, (len(pop) // 2**n, 1))
        zero = np.zeros(len(pop), dtype=np.int64)
        for _ in range(BURN):
            meals = (rng.random(len(pop)) < MEAL).astype(np.int64)
            brain, _ = world_step(pop, brain, zero, meals)
        quiet = np.ones(len(pop), dtype=bool)
        for t in range(WINTER):
            brain, motor = world_step(pop, brain, zero)
            if t >= WINTER - QUIET:
                quiet &= ~motor.any(axis=1)
        ate = []
        for pulse in (0, 1):
            b, tried = brain.copy(), np.zeros(len(pop), dtype=bool)
            for t in range(WAKE):
                b, motor = world_step(pop, b, zero + pulse * (t == 0))
                tried |= motor[:, eat] > 0
            ate.append(tried)
        up = quiet & ate[1] & ~ate[0]
        asleep.append(quiet.reshape(-1, 2**n).mean(axis=1))
        woken.append(up.reshape(-1, 2**n).mean(axis=1))
    return {"dort": np.concatenate(asleep), "reveil": np.concatenate(woken)}


def main_spring(stem: str, cerveau: int) -> None:
    configure(cerveau, printemps=True)
    data = np.load(run.HERE / "out" / f"{stem}_final.npz")
    law = run.CORPS.random(np.random.default_rng(0), 20_000, 2).astype(np.int64)
    by = {"loi (hasard)": [wake(law)]}
    regimes = [k.split("|")[0] for k in data.files if k.endswith("|population")]
    for regime in dict.fromkeys(regimes):
        keys = [k for k in data.files if k.startswith(f"{regime}|") and k.endswith("|population")]
        by[regime] = [wake(data[k].astype(np.int64)) for k in keys if len(data[k])]
    share = {}
    for name, pops in by.items():
        sleep = np.array([(p["dort"] >= 0.5).mean() for p in pops])
        up = np.array([(p["reveil"] >= 0.5).mean() for p in pops])
        share[name] = up
        print(
            f"{name:24} dort {sleep.mean():.3f}  hiberne (réveillé par le signal) "
            f"{up.mean():.3f}   par population : {' '.join(f'{v:.2f}' for v in up)}"
        )
    for other in [k for k in share if k not in ("saisons", "loi (hasard)")]:
        if "saisons" in share:
            p = permutation_test(share["saisons"], share[other], np.random.default_rng(0))
            print(f"hiberne, saisons contre {other} : p {format_p(p)} (permutation)")


def summary(name: str, values: dict[str, np.ndarray]) -> None:
    eff, mem, latch, ctrl = (values[m] for m in ("effet", "memoire", "verrou_lu", "controle"))
    held = mem >= 0.5
    print(f"{name:24} agents {len(eff):6}  effet {eff.mean():+.3f}  retient {held.mean():.3f}"
          f"  dont verrou {(held & latch).mean():.3f}, autre contrôle "
          f"{(held & ctrl & ~latch).mean():.3f}, sans nœud de contrôle {(held & ~ctrl).mean():.3f}"
          f"  | verrou_lu {latch.mean():.3f}  contrôle {ctrl.mean():.3f}")  # fmt: skip
    eco, cost = values["economie"], values["memoire_cout"] >= 0.5
    print(
        f"{'':24} coût : économie {eco.mean():+.3f} par pas  économise {cost.mean():.3f}"
        f"  dont verrou {(cost & latch).mean():.3f}, autre contrôle "
        f"{(cost & ctrl & ~latch).mean():.3f}, sans nœud de contrôle {(cost & ~ctrl).mean():.3f}"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stem")
    parser.add_argument("--cerveau", type=int, default=3)
    parser.add_argument("--printemps", action="store_true", help="signal au début de l'été")
    args = parser.parse_args()
    if args.printemps:
        return main_spring(args.stem, args.cerveau)
    configure(args.cerveau)
    data = np.load(run.HERE / "out" / f"{args.stem}_final.npz")
    law = run.CORPS.random(np.random.default_rng(0), 20_000, 2).astype(np.int64)
    summary("loi (hasard)", memory(law))
    held_by = {}
    regimes = [k.split("|")[0] for k in data.files if k.endswith("|population")]
    for regime in dict.fromkeys(regimes):
        keys = [k for k in data.files if k.startswith(f"{regime}|") and k.endswith("|population")]
        per_pop = [memory(data[k].astype(np.int64)) for k in keys if len(data[k])]
        if not per_pop:
            continue
        pooled = {m: np.concatenate([p[m] for p in per_pop]) for m in per_pop[0]}
        summary(f"{regime} ({len(per_pop)} pop.)", pooled)
        held = np.array([(p["memoire"] >= 0.5).mean() for p in per_pop])
        saved = np.array([(p["memoire_cout"] >= 0.5).mean() for p in per_pop])
        eco = np.array([p["economie"].mean() for p in per_pop])
        held_by[regime] = {"retient": held, "économise": saved, "économie": eco}
        print(f"   par population, retient : {' '.join(f'{v:.2f}' for v in held)}")
        print(f"   par population, économise : {' '.join(f'{v:.2f}' for v in saved)}")
    neutral = [r for r in held_by if r.startswith("neutre")]
    for other in ["sans saisons", *neutral]:
        if "saisons" not in held_by or other not in held_by:
            continue
        for m in ("retient", "économise", "économie"):
            a, b = held_by["saisons"][m], held_by[other][m]
            p = permutation_test(a, b, np.random.default_rng(0))
            print(f"{m}, moyenne des populations : saisons {a.mean():+.3f}, {other} "
                  f"{b.mean():+.3f}, p {format_p(p)} (permutation)")  # fmt: skip


if __name__ == "__main__":
    main()
