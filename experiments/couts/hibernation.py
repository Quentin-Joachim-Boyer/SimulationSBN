"""Le réseau d'hibernation existe-t-il, et à quelle distance des génotypes évolués ?
(journal 2026-12-23_hibernation-acces).

Un agent seul, simulé pas à pas avec la règle des perceptions commandées (k = 1) sur un
calendrier fixe : ``ETE`` pas d'été, un hiver, ``PRINTEMPS`` pas d'été. h vaut 1 l'hiver ; e
vaut 1 l'été quand l'agent a mangé au pas (nourriture partout), 0 l'hiver.

    PYTHONPATH=src python experiments/couts/hibernation.py [--hiver 15] [--verifier]
"""

from __future__ import annotations

import argparse
import copy
import itertools
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "saisons_interne"))
import run  # noqa: E402

from simsbn.monde import Vie  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "saisons_interne" / "out"
ETE, PRINTEMPS = 100, 30
K, N = 2, 3  # nœuds de perception (e, h), nœuds du cerveau ; puis 4 moteurs
EAT, ADVANCE = 0, 1  # colonnes des moteurs « ingérer » et « avancer »
STEMS = {
    "R0": "hiver_vide_15_division_100_ete300_impulsion_apport800_rampe1_depart10_perception_"
    "relatif_toutmanger_sansdechet_signal_commandee_saisoncontinue_6300pas",
    "R01": "hiver_vide_15_division_100_ete300_impulsion_apport800_rampe1_depart10_perception_"
    "relatif_toutmanger_sansdechet_signal_commandee_saisoncontinue_coutnoeud1_echelle10_11025pas",
}


def configure(echelle: int = 1, cout_noeud: int = 0, hiver: int = 15, gradue: bool = False):
    """Le monde des séries (la rampe ne compte pas ici : le protocole a son calendrier)."""
    run.configure(winter=hiver, vide=True, division=100, forcage=1, eat_cost=1, inflow=800,
                  summer=300, rampe=1, depart=10, perception=True, relatif=True, tout=True,
                  sans_dechet=True, signal=True, commandee=True, saison_continue=True,
                  cout_noeud=cout_noeud, echelle=echelle, e_gradue=gradue)  # fmt: skip


def graded_costs():
    """Pour la mesure e graduée : (gain d'une case pleine, métabolisme, manger, chaque moteur
    de déplacement, chaque nœud) du monde configuré, ou None avec e binaire."""
    if not run.CORPS.e_gradue:
        return None
    w = run.REGIMES["saisons"][0]
    return w.gain * w.food_cap, w.upkeep, w.eat_cost, w.move_cost, w.node_cost


def simulate(pop, brain, perc, motor, seasons, states: bool = False, graded=None):
    """Moteurs agissant à chaque pas, ``(T, N, 4)``. ``seasons`` : True pour un pas d'été. Au
    pas t : l'action est ``motor`` ; e = « a mangé » l'été, 0 l'hiver ; h = 1 l'hiver ; puis
    perceptions et cerveau lisent le cerveau du pas, et les moteurs suivants aussi. Avec
    ``states``, rend aussi les états du cerveau et des perceptions à chaque pas. Avec ``graded``
    (voir :func:`graded_costs`), e est la mesure graduée et signée : (gain × cap si l'agent a
    mangé l'été, case pleine et seul − coût du pas) / (gain × cap), coût du pas compté sur les
    moteurs qui agissent et les nœuds allumés."""
    pop = pop.astype(np.int64)
    w_bb, w_pb = pop[:, K : K + N, K : K + N], pop[:, :K, K : K + N]
    w_bp, w_bm = pop[:, K : K + N, :K], pop[:, K : K + N, K + N :]
    brain, perc, motor = brain.astype(np.int64), perc.astype(np.int64), motor.astype(np.int64)
    rec = np.zeros((len(seasons), len(pop), w_bm.shape[2]), dtype=np.int8)
    brains = np.zeros((len(seasons), len(pop), N), dtype=np.int8)
    percs = np.zeros((len(seasons), len(pop), K), dtype=np.int8)
    for t, summer in enumerate(seasons):
        rec[t], brains[t], percs[t] = motor, brain, perc
        if graded is None:
            e = motor[:, EAT] if summer else np.zeros(len(pop), dtype=np.int64)
        else:
            full, upkeep, eat_c, move_c, node_c = graded
            cost = (upkeep + eat_c * motor[:, EAT] + move_c * motor[:, EAT + 1 :].sum(1)
                    + node_c * (brain.sum(1) + perc.sum(1)))  # fmt: skip
            gain = full * motor[:, EAT] if summer else 0
            e = np.clip((gain - cost) / full, -1.0, 1.0)
        h = np.full(len(pop), 0 if summer else 1)
        inputs = perc * np.stack([e, h], axis=1)
        new_perc = (np.einsum("ni,nij->nj", brain, w_bp) > 0).astype(np.int64)
        new_brain = np.einsum("ni,nij->nj", brain, w_bb) + np.einsum("ni,nij->nj", inputs, w_pb)
        motor = (np.einsum("ni,nij->nj", brain, w_bm) > 0).astype(np.int64)
        brain, perc = (new_brain > 0).astype(np.int64), new_perc
    return (rec, brains, percs) if states else rec


