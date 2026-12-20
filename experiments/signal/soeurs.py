"""Effet des mutations mesuré sur les sœurs (journal 2026-12-20_soeurs).

Les populations du régime saisons de U3S (grille uniforme avec signal d'hiver, résultat 51) sont
rejouées à l'identique, avec le relevé des sœurs à partir de l'année ``FROM``. Pour chaque paire
de sœurs (même parent, même pas) : R, se divise avant de mourir (paires nées l'été, plus de
``EARLY`` pas avant l'hiver) ; W, un descendant au moins vivant à la fin de l'hiver (paires nées
dans les ``LATE`` derniers pas de l'été). Effet d'une mutation : mutée moins intacte.

    PYTHONPATH=src python experiments/signal/soeurs.py
"""

from __future__ import annotations

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare_signal as cs  # noqa: E402
import plafond  # noqa: E402

from simsbn.stats import format_p, permutation_test  # noqa: E402

run = plafond.run
STEM = ("hiver_vide_15_division_100_ete300_impulsion_apport800_manger5_rampe1_depart10"
        "_perception_relatif_toutmanger_sansdechet_signal_22050pas")  # fmt: skip
YEARS, FROM, EARLY, LATE = 70, 35, 100, 60
LATCH = [2, 10, 11, 19]
DYNAMIC = [3, 4, 6, 7, 12, 16, 18, 20, 21]
NONE = [1, 8, 15]
# classes de poids (lignes 0 = e, 1 = h, 2 à 4 = cerveau ; colonnes 2 à 4 cerveau, 5 à 8 moteurs)
CLASSES = ["arc de e", "arc de h", "cerveau → cerveau", "cerveau → moteur"]


def configure():
    run.configure(winter=15, vide=True, division=100, forcage=1, eat_cost=5, inflow=800,
                  summer=300, rampe=1, depart=10, perception=True, relatif=True, tout=True,
                  sans_dechet=True, signal=True)  # fmt: skip


def weight_class(diff: np.ndarray) -> np.ndarray:
    """``(N, 4)`` : nombre de poids mutés de chaque classe."""
    return np.stack([diff[:, 0, 2:5].sum(axis=1), diff[:, 1, 2:5].sum(axis=1),
                     diff[:, 2:5, 2:5].sum(axis=(1, 2)), diff[:, 2:5, 5:9].sum(axis=(1, 2))],
                    axis=1)  # fmt: skip


def latch_weights(diff: np.ndarray, genotype: np.ndarray) -> np.ndarray:
    """Nombre de poids mutés qui touchent un nœud verrou du génotype du parent (sa ligne ou sa
    colonne, arcs de e et de h compris)."""
    g = genotype.astype(np.int64)
    core = g[:, 2:, 2:]
    control = run.control_nodes(core, 3)
    e, h = g[:, 0, 2:5], g[:, 1, 2:5]
    out = core[:, :3, :] != 0
    out[:, np.arange(3), np.arange(3)] = False
    latch = control & (h * e < 0) & out.any(axis=2)  # (N, 3)
    touched = np.zeros(len(g), dtype=np.int64)
    for j in range(3):
        rows = diff[:, 2 + j, 2:].sum(axis=1)
        cols = diff[:, :, 2 + j].sum(axis=1)
        touched += latch[:, j] * (rows + cols - diff[:, 2 + j, 2 + j])
    return touched


def replay(r: int) -> dict:
    """Rejoue la population ``r`` et rend la table de ses paires de sœurs."""
    configure()
    vie = run.naissance("saisons", r, 0)
    alive_at, windows = {}, {}
    for y in range(YEARS):
        if y == FROM:
            vie.record_sisters = True
        start = vie.t
        for _ in range(run.SUMMER + (run.EXTRA if y == 0 else 0)):
            if len(vie):
                vie.step()
        winter = vie.t
        for _ in range(run.winter_of(y)):
            if len(vie):
                vie.step()
        alive_at[y] = vie.ident.copy()
        windows[y] = (start, winter, vie.t)
        if not len(vie):
            break
    final = len(vie)
    if not vie.sister_births:
        return {"r": r, "final": final, "pairs": None}
    daughters = np.concatenate([b[0] for b in vie.sister_births])
    sisters = np.concatenate([b[1] for b in vie.sister_births])
    parents = np.concatenate([b[2] for b in vie.sister_births])
    born = np.concatenate([np.full(len(b[0]), b[3]) for b in vie.sister_births])
    diff = np.concatenate([b[4] for b in vie.sister_births])
    geno = np.concatenate([b[5] for b in vie.sister_births])
    ends = {}
    for ids, t, divided in vie.sister_ends:
        for i in ids.tolist():
            ends[i] = (t, divided)
    parent_of = dict(zip(daughters.tolist(), parents.tolist(), strict=True))
    born_at = dict(zip(daughters.tolist(), born.tolist(), strict=True))
    # W : marquer, pour chaque année, les ancêtres des vivants de la fin de l'hiver
    lineage_alive = set()
    for y, (_, winter, _end) in windows.items():
        if y < FROM or y not in alive_at:
            continue
        for a in alive_at[y].tolist():
            while a in born_at and born_at[a] >= winter - LATE and a not in lineage_alive:
                lineage_alive.add(a)
                a = parent_of[a]
    year_of = np.searchsorted([w[2] for w in windows.values()], born, side="left")
    starts = np.array([w[0] for w in windows.values()])
    winters = np.array([w[1] for w in windows.values()])
    year_of = np.minimum(year_of, len(winters) - 1)
    to_winter = winters[year_of] - born
    keep = daughters < sisters  # une ligne par paire
    first = np.flatnonzero(keep)
    index = {d: i for i, d in enumerate(daughters.tolist())}
    second = np.array([index[s] for s in sisters[keep].tolist()], dtype=np.int64)
    hits = diff.sum(axis=(1, 2))
    fate_r = np.array([ends[i][1] if i in ends else np.nan for i in daughters.tolist()], float)
    fate_w = np.array([d in lineage_alive for d in daughters.tolist()], float)
    return {
        "r": r, "final": final,
        "pairs": {
            "hits": np.stack([hits[first], hits[second]], axis=1),
            "R": np.stack([fate_r[first], fate_r[second]], axis=1),
            "W": np.stack([fate_w[first], fate_w[second]], axis=1),
            "to_winter": to_winter[first],
            "summer_born": born[first] < winters[year_of[first]],
            "classes": np.stack([weight_class(diff[first]), weight_class(diff[second])], axis=1),
            "latch": np.stack([latch_weights(diff[first], geno[first]),
                               latch_weights(diff[second], geno[second])], axis=1),
            "start": starts[year_of[first]],
        },
    }  # fmt: skip


def effects(p: dict, rng) -> dict:
    """Effets moyens d'une population : paires (0, 0) (ordre tiré au hasard) et (≥ 1, 0)."""
    hits, out = p["hits"], {}
    early = p["summer_born"] & (p["to_winter"] > EARLY)
    late = p["summer_born"] & (p["to_winter"] <= LATE)
    for name, fate, sel in (("R", p["R"], early), ("W", p["W"], late)):
        ok = sel & ~np.isnan(fate).any(axis=1)
        none = ok & (hits == 0).all(axis=1)
        flip = rng.random(none.sum()) < 0.5
        f0 = fate[none]
        d0 = np.where(flip, f0[:, 0] - f0[:, 1], f0[:, 1] - f0[:, 0])
        one = ok & ((hits[:, 0] == 0) ^ (hits[:, 1] == 0))
        mutant = np.where(hits[one, 0] > 0, 0, 1)
        rows = np.flatnonzero(one)
        d1 = fate[rows, mutant] - fate[rows, 1 - mutant]
        out[name] = {"bruit": d0, "effet": d1, "base": fate[ok].mean(),
                     "classes": p["classes"][rows, mutant], "verrou": p["latch"][rows, mutant],
                     "hits": hits[rows, mutant]}  # fmt: skip
    return out


def signflip(x: np.ndarray, rng, n: int = 20_000) -> float:
    x = x[~np.isnan(x)]
    signs = rng.choice((-1, 1), size=(n, len(x)))
    return float((1 + (np.abs((signs * x).mean(axis=1)) >= abs(x.mean()) - 1e-12).sum()) / (n + 1))