def calendar(hiver: int) -> np.ndarray:
    return np.array([True] * ETE + [False] * hiver + [True] * PRINTEMPS)


def hibernates(rec, hiver: int) -> np.ndarray:
    """Actif l'été, au plus 0,5 moteur allumé en moyenne l'hiver (dès le 3e pas), réveillé."""

    def active(block):
        return (block[:, :, EAT].mean(0) >= 0.9) & (block[:, :, ADVANCE].mean(0) >= 0.8)

    before = active(rec[ETE - 20 : ETE])
    winter = rec[ETE + 2 : ETE + hiver].sum(axis=2).mean(0) <= 0.5
    after = active(rec[ETE + hiver + 10 :])
    return before & winter & after


def start(pop, brain):
    """État de départ : cerveau donné, perceptions fermées, moteurs lus sur ce cerveau."""
    perc = np.zeros((len(pop), K), dtype=np.int64)
    motor = np.einsum("ni,nij->nj", brain, pop[:, K : K + N, K + N :].astype(np.int64)) > 0
    return brain, perc, motor.astype(np.int64)


def verify(samples: int = 100, gradue: bool = False) -> None:
    """Le simulateur redonne les moteurs de ``Vie`` (monde plein l'été, sans mutation ; avec e
    graduée, grille de 64 × 64 pour que deux agents mangent rarement sur la même case)."""
    configure(echelle=10, cout_noeud=1, gradue=gradue)
    side = 64 if gradue else 32
    w = replace(run.REGIMES["saisons"][0], divide_at=10**9, inflow=1e5, summer=ETE, winter=15,
                hiver_rampe=0, hiver_depart=0, premier_ete=0, height=side,
                width=side)  # fmt: skip
    rng = np.random.default_rng(1)
    pop = run.CORPS.random(rng, samples, 2)
    v = Vie(pop.copy(), w, rng, 0.0, 2, run.CORPS, par_poids=True)
    v.cue_world = w
    seasons = calendar(15)
    expected = simulate(pop, v.brain.copy(), v.perception.copy(), v.motor.copy(), seasons,
                        graded=graded_costs())
    got = np.zeros_like(expected)
    for t in range(len(seasons)):
        got[t] = v.motor
        v.step()
    assert len(v) == samples
    bad = (got != expected).any(axis=(0, 2))
    print(f"vérification : {samples - bad.sum()} génotypes sur {samples} identiques à Vie")


def mutants(g: np.ndarray, mask_idx: np.ndarray, order: int) -> np.ndarray:
    """Tous les mutants à ``order`` poids changés (chacun vers une autre valeur de [−2, 2])."""
    out = []
    for pos in itertools.combinations(range(len(mask_idx)), order):
        alts = [[v for v in range(-2, 3) if v != g[tuple(mask_idx[p])]] for p in pos]
        for vals in itertools.product(*alts):
            m = g.copy()
            for p, val in zip(pos, vals, strict=True):
                m[tuple(mask_idx[p])] = val
            out.append(m)
    return np.array(out)


def distance(name: str, hiver: int) -> None:
    configure(*((10, 1) if name == "R01" else (1, 0)), hiver=hiver)
    mask_idx = np.argwhere(run.CORPS.evolving_mask())
    data = np.load(OUT / f"{STEMS[name]}_final.npz")
    seasons = calendar(hiver)
    print(f"\n{name} : génotype dominant de chaque population (saisons), hiver de {hiver} pas")
    totals = {1: [], 2: []}
    for r in range(24):
        pop, brain = data[f"saisons|{r}|population"], data[f"saisons|{r}|brain"]
        keys, inverse, counts = np.unique(pop.reshape(len(pop), -1), axis=0, return_inverse=True,
                                          return_counts=True)  # fmt: skip
        top = counts.argmax()
        g = keys[top].reshape(pop.shape[1:]).astype(np.int64)
        b = brain[np.flatnonzero(inverse.ravel() == top)[0]].astype(np.int64)
        own = hibernates(simulate(g[None], *start(g[None], b[None]), seasons), hiver)[0]
        line = f"pop {r:2d} : dominant {counts[top] / len(pop):.0%}, hiberne {int(own)}"
        for order in (1, 2):
            ms = mutants(g, mask_idx, order)
            ok = hibernates(simulate(ms, *start(ms, np.repeat(b[None], len(ms), 0)), seasons),
                            hiver)  # fmt: skip
            totals[order].append(ok.mean())
            line += f" ; mutants à {order} : {ok.sum()} sur {len(ms)}"
        print(line)
    for order, x in totals.items():
        x = np.array(x)
        print(f"mutants à {order} poids : part moyenne {x.mean():.2e} ; populations avec au "
              f"moins un : {(x > 0).sum()} sur 24")  # fmt: skip


def per_agent(name: str, hiver: int, singles: int = 50, doubles: int = 5) -> None:
    """Mutants simples de ``singles`` agents et doubles de ``doubles`` agents par population."""
    configure(*((10, 1) if name == "R01" else (1, 0)), hiver=hiver)
    mask_idx = np.argwhere(run.CORPS.evolving_mask())
    data = np.load(OUT / f"{STEMS[name]}_final.npz")
    seasons = calendar(hiver)
    rng = np.random.default_rng(3)
    f1, any1, f2, any2, own = [], [], [], [], []
    for r in range(24):
        pop, brain = data[f"saisons|{r}|population"], data[f"saisons|{r}|brain"]
        pick = rng.choice(len(pop), size=min(singles, len(pop)), replace=False)
        for j, a in enumerate(pick):
            g, b = pop[a].astype(np.int64), brain[a].astype(np.int64)
            own.append(hibernates(simulate(g[None], *start(g[None], b[None]), seasons), hiver)[0])
            for order in (1, 2) if j < doubles else (1,):
                ms = mutants(g, mask_idx, order)
                ok = hibernates(simulate(ms, *start(ms, np.repeat(b[None], len(ms), 0)),
                                         seasons), hiver)  # fmt: skip
                (f1 if order == 1 else f2).append(ok.mean())
                (any1 if order == 1 else any2).append(ok.any())
    f1, f2 = np.array(f1), np.array(f2)
    born = 0.24 * f1.mean() * 1000  # mutants simples hibernants nés par génération (1000)
    print(f"\n{name}, par agent : {len(f1)} agents ; hibernent eux-mêmes : {np.sum(own)}")
    print(
        f"  mutants simples : part moyenne {f1.mean():.2e}, agents avec au moins un : "
        f"{np.mean(any1):.0%} ; hibernants simples nés par génération ≈ {born:.2f}"
    )
    print(f"  mutants doubles ({len(f2)} agents) : part moyenne {f2.mean():.2e}, agents avec au "
          f"moins un : {np.mean(any2):.0%}")  # fmt: skip


def competition(pops=(4, 12), years: int = 5, share: float = 0.1) -> None:
    """R0 : 10 % des agents reçoivent un mutant simple hibernant du dominant, ou le dominant
    (témoin) ; part de leurs descendants à la fin de chaque année (après l'hiver)."""
    configure(1, 0, 15)
    mask_idx = np.argwhere(run.CORPS.evolving_mask())
    data = np.load(OUT / f"{STEMS['R0']}_final.npz")
    for r in pops:
        pop, brain = data[f"saisons|{r}|population"], data[f"saisons|{r}|brain"]
        keys, inverse, counts = np.unique(pop.reshape(len(pop), -1), axis=0, return_inverse=True,
                                          return_counts=True)  # fmt: skip
        top = counts.argmax()
        g = keys[top].reshape(pop.shape[1:]).astype(np.int64)
        b = brain[np.flatnonzero(inverse.ravel() == top)[0]].astype(np.int64)
        ms = mutants(g, mask_idx, 1)
        ok = hibernates(simulate(ms, *start(ms, np.repeat(b[None], len(ms), 0)), calendar(15)),
                        15)  # fmt: skip
        base = run.naissance("saisons", r)
        run.live_years(base, 0, 19)
        print(f"\nR0 pop {r} : {len(base)} agents à la fin de l'année 19")
        for label, geno in [("dominant (témoin)", g)] + [(f"mutant {i}", m) for i, m in
                                                         enumerate(ms[ok])]:  # fmt: skip
            vie = copy.deepcopy(base)
            rng = np.random.default_rng([r, 7])  # mêmes agents choisis pour chaque génotype
            tagged = rng.choice(len(vie), size=int(share * len(vie)), replace=False)
            vie.population[tagged] = geno.astype(vie.population.dtype)
            vie.lineage = np.zeros(len(vie), dtype=np.int64)
            vie.lineage[tagged] = 1
            parts = []
            for y in range(19, 19 + years):
                for _ in range(run.SUMMER + run.winter_of(y)):
                    if len(vie):
                        vie.step()
                parts.append(vie.lineage.mean() if len(vie) else np.nan)
            print(
                f"  {label:18} part des descendants, fin d'année : "
                + " ".join(f"{x:.2f}" for x in parts)
            )