def main():
    configure()
    expected = cs.load(STEM)["saisons"]
    with Pool(2) as pool:
        out = pool.map(replay, range(24))
    rng = np.random.default_rng(0)
    table = {}
    for res in out:
        r = res["r"]
        want = cs.value(expected[r][-1], "effectif_hiver")
        want = 0 if np.isnan(want) else int(want)
        assert res["final"] == want, (r, res["final"], want)  # rejeu identique
        if res["pairs"] is not None and res["final"]:
            table[r] = effects(res["pairs"], rng)
    print(f"rejeu identique : effectif final contrôlé pour les 24 populations ; "
          f"{len(table)} vivantes")  # fmt: skip
    groups = {"verrou": LATCH, "dynamique": DYNAMIC, "sans mémoire": NONE}
    for name in ("R", "W"):
        title = "été : se divise avant de mourir" if name == "R" else "hiver : lignée vivante"
        print(f"\n=== {name} ({title}) ===")
        for g, reps in groups.items():
            reps = [r for r in reps if r in table]
            base = np.mean([table[r][name]["base"] for r in reps])
            noise = np.array([table[r][name]["bruit"].mean() for r in reps])
            eff = np.array([table[r][name]["effet"].mean() for r in reps])
            n1 = sum(len(table[r][name]["effet"]) for r in reps)
            n0 = sum(len(table[r][name]["bruit"]) for r in reps)
            each = " ".join(f"{v:+.3f}" for v in eff)
            print(f"  {g:13} {len(reps):2d} pop. : taux {base:.3f} ; bruit (0,0) "
                  f"{noise.mean():+.4f} ({n0} paires) ; effet d'une mutation {eff.mean():+.4f} "
                  f"({n1} paires) ; par population {each}")  # fmt: skip
        reps = [r for r in table]
        noise = np.array([table[r][name]["bruit"].mean() for r in reps])
        eff = np.array([table[r][name]["effet"].mean() for r in reps])
        p0, p1 = format_p(signflip(noise, rng)), format_p(signflip(eff, rng))
        print(f"  toutes ({len(reps)}) : bruit {noise.mean():+.4f} (signe p {p0}) ;"
              f" effet {eff.mean():+.4f} (signe p {p1})")  # fmt: skip
        a = np.array([table[r][name]["effet"].mean() for r in LATCH if r in table])
        b = np.array([table[r][name]["effet"].mean() for r in DYNAMIC if r in table])
        print(
            f"  verrou contre dynamique : {a.mean():+.4f} contre {b.mean():+.4f}, "
            f"p {format_p(permutation_test(a, b, rng))} (permutation, populations)"
        )
        # par classe de poids (paires à une seule mutation), toutes populations
        cls = np.concatenate([table[r][name]["classes"] for r in reps])
        eff_all = np.concatenate([table[r][name]["effet"] for r in reps])
        single = np.concatenate([table[r][name]["hits"] for r in reps]) == 1
        for k, label in enumerate(CLASSES):
            sel = single & (cls[:, k] == 1)
            print(f"    une mutation, {label:18} : effet {eff_all[sel].mean():+.4f}"
                  f" ({sel.sum()} paires)")  # fmt: skip
        lat = np.concatenate([table[r][name]["verrou"] for r in LATCH if r in table])
        eff_l = np.concatenate([table[r][name]["effet"] for r in LATCH if r in table])
        single_l = np.concatenate([table[r][name]["hits"] for r in LATCH if r in table]) == 1
        for touched, label in ((True, "touche le verrou"), (False, "ailleurs")):
            sel = single_l & ((lat > 0) == touched)
            print(f"    populations à verrou, une mutation qui {label:16} : effet "
                  f"{eff_l[sel].mean():+.4f} ({sel.sum()} paires)")  # fmt: skip
    np.save(run.HERE / "out" / "soeurs_table.npy", table, allow_pickle=True)
    # comparaison été / hiver, par population
    reps = [r for r in table]
    d = np.array([table[r]["W"]["effet"].mean() - table[r]["R"]["effet"].mean() for r in reps])
    print(f"\nW − R par population : {d.mean():+.4f} (signe p {format_p(signflip(d, rng))})")


if __name__ == "__main__":
    main()