def share(stem: str, echelle: int, cout_noeud: int, hiver: int, gradue: bool = False) -> None:
    """Part des agents finaux qui hibernent, par population et par régime (calendrier de la
    série : hiver de ``hiver`` pas)."""
    configure(echelle, cout_noeud, hiver, gradue)
    graded = graded_costs()
    data = np.load(OUT / f"{stem}_final.npz")
    seasons = calendar(hiver)
    regimes = sorted({k.split("|")[0] for k in data.keys()})
    kinds = {"s'allume": 0, "s'éteint": 0, "autre": 0}
    listen = []
    for regime in regimes:
        parts = []
        for r in range(24):
            key = f"{regime}|{r}|population"
            if key not in data or len(data[key]) == 0:
                continue
            pop, brain = data[key].astype(np.int64), data[f"{regime}|{r}|brain"].astype(np.int64)
            rec, brains, percs = simulate(pop, *start(pop, brain), seasons, states=True,
                                          graded=graded)  # fmt: skip
            ok = hibernates(rec, hiver)
            parts.append(ok.mean())
            if regime == "saisons" and ok.any():  # état de fin d'été contre état d'hiver
                summer, winter = brains[ETE - 1, ok], brains[ETE + hiver - 1, ok]
                added = (winter >= summer).all(1) & (winter > summer).any(1)
                removed = (winter <= summer).all(1) & (winter < summer).any(1)
                kinds["s'allume"] += int(added.sum())
                kinds["s'éteint"] += int(removed.sum())
                kinds["autre"] += int((~added & ~removed).sum())
                listen.append(percs[ETE - 20 : ETE, ok, 1].mean(0))
        x = np.array(parts)
        print(f"{regime:18} hibernent : {x.mean():.3f} (populations : {len(x)} ; avec au moins "
              f"10 % : {(x >= 0.1).sum()}) ; par population : "
              + " ".join(f"{v:.2f}" for v in x))  # fmt: skip
    if listen:
        total = sum(kinds.values())
        names = {"s'allume": "un nœud s'allume", "s'éteint": "un nœud s'éteint", "autre": "autre"}
        print("hibernants du régime saisons, de l'état d'été à l'état d'hiver : "
              + " ; ".join(f"{names[k]} {v / total:.0%}" for k, v in kinds.items()))  # fmt: skip
        h = np.concatenate(listen)
        print(
            f"écoute de h sur les 20 derniers pas d'été : tout le temps {np.mean(h == 1):.0%}, "
            f"jamais {np.mean(h == 0):.0%}, en partie {np.mean((h > 0) & (h < 1)):.0%}"
        )


def existence(samples: int, hiver: int) -> None:
    configure(echelle=10, cout_noeud=1, hiver=hiver)
    rng = np.random.default_rng(2)
    pop = run.CORPS.random(rng, samples, 2)
    brain = rng.integers(0, 2, (samples, N))
    ok = hibernates(simulate(pop, *start(pop, brain), calendar(hiver)), hiver)
    print(f"génotypes au hasard : {ok.sum()} sur {samples} hibernent ({ok.mean():.2e})")
    np.save(OUT / f"hibernants_hasard_hiver{hiver}.npy", pop[ok])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hiver", type=int, default=15)
    parser.add_argument("--verifier", action="store_true")
    parser.add_argument("--hasard", type=int, default=200_000)
    parser.add_argument("--par-agent", action="store_true")
    parser.add_argument("--competition", action="store_true")
    parser.add_argument("--part", help="sortie de run.py : part des agents finaux qui hibernent")
    parser.add_argument("--echelle", type=int, default=1)
    parser.add_argument("--cout-noeud", type=int, default=0)
    parser.add_argument("--e-gradue", action="store_true", help="mesure e graduée et signée")
    args = parser.parse_args()
    if args.part:
        share(args.part, args.echelle, args.cout_noeud, args.hiver, args.e_gradue)
        return
    if args.verifier:
        verify(gradue=args.e_gradue)
        return
    if args.par_agent or args.competition:
        if args.par_agent:
            for name in STEMS:
                per_agent(name, args.hiver)
        if args.competition:
            competition()
        return
    existence(args.hasard, args.hiver)
    for name in STEMS:
        distance(name, args.hiver)


if __name__ == "__main__":
    main()
