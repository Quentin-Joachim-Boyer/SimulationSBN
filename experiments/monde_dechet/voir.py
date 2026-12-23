"""Visualisation du monde 2D : rejoue pas à pas une des populations mesurées.

    python experiments/monde_dechet/voir.py [--regime saisons]

Écrit ``out/monde_2d_<régime>_pop0.html`` (un fichier par cas).

Resimule la population 0 du régime espace (même graine que ``run.py``), enregistre
trois scènes de 300 pas et les insère dans ``voir.html``, une page autonome à ouvrir
dans un navigateur. Si ``run.py`` a déjà tourné, vérifie que la population finale est
bien celle qui a été mesurée.
"""

from __future__ import annotations

import argparse
import base64
import csv
import importlib.util
import json
import warnings
from collections import Counter
from pathlib import Path

import numpy as np
from commun import ESPACE, naissance
from motifs import motif

from simsbn import attracteurs as att
from simsbn.milieu import ARCH, step_brains
from simsbn.monde import Vie, step_brains_commandee, step_brains_interne, step_brains_perception
from simsbn.structure import (
    CERVEAU_KINDS,
    KINDS,
    CerveauClassifier,
    CerveauClassifierN,
    Classifier,
    cerveau_kinds_n,
    exact_brain_kinds,
    sampled_brain_law,
)

HERE = Path(__file__).parent
RESERVE = HERE.parent / "saisons_reserve" / "run.py"
DIRECTIONS = HERE.parent / "directions" / "run.py"
FONDATEUR = HERE.parent / "fondateur"
SAISONS_DIR = HERE.parent / "saisons_directions" / "run.py"
INTERNE = HERE.parent / "capteur_interne" / "run.py"
MUTATION = HERE.parent / "mutation_poids" / "run.py"
SAISONS_INT = HERE.parent / "saisons_interne" / "run.py"
IMPULSION = HERE.parent / "impulsion" / "run.py"
RATES = (0.0, 0.1, 0.3, 1.0)  # ceux de experiments/fondateur/run.py
SCENES = [("Départ", 0), ("Pas 2 000", 2_000), ("Fin", 19_700)]  # (nom, pas de départ)
LIFE_WINDOW = 100  # pas sur lesquels la longévité moyenne est calculée
# Octet d'état d'un agent : ce qu'il a fait pendant le pas, et ce qui lui est arrivé.
# CUE : le signal d'hiver h reçu pendant le pas (journal 2026-12-20_signal-hiver)
SENSOR, EAT, MOVE, HIDDEN, BORN, FED, POISONED, CUE = (1 << k for k in range(8))


def encode(values, dtype) -> str:
    """Base64 coupé d'un point tous les 16 caractères (retiré par la page avant décodage) :
    sans cela, une suite de données peut ressembler par hasard à une clé d'accès, et la
    détection de secrets de GitHub refuse le fichier (20 décembre)."""
    text = base64.b64encode(np.asarray(values, dtype=dtype).tobytes()).decode("ascii")
    return ".".join(text[i : i + 16] for i in range(0, len(text), 16))


FAMILIES = 7  # au plus 7 familles colorées par scène (palette d'Okabe et Ito, sans le vert)


class Genealogy:
    """Généalogie de toute la simulation rejouée : parent, naissance, fin et génotype de
    chaque agent (relevés ``Vie.born_ident`` et ``Vie.born_parent``, 19 décembre)."""

    def __init__(self, vie):
        self.parent, self.born, self.ended, self.geno = {}, {}, {}, {}
        self.keys: dict[bytes, int] = {}
        self.matrices: list[np.ndarray] = []
        for k, ident in enumerate(vie.ident.tolist()):
            self.parent[ident], self.born[ident] = -1, vie.t
            self.geno[ident] = self._key(vie.population[k])
        self.alive = set(vie.ident.tolist())

    def _key(self, W) -> int:
        raw = np.asarray(W, dtype=np.int8).tobytes()
        if raw not in self.keys:
            self.keys[raw] = len(self.matrices)
            self.matrices.append(np.array(W))
        return self.keys[raw]

    def update(self, vie) -> None:
        """À appeler après chaque ``vie.step()``."""
        now = set(vie.ident.tolist())
        for ident in self.alive - now:
            self.ended[ident] = vie.t
        if len(vie.born_ident):
            rows = np.flatnonzero(np.isin(vie.ident, vie.born_ident))
            where = dict(zip(vie.ident[rows].tolist(), rows.tolist(), strict=True))
            for c, p in zip(vie.born_ident.tolist(), vie.born_parent.tolist(), strict=True):
                self.parent[c], self.born[c] = p, vie.t
                if c in where:  # né et déjà mort dans le même pas : impossible ici
                    self.geno[c] = self._key(vie.population[where[c]])
        self.alive = now

    def ancestor_at(self, ident: int, t: int) -> int:
        """L'ancêtre de ``ident`` (lui compris) vivant au pas ``t``."""
        while self.born[ident] > t and self.parent[ident] >= 0:
            ident = self.parent[ident]
        return ident

    def families(self, present, scene_agents, start) -> tuple[int, list[int]]:
        """Coupe la plus récente (pas ``cut`` ≤ ``start``) où les agents ``present`` au début
        de la scène descendent d'au plus ``FAMILIES`` ancêtres ; famille de chaque agent de la
        scène (0 = la plus nombreuse dans la scène, ``FAMILIES`` = autres)."""

        def count(t):
            return len({self.ancestor_at(i, t) for i in present})

        lo, hi = 0, start
        if count(start) <= FAMILIES:
            cut = start
        elif count(0) > FAMILIES:
            cut = 0
        else:  # count(lo) <= FAMILIES < count(hi)
            while hi - lo > 1:
                mid = (lo + hi) // 2
                lo, hi = (mid, hi) if count(mid) <= FAMILIES else (lo, mid)
            cut = lo
        roots = [self.ancestor_at(i, cut) for i in scene_agents]
        order = [r for r, _ in Counter(roots).most_common()]  # par nombre d'agents de la scène
        rank = {r: min(k, FAMILIES) for k, r in enumerate(order)}
        return cut, [rank[r] for r in roots]

    def tree(self, scene_agents, end, classify, ptbn_col, interne, n_in: int = 0) -> dict:
        """Les agents de la scène et leurs ancêtres jusqu'à leur ancêtre commun (ou jusqu'aux
        agents du pas 0 s'il n'y en a pas) : une table de nœuds pour la page."""
        paths = []
        for ident in scene_agents:
            path = [ident]
            while self.parent[path[-1]] >= 0:
                path.append(self.parent[path[-1]])
            paths.append(path[::-1])  # du plus ancien à l'agent
        common = 0  # longueur du préfixe commun à tous les chemins
        while all(len(p) > common and p[common] == paths[0][common] for p in paths):
            common += 1
        keep = common - 1 if common else 0  # garder l'ancêtre commun lui-même
        index: dict[int, int] = {}
        nodes = []
        for path in paths:
            for ident in path[keep:]:
                if ident not in index:
                    index[ident] = len(nodes)
                    nodes.append(ident)
        geno_ids = sorted({self.geno[i] for i in nodes})
        local = {g: k for k, g in enumerate(geno_ids)}
        mats = np.array([self.matrices[g] for g in geno_ids])
        flags = classify.flags(mats[:, n_in:, n_in:] if interne else mats[:, : ARCH.d, : ARCH.d])
        ptbn = flags[:, ptbn_col].astype(int).tolist() if ptbn_col is not None else None
        parent, mut = [], []
        for ident in nodes:
            p = self.parent[ident]
            parent.append(index.get(p, -1))
            mine = self.matrices[self.geno[ident]]
            mut.append(int(np.count_nonzero(mine != self.matrices[self.geno[p]])) if p >= 0 else 0)
        return {
            "parent": parent,
            "born": [self.born[i] for i in nodes],
            "ended": [min(self.ended.get(i, end + 1), end + 1) for i in nodes],
            "geno": [local[self.geno[i]] for i in nodes],
            "ptbn": ptbn,
            "mut": mut,
            "node": [index[i] for i in scene_agents],
            "common": common > 0,
        }


def latch_flags(matrices, n_in: int, n: int) -> np.ndarray:
    """Verrou lu : un nœud du cerveau qui garde sa valeur sans entrée, que h et e poussent en
    sens contraires, et qui agit sur un autre nœud ou sur un moteur (comme ``run.py``)."""
    core = np.asarray(matrices)[:, n_in:, n_in:]
    states = np.arange(2**n)
    bits = (states[:, None] >> np.arange(n)) & 1
    nxt = (att.absent_maps(core, n)[:, :, None] >> np.arange(n)) & 1
    control = (nxt == bits[None]).all(axis=1)
    e, h = np.asarray(matrices)[:, 0, n_in : n_in + n], np.asarray(matrices)[:, 1, n_in : n_in + n]
    out = core[:, :n, :] != 0
    out[:, np.arange(n), np.arange(n)] = False
    return (control & (h * e < 0) & out.any(axis=2)).any(axis=1)


def record(vie, frames: int, classify, history=(), genealogy=None) -> dict:
    """Avance ``vie`` de ``frames`` pas et renvoie la scène, prête pour le JSON.

    Avec le capteur interne, le génotype affiché est ``(3, d)`` (lignes s, c1, c2, toutes
    les colonnes) et une colonne « imagination » s'ajoute aux mesures de structure.
    """
    monde = vie.monde
    interne = vie.corps.capteur_interne
    grid = np.zeros((frames, monde.cells), dtype=np.uint8)
    counts, index, cell, state, energy = [], [], [], [], []
    heading = []  # cap de chaque agent après le pas (moteurs relatifs)
    relatif = vie.corps.relatif
    generation, mutations = [], []  # par agent et par pas : divisions et mutations de la lignée
    local: dict[int, int] = {}  # numéro d'agent -> rang dans la scène
    agents, genotypes, matrices = [], {}, []
    summer, pre, geno = [], [], []  # geno : génotype de l'agent pendant le pas, par ligne
    divided: set[int] = set()  # agents de la scène finis par division (mutation par poids)
    # (âges, divisé ?) des agents finis à chaque pas, les pas d'avant la scène compris ;
    # puis, par pas : âge moyen à la division et à la mort, part des fins par division (sur
    # les LIFE_WINDOW derniers pas), âge moyen des vivants
    ended = list(history)
    ages = {"age_division": [], "age_mort": [], "part_division": [], "age_vivants": []}

    n_brain = vie.corps.arch.n_brain
    perception = vie.corps.perception_arcs  # nœud de perception e en ligne 0 (20 décembre)

    def genotype_index(W) -> int:
        # rangée par génotype, aplatie pour la page : avec e (et h), leurs arcs puis le cerveau
        # (colonnes : cerveau et moteurs), comme l'ancien capteur d'entrée
        k_in = vie.corps.arch.n_in
        if perception:
            block = W[: k_in + n_brain, k_in:]
        else:
            block = W[:n_brain] if interne else W[: ARCH.d, 1:]
        key = tuple(block.ravel().tolist())
        if vie.corps.perception_commandee:  # puis les arcs cerveau → perception (n × k)
            key += tuple(W[k_in : k_in + n_brain, :k_in].ravel().tolist())
        if key not in genotypes:
            genotypes[key] = len(genotypes)
            matrices.append(W.copy())
        return genotypes[key]

    commandee = vie.corps.perception_commandee
    graded = vie.corps.e_gradue  # mesure e graduée et signée (journal 2026-12-23_e-gradue)
    emax = monde.gain * monde.food_cap
    level = []  # par agent et par pas : variation d'énergie retenue par la mesure (m_e × emax)
    for f in range(frames):
        before = dict(zip(vie.ident.tolist(), vie.brain.tolist(), strict=True))
        # perceptions commandées : nœuds de perception allumés au début du pas
        before_p = dict(zip(vie.ident.tolist(), vie.perception.tolist(), strict=True))
        # génotype de chacun avant le pas : avec la mutation par poids, un parent peut muter
        # en se divisant ; le pas, lui, s'est joué avec son génotype d'avant
        used = {ident: vie.population[k].copy() for k, ident in enumerate(vie.ident.tolist())}
        summer.append(int(monde.is_summer(vie.t)))
        motors = vie.corps.motors
        if motors:  # actions portées par les moteurs : ce qu'ils valaient au début du pas
            eat_j = motors.index("ingérer")
            ways = [j for j, name in enumerate(motors) if name != "ingérer"]
            if relatif:  # bit « caché » : un virage allumé (droite ou gauche)
                ways = [j for j, name in enumerate(motors) if name in ("droite", "gauche")]
            acted = {
                ident: (int(row[eat_j]), 0, int(any(row[j] for j in ways)))
                for ident, row in zip(vie.ident.tolist(), vie.motor.tolist(), strict=True)
            }
        else:
            acted = dict(zip(vie.ident.tolist(), vie.brain.tolist(), strict=True))
        vie.step()
        if genealogy is not None:
            genealogy.update(vie)
        divided |= {local[i] for i in vie.divided.tolist() if i in local}
        ended.append((vie.ended_ages, vie.ended_divided))
        recent = ended[-LIFE_WINDOW:]
        age = np.concatenate([a for a, _ in recent])
        split = np.concatenate([d for _, d in recent])
        mean = lambda x: round(float(x.mean()), 2) if len(x) else None  # noqa: E731
        ages["age_division"].append(mean(age[split]))
        ages["age_mort"].append(mean(age[~split]))
        ages["part_division"].append(mean(split.astype(float)))
        ages["age_vivants"].append(mean(vie.t - vie.born_at))
        food = vie.food if monde.food_cap <= 7 else np.rint(7 * vie.food / monde.food_cap)
        grid[f] = np.minimum(food, 7).astype(np.int64) | (np.minimum(vie.waste, 31) << 3)
        counts.append(len(vie))
        for k, ident in enumerate(vie.ident.tolist()):
            if ident not in local:
                local[ident] = len(agents)
                agents.append((ident, int(vie.lineage[k]), genotype_index(vie.population[k]),
                               int(vie.born_at[k])))  # fmt: skip
            geno.append(genotype_index(used[ident] if ident in used else vie.population[k]))
            bits = SENSOR * int(vie.sensor[k]) | CUE * int(vie.last_cue)
            if graded:
                level.append(int(np.rint(vie.level[k] * emax)))
            if ident in acted:
                e, m, h = acted[ident]
                if motors:  # déplacement net : nord et sud allumés ensemble s'annulent
                    m = int(vie.last_delta[k].any())  # avec un cap : « avancer » a déplacé
                bits |= EAT * e | MOVE * m | HIDDEN * h
            else:
                bits |= BORN
            bits |= FED * int(vie.fed[k]) | POISONED * int(vie.poisoned[k])
            # état du cerveau avant le pas (bits 0 à n − 1), et bit n si l'agent existait déjà
            b = before.get(ident) if ident in acted else None
            code = (1 << n_brain) | sum(v << i for i, v in enumerate(b)) if b else 0
            if b and commandee:  # bits n + 1, n + 2 : perceptions e, h allumées
                code |= sum(v << (n_brain + 1 + i) for i, v in enumerate(before_p[ident]))
            pre.append(code)
            index.append(local[ident])
            state.append(bits)
        # contrôle : rejouer les pas d'agent depuis l'état d'avant redonne l'état d'après
        old = np.flatnonzero([i in before and i in acted for i in vie.ident.tolist()])
        x = np.array([before[i] for i in vie.ident[old].tolist()]).reshape(-1, n_brain)
        during = np.array([used[i] for i in vie.ident[old].tolist()]).reshape(
            -1, *vie.population.shape[1:]
        )
        if commandee:
            p = np.array([before_p[i] for i in vie.ident[old].tolist()]).reshape(len(old), -1)
            k_in = p.shape[1]
            e = vie.level[old] if graded else vie.sensor[old]
            measures = np.stack([e, np.full(len(old), vie.last_cue)], axis=1)
            p_next, x = step_brains_commandee(during, p * measures[:, :k_in], p, x)
            assert np.array_equal(p_next, vie.perception[old]), "perceptions incohérentes"
        for tick in range(0 if commandee else vie.corps.ticks):
            if perception:
                stimulus = vie.sensor[old] * (tick < vie.corps.forced_ticks)
                cue = None
                if vie.corps.signal_hiver:  # signal d'hiver, au même pas interne que e
                    cue = np.full(len(old), vie.last_cue * (tick < vie.corps.forced_ticks))
                x = step_brains_perception(during, stimulus, x, cue)
            elif interne:
                stimulus = vie.sensor[old] * (tick < vie.corps.forced_ticks)
                x = step_brains_interne(during, stimulus, x, vie.strength)
            else:
                x = step_brains(during, vie.sensor[old], x)
        assert np.array_equal(x, vie.brain[old]), "trajet du cerveau incohérent"
        cell.extend(vie.cell.tolist())
        if relatif:
            heading.extend(vie.heading.tolist())
        energy.extend(vie.energy.tolist())
        generation.extend(vie.generation.tolist())
        mutations.extend(vie.mutations.tolist())
    matrices = np.array(matrices)
    if interne:
        core = matrices[:, vie.corps.arch.n_in :, vie.corps.arch.n_in :]  # cerveau et moteurs
        imagination = (core[:, 1:n_brain, 0] > 0).any(axis=1)[:, None]
        # cycle visible et plusieurs attracteurs (stimulus absent) : propriétés du génotype
        cycles = att.flags(core, np.zeros((len(core), n_brain), int), vie.corps.ticks)
        parts = [classify.flags(core), cycles[:, 1:3]]
        if not perception:  # sans capteur dans le cerveau, « imagination » n'a plus de sens
            parts.insert(1, imagination)
        if vie.corps.signal_hiver:  # verrou lu (journal 2026-12-20_signal-hiver)
            parts.append(latch_flags(matrices, vie.corps.arch.n_in, n_brain)[:, None])
        flags = np.concatenate(parts, axis=1)
    else:
        flags = classify.flags(matrices[:, : ARCH.d, : ARCH.d])
    return {
        "frames": frames,
        "grid": encode(grid, np.uint8),
        "counts": counts,
        "summer": summer,
        "index": encode(index, "<u2"),
        "cell": encode(cell, "<u2"),
        "state": encode(state, np.uint8),
        # énergies sur 16 bits quand elles dépassent 255 (énergies multipliées, --echelle)
        "energy": encode(energy, "<u2" if max(energy, default=0) > 255 else np.uint8),
        "energy16": max(energy, default=0) > 255,
        "pre": encode(pre, np.uint8),
        "level": encode(level, "<i2") if graded else None,
        "geno": encode(geno, "<u2"),
        "gen": encode(generation, "<u2"),
        "mut": encode(mutations, "<u2"),
        "ident": [a[0] for a in agents],
        "lineage": [a[1] for a in agents],
        "divided": [int(a in divided) for a in range(len(agents))],
        "born": [a[3] for a in agents],
        **ages,
        "genotype": [a[2] for a in agents],
        "weights": [list(key) for key in genotypes],
        "flags": flags.astype(int).tolist(),
        "motifs": None if motors else [[motif(W, 0), motif(W, 1)] for W in matrices],
        "heading": encode(heading, np.uint8) if relatif else None,
    }


def convergence_data(
    module, series, regime: str, replicate: int, window: int = 10, seuil: float = 0.02
) -> dict | None:
    """Courbes des mesures suivies pour l'arrêt à la convergence (moyenne des populations du
    régime rejoué, cette population, neutre) et verdict à la fin : écart entre les ``window``
    dernières années et les ``window`` d'avant (``run.convergence_checks``) ; avec l'historique
    des vérifications quand la simulation s'est arrêtée seule (fichier ``_convergence.csv``)."""
    rows = list(csv.DictReader(open(series)))
    names = list(module.NAMES)
    signal = ["bouger_hiver", "verrou_lu"] if "verrou_lu" in names else []
    measures = [m for m in module.STOP_MEASURES + signal if m in names]
    years = sorted({int(r["year_end"]) for r in rows})
    if not measures or len(years) < 2 * window:
        return None
    arrays = {}
    for g in {r["regime"] for r in rows}:
        reps = sorted({int(r["replicate"]) for r in rows if r["regime"] == g})
        arr = np.full((len(names), len(reps), len(years)), np.nan)
        for r in rows:
            if r["regime"] != g:
                continue
            i, j = reps.index(int(r["replicate"])), years.index(int(r["year_end"]))
            arr[:, i, j] = [float(r[n]) if r[n] not in ("", "nan") else np.nan for n in names]
        arrays[g] = (reps, arr)
    rng = np.random.default_rng(0)
    checks = module.convergence_checks({g: a for g, (_, a) in arrays.items()}, len(years),
                                       window, seuil, rng)  # fmt: skip
    mean = lambda a: [None if np.isnan(v) else round(float(v), 4)  # noqa: E731
                      for v in np.nanmean(a, axis=0)]  # fmt: skip
    out = {"t": years, "window": window, "measures": measures, "regime": {}, "mine": {},
           "neutre": {}, "verdict": {}}  # fmt: skip
    reps, arr = arrays[regime]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for m in measures:
            k = names.index(m)
            out["regime"][m] = mean(arr[k])
            if replicate in reps:
                out["mine"][m] = [None if np.isnan(v) else round(float(v), 4)
                                  for v in arr[k, reps.index(replicate)]]  # fmt: skip
            if "neutre à saisons" in arrays:
                out["neutre"][m] = mean(arrays["neutre à saisons"][1][k])
    for _year, g, m, d, lo, hi, tol, ok in checks:
        if g == regime:
            out["verdict"][m] = {"d": d, "lo": lo, "hi": hi, "tol": tol, "ok": ok}
    path = series.with_name(series.stem + "_convergence.csv")
    if path.exists():  # simulation arrêtée seule : historique des vérifications
        hist = {}
        for r in csv.DictReader(open(path)):
            if r["regime"] == regime:
                done, total = hist.get(int(r["annee"]), (0, 0))
                hist[int(r["annee"])] = (done + int(r["convergee"]), total + 1)
        out["history"] = [[y, *v] for y, v in sorted(hist.items())]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--regime",
        choices=(
            "espace",
            "saisons",
            "directions",
            "fondateur",
            "saisons-directions",
            "capteur-interne",
            "mutation-poids",
            "saisons-interne",
            "hiver-vide",
            "impulsion",
            "hiver-vide-impulsion",
        ),
        default="espace",
        help="espace : monde à déchet ; saisons : saisons cachées ; directions : cinq moteurs ; "
        "fondateur : cinq moteurs, 300 clones au départ ; capteur-interne : le capteur est "
        "un nœud du cerveau (SIMULATION.md, section 15) ; mutation-poids : le même, avec la "
        "mutation par poids ; saisons-interne : le même, avec les saisons ; hiver-vide : le "
        "même, l'hiver vidant les cases (14 pas, division à 100) ; impulsion : le témoin de "
        "mutation-poids, le stimulus n'agissant qu'au premier pas interne",
    )
    parser.add_argument("--mu", type=float, default=0.3, choices=RATES,
                        help="mutations par naissance (régime fondateur)")  # fmt: skip
    parser.add_argument("--replicate", type=int, default=0, help="population du régime choisi")
    parser.add_argument("--frames", type=int, default=300, help="pas enregistrés par scène")
    parser.add_argument("--steps", type=int, help="durée de l'expérience rejouée (20 000 pas)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--taux", type=int, default=1, help="impulsion : taux de mutation ×k")
    parser.add_argument("--manger", type=int, default=1, help="hiver-vide : coût de manger")
    parser.add_argument("--bouger", type=int, default=1, help="hiver-vide : coût de bouger")
    parser.add_argument("--cap", type=int, default=5, help="hiver-vide : limite de nourriture")
    parser.add_argument("--apport", type=float, default=200.0, help="hiver-vide : apport d'été")
    parser.add_argument("--hiver", type=int, default=14, help="hiver-vide : durée de l'hiver")
    parser.add_argument("--ete", type=int, default=80, help="hiver-vide : durée de l'été")
    parser.add_argument("--premier-ete", type=int, default=0, help="hiver-vide : premier été")
    parser.add_argument("--rampe", type=int, default=0, help="hiver-vide : hivers progressifs")
    parser.add_argument("--depart", type=int, default=0, help="hiver-vide : premier hiver")
    parser.add_argument("--ticks", type=int, default=3, help="hiver-vide : pas internes (k)")
    parser.add_argument("--cerveau", type=int, default=3, help="hiver-vide : nœuds du cerveau")
    parser.add_argument("--perception", action="store_true", help="hiver-vide : arcs de e")
    parser.add_argument("--relatif", action="store_true", help="hiver-vide : avancer, D, G")
    parser.add_argument("--sources", type=int, default=0, help="hiver-vide : sources fixes")
    parser.add_argument("--rayon", type=int, default=2, help="hiver-vide : rayon des sources")
    parser.add_argument("--diffusion", type=float, default=0.0, help="hiver-vide : diffusion")
    parser.add_argument("--pourriture", type=float, default=0.0, help="hiver-vide : pourriture")
    parser.add_argument("--dechet", type=float, default=0.0, help="hiver-vide : diffusion déchet")
    parser.add_argument("--tout-manger", action="store_true", help="hiver-vide : toute la case")
    parser.add_argument("--sous-regime", default="saisons", help="hiver-vide : régime rejoué")
    parser.add_argument("--years", type=int, default=0, help="hiver-vide : durée en années")
    parser.add_argument("--division", type=int, default=100, help="hiver-vide : seuil")
    parser.add_argument("--sans-dechet", action="store_true", help="hiver-vide : ni déchet")
    parser.add_argument("--signal", action="store_true", help="hiver-vide : signal d'hiver h")
    parser.add_argument("--signal-printemps", action="store_true", help="hiver-vide : signal d'été")
    parser.add_argument("--commandee", action="store_true", help="perceptions commandées")
    parser.add_argument("--saison-continue", action="store_true",
                        help="avec --commandee : h mesure la saison")  # fmt: skip
    parser.add_argument("--cout-noeud", type=int, default=0, help="coût par nœud allumé")
    parser.add_argument("--echelle", type=int, default=1, help="multiplie les énergies")
    parser.add_argument("--e-gradue", action="store_true", help="mesure e graduée et signée")
    parser.add_argument("--sans-milieu", action="store_true",
                        help="sans la scène du milieu (page trop lourde)")  # fmt: skip
    args = parser.parse_args()
    explicit = args.steps is not None  # durée demandée, autre que celle de l'expérience
    args.steps = args.steps or 20_000

    nodes = ["capteur", "ingérer", "bouger", "caché"]
    expected = None  # effectif final relevé par l'expérience, quand la population n'est pas gardée
    series = None  # sorties de l'expérience (csv), quand elles existent
    season = None  # (année, été) : scènes calées sur l'hiver (hiver vide)
    if args.regime == "fondateur":
        spec = importlib.util.spec_from_file_location("directions_run", DIRECTIONS)
        directions = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(directions)
        monde, corps = directions.ESPACE, directions.CORPS
        founder = np.load(FONDATEUR / "out" / "fondateur.npy")
        # même flux que experiments/fondateur/run.py, régime « directions »
        rng = np.random.default_rng([args.seed, 7, 2, 0, RATES.index(args.mu), args.replicate])
        clones = np.repeat(founder[None], 300, axis=0)
        vie = Vie(clones, monde, rng, args.mu, directions.BOUND, corps)
        measured_path = FONDATEUR / "out" / "absent.npz"
        nodes = ["capteur", "c1", "c2", "c3", *corps.motors]
        series = FONDATEUR / "out" / "fondateur_unique.csv"
        if series.exists():
            with open(series) as handle:
                for row in csv.DictReader(handle):
                    if (row["regime"], float(row["mu"]), int(row["replicate"]), row["step"]) == (
                        "directions", args.mu, args.replicate, "20000"):  # fmt: skip
                        expected = int(float(row["effectif"]))
    elif args.regime == "saisons-directions":
        spec = importlib.util.spec_from_file_location("saisons_directions_run", SAISONS_DIR)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        monde, corps = module.SAISONS, module.CORPS
        rng = np.random.default_rng([args.seed, args.replicate, 0, 8])  # régime « saisons »
        args.mu = 0.5
        pop = corps.arch.random(rng, 300, module.BOUND)
        vie = Vie(pop, monde, rng, args.mu, module.BOUND, corps)
        measured_path = SAISONS_DIR.parent / "out" / "absent.npz"
        nodes = ["capteur", "c1", "c2", "c3", *corps.motors]
        series = SAISONS_DIR.parent / "out" / "saisons_directions.csv"
        if series.exists():
            with open(series) as handle:
                for row in csv.DictReader(handle):
                    if (row["regime"], int(row["replicate"]), row["year"]) == (
                        "saisons", args.replicate, str(args.steps // 100 - 1)):  # fmt: skip
                        expected = int(float(row["effectif_hiver"]))
    elif args.regime == "capteur-interne":
        spec = importlib.util.spec_from_file_location("capteur_interne_run", INTERNE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        monde, corps = module.TEMOIN, module.CORPS
        rng = np.random.default_rng([args.seed, args.replicate, 0, 10])  # régime « témoin »
        args.mu = 0.5
        pop = corps.arch.random(rng, 300, module.BOUND)
        vie = Vie(pop, monde, rng, args.mu, module.BOUND, corps)
        measured_path = INTERNE.parent / "out" / "absent.npz"
        nodes = ["capteur", "c1", "c2", *corps.motors]
        series = INTERNE.parent / "out" / "capteur_interne.csv"
        if series.exists():
            with open(series) as handle:
                for row in csv.DictReader(handle):
                    if (row["regime"], int(row["replicate"]), row["window_end"]) == (
                        "témoin", args.replicate, str(args.steps)):  # fmt: skip
                        expected = int(float(row["effectif"]))
    elif args.regime == "mutation-poids":
        spec = importlib.util.spec_from_file_location("mutation_poids_run", MUTATION)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        vie = module.naissance("témoin", args.replicate, args.seed)
        monde, corps = vie.monde, vie.corps
        args.mu = module.RATE
        measured_path = MUTATION.parent / "out" / "absent.npz"
        nodes = ["capteur", "c1", "c2", *corps.motors]
        series = MUTATION.parent / "out" / "mutation_poids.csv"
        if series.exists():
            with open(series) as handle:
                for row in csv.DictReader(handle):
                    if (row["regime"], int(row["replicate"]), row["window_end"]) == (
                        "témoin", args.replicate, str(args.steps)):  # fmt: skip
                        expected = int(float(row["effectif"]))
    elif args.regime == "impulsion":
        spec = importlib.util.spec_from_file_location("impulsion_run", IMPULSION)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        vie = module.naissance("témoin", args.replicate, args.seed, taux=args.taux)
        monde, corps = vie.monde, vie.corps
        args.mu = args.taux * module.mp.RATE
        measured_path = IMPULSION.parent / "out" / "absent.npz"
        nodes = ["capteur", "c1", "c2", *corps.motors]
        stem = "impulsion" + (f"_taux{args.taux}" if args.taux != 1 else "")
        series = IMPULSION.parent / "out" / f"{stem}.csv"
        if series.exists():
            with open(series) as handle:
                for row in csv.DictReader(handle):
                    if (row["regime"], int(row["replicate"]), row["window_end"]) == (
                        "témoin", args.replicate, str(args.steps)):  # fmt: skip
                        expected = int(float(row["effectif"]))
    elif args.regime == "saisons-interne":
        spec = importlib.util.spec_from_file_location("saisons_interne_run", SAISONS_INT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        vie = module.naissance("saisons", args.replicate, args.seed)
        monde, corps = vie.monde, vie.corps
        args.mu = module.mp.RATE
        measured_path = SAISONS_INT.parent / "out" / "absent.npz"
        nodes = ["capteur", "c1", "c2", *corps.motors]
        series = SAISONS_INT.parent / "out" / "saisons_interne.csv"
        if series.exists():
            with open(series) as handle:
                for row in csv.DictReader(handle):
                    if (row["regime"], int(row["replicate"]), row["year_end"]) == (
                        "saisons", args.replicate, str(args.steps)):  # fmt: skip
                        expected = int(float(row["effectif_hiver"]))
    elif args.regime in ("hiver-vide", "hiver-vide-impulsion"):
        spec = importlib.util.spec_from_file_location("saisons_interne_run", SAISONS_INT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        forcage = 1 if args.regime == "hiver-vide-impulsion" else None  # hiver-impulsion
        module.configure(winter=args.hiver, vide=True, division=args.division, forcage=forcage,
                         eat_cost=args.manger, move_cost=args.bouger, cap=args.cap,
                         inflow=args.apport, summer=args.ete, taux=args.taux,
                         premier=args.premier_ete, rampe=args.rampe,
                         depart=args.depart, ticks=args.ticks,
                         cerveau=args.cerveau, perception=args.perception,
                         relatif=args.relatif, sources=args.sources, rayon=args.rayon,
                         diffusion=args.diffusion, pourriture=args.pourriture,
                         dechet=args.dechet, tout=args.tout_manger,
                         sans_dechet=args.sans_dechet,
                         signal=args.signal or args.signal_printemps,
                         printemps=args.signal_printemps, commandee=args.commandee,
                         saison_continue=args.saison_continue,
                         cout_noeud=args.cout_noeud, echelle=args.echelle,
                         e_gradue=args.e_gradue)  # fmt: skip
        season = (
            (args.ete + args.hiver, args.ete, module.EXTRA)  # après configure : EXTRA à jour
            if args.regime == "hiver-vide-impulsion" and args.sous_regime == "saisons"
            else None  # sans saisons : scènes au départ, au pas 2 000 et à la fin
        )
        if args.years:  # simulation d'une autre durée : années entières
            args.steps, explicit = module.year_end(args.years - 1), True
        if not explicit:  # l'expérience compte des années entières de 94 pas
            args.steps = module.year_end(round(20_000 / module.YEAR) - 1)
        vie = module.naissance(args.sous_regime, args.replicate, args.seed)
        monde, corps = vie.monde, vie.corps
        args.mu = args.taux * module.mp.RATE
        measured_path = SAISONS_INT.parent / "out" / "absent.npz"
        if corps.perception_arcs:  # e (et h) hors du cerveau, nœuds du cerveau c1 … cn
            inputs = ["e", "h"] if corps.signal_hiver else ["e"]
            brain = [f"c{i}" for i in range(1, corps.arch.n_brain + 1)]
            nodes = [*inputs, *brain, *corps.motors]
        else:
            nodes = ["capteur", *[f"c{i}" for i in range(1, corps.arch.n_brain)], *corps.motors]
        default = module.year_end(round(20_000 / module.YEAR) - 1)
        stem = module.STEM + (f"_{args.steps}pas" if args.steps != default else "")
        if args.years and args.years != round(20_000 / module.YEAR):  # nom donné par run.py
            stem = module.STEM + f"_{args.years * module.YEAR}pas"
        series = SAISONS_INT.parent / "out" / f"{stem}.csv"
        if series.exists():
            with open(series) as handle:
                for row in csv.DictReader(handle):
                    if (row["regime"], int(row["replicate"]), row["year_end"]) == (
                        args.sous_regime, args.replicate, str(args.steps)):  # fmt: skip
                        expected = int(float(row["effectif_hiver"]))
    elif args.regime == "directions":
        spec = importlib.util.spec_from_file_location("directions_run", DIRECTIONS)
        directions = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(directions)
        monde = directions.REGIMES["directions"][0]
        corps = directions.CORPS
        rng = np.random.default_rng(
            [args.seed, args.replicate, list(directions.REGIMES).index("directions"), 6]
        )
        pop = corps.arch.random(rng, 300, directions.BOUND)
        vie = Vie(pop, monde, rng, 0.1, directions.BOUND, corps)
        measured_path = DIRECTIONS.parent / "out" / "populations_finales.npz"
        measured_key = f"directions_{args.replicate}"
        nodes = ["capteur", "c1", "c2", "c3", *corps.motors]
    elif args.regime == "saisons":
        spec = importlib.util.spec_from_file_location("saisons_reserve_run", RESERVE)
        reserve = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(reserve)
        monde = reserve.REGIMES["saisons"][0]
        rng = np.random.default_rng(
            [args.seed, args.replicate, list(reserve.REGIMES).index("saisons"), 4]
        )
        vie = Vie(ARCH.random(rng, 300, reserve.BOUND), monde, rng, 0.1, reserve.BOUND)
        measured_path = RESERVE.parent / "out" / "populations_finales.npz"
        measured_key = f"saisons_{args.replicate}"
    else:
        monde = ESPACE
        vie = naissance("espace", args.replicate, args.seed)
        measured_path = HERE / "out" / "populations_finales.npz"
        measured_key = f"espace_{args.replicate}"
    interne = vie.corps.capteur_interne
    n_brain = vie.corps.arch.n_brain
    if not interne:
        classify, kinds = Classifier(), KINDS
    elif n_brain == 3:
        classify = CerveauClassifier()
        kinds = [*CERVEAU_KINDS, "imagination", "cycle_visible", "multi_attracteurs"]
    else:
        classify = CerveauClassifierN(n_brain)
        kinds = [*cerveau_kinds_n(n_brain), "imagination", "cycle_visible", "multi_attracteurs"]
    if vie.corps.perception_arcs:
        kinds.remove("imagination")
    if vie.corps.signal_hiver:
        kinds.append("verrou_lu")
    ptbn_col = kinds.index("controle_cerveau") if "controle_cerveau" in kinds else None
    genealogy = Genealogy(vie)
    scenes = []
    scenes_plan = list(SCENES)
    scenes_plan[-1] = ("Fin", args.steps - 300)
    if explicit and args.steps > 20_000:  # simulation prolongée : le milieu et la fin en plus
        half = args.steps // 2
        scenes_plan[-1] = ("Pas 19 700", 19_700)
        scenes_plan += [(f"Pas {half:,}".replace(",", " "), half), ("Fin", args.steps - 300)]
    if season is not None:  # scènes calées sur l'hiver (Quentin, 19 décembre au soir)
        year, summer, extra = season
        args.frames = max(args.frames, year + 50)  # 50 pas avant l'hiver, l'hiver, l'été suivant
        # débuts des hivers, lus sur le calendrier du monde (premier été allongé, hivers
        # progressifs compris) ; une scène commence 50 pas avant un hiver
        cal = vie.monde
        starts = [t for t in range(1, args.steps) if cal.is_summer(t - 1) and not cal.is_summer(t)]
        full = next(k for k, t in enumerate(starts)
                    if all(not cal.is_summer(t + i) for i in range(cal.winter)))  # fmt: skip
        middle = next(k for k, t in enumerate(starts) if t - 50 >= max(2_000, starts[full] + year))
        last = max(k for k, t in enumerate(starts) if t - 50 + args.frames <= args.steps)
        scenes_plan = [("Départ", 0), (f"Hiver {middle + 1}", starts[middle] - 50),
                       (f"Hiver {last + 1}", starts[last] - 50)]  # fmt: skip
        if extra or cal.hiver_rampe:  # le premier hiver complet a sa propre scène
            scenes_plan.insert(1, (f"Hiver {full + 1}", starts[full] - 50))
        if args.sans_milieu:  # page sous 32 Mio (énergies sur 16 bits, populations de 1000)
            scenes_plan = [x for x in scenes_plan if x[0] != f"Hiver {middle + 1}"]
    for name, start in scenes_plan:
        history = []  # âges des agents finis juste avant la scène, pour la longévité
        while vie.t < start:
            vie.step()
            genealogy.update(vie)
            history = [*history[-LIFE_WINDOW + 1 :], (vie.ended_ages, vie.ended_divided)]
        present = vie.ident.tolist()  # vivants au début de la scène
        scene = record(vie, args.frames, classify, history, genealogy)
        cut, family = genealogy.families(present, scene["ident"], start)
        tree = genealogy.tree(scene["ident"], vie.t, classify, ptbn_col, interne,
                              vie.corps.arch.n_in)  # fmt: skip
        scenes.append({"name": name, "start": start + 1, **scene, "family": family,
                       "family_cut": cut, "tree": tree})  # fmt: skip
        print(f"scène « {name} » : pas {start + 1} à {vie.t}, {len(scene['ident'])} agents")
    while vie.t < args.steps and len(vie):  # jusqu'à la fin de l'expérience, pour la vérifier
        vie.step()

    out = HERE / "out"
    out.mkdir(exist_ok=True)
    if measured_path.exists() and vie.t == 20_000 == args.steps:
        same = np.array_equal(np.load(measured_path)[measured_key], vie.population)
        print("population finale identique à celle mesurée par run.py :", "oui" if same else "NON")
        if not same:
            raise SystemExit("la population rejouée n'est pas celle de l'expérience")

    if expected is not None and vie.t == args.steps:
        print(f"effectif final {len(vie)}, relevé par run.py : {expected}")
        if len(vie) != expected:
            raise SystemExit("la population rejouée n'est pas celle de l'expérience")

    # Part des cerveaux à nœud de contrôle (PTBN) sur toute l'expérience, pour cette
    # population et en moyenne dans le régime neutre (relevés de l'expérience)
    trace = None
    spec = {"impulsion": ("témoin", "window_end", "neutre"),
            "mutation-poids": ("témoin", "window_end", "neutre"),
            "saisons-interne": ("saisons", "year_end", "neutre à saisons"),
            "hiver-vide": ("saisons", "year_end", "neutre à saisons"),
            "hiver-vide-impulsion": (args.sous_regime, "year_end", "neutre à saisons"),
            }.get(args.regime)  # fmt: skip
    if spec and series is not None and series.exists():
        regime, tcol, neutral = spec
        mine, others = {}, {}
        with open(series) as handle:
            for row in csv.DictReader(handle):
                t, v = int(row[tcol]), row["controle_cerveau"]
                if v in ("", "nan") or t > args.steps:
                    continue
                if row["regime"] == regime and int(row["replicate"]) == args.replicate:
                    mine[t] = float(v)
                elif row["regime"] == neutral:
                    others.setdefault(t, []).append(float(v))
        times = sorted(mine)
        trace = {
            "t": times,
            "value": [round(mine[t], 4) for t in times],
            "neutre": [round(float(np.mean(others[t])), 4) if t in others else None for t in times],
        }
    convergence = None
    if args.regime == "hiver-vide-impulsion" and series is not None and series.exists():
        convergence = convergence_data(module, series, args.sous_regime, args.replicate)
    data = {
        "convergence": convergence,
        "regime": args.regime,
        "mu": args.mu,
        "height": monde.height,
        "width": monde.width,
        "food_cap": monde.food_cap,
        "food_scale": min(monde.food_cap, 7),  # la grille code la nourriture sur 0 à 7
        "tox": monde.tox,
        "divide_at": monde.divide_at,
        "costs": {
            "gain": monde.gain,
            "upkeep": monde.upkeep,
            "eat": monde.eat_cost,
            "move": monde.move_cost,
            "poison": monde.poison,
            "node": monde.node_cost,
        },  # fmt: skip
        "summer": monde.summer,
        "winter": monde.winter,
        "hiver_vide": monde.hiver_vide,
        "premier_ete": monde.premier_ete if monde.extra_summer else 0,
        "hiver_rampe": monde.hiver_rampe,
        "hiver_depart": monde.winter_length(0) if monde.hiver_rampe else 0,
        "forcage": corps.forced_ticks,
        "replicate": args.replicate,
        "seed": args.seed,
        "nodes": nodes,
        "ncols": len(nodes)
        if interne and not vie.corps.perception_arcs
        else len(nodes) - vie.corps.arch.n_in
        if vie.corps.perception_arcs
        else len(nodes) - 1,
        "signal": vie.corps.signal_hiver,
        "commandee": vie.corps.perception_commandee,
        "e_gradue": vie.corps.e_gradue,
        "e_max": vie.monde.gain * vie.monde.food_cap,
        "moment_signal": vie.corps.moment_signal,
        "perception": vie.corps.perception_arcs,
        "relatif": vie.corps.relatif,
        "dechet": monde.dechet,
        "sources": {
            "centers": monde.source_centers().tolist(),
            "radius": monde.rayon_source,
            "diffusion": monde.diffusion,
            "pourriture": monde.pourriture,
            "dechet": monde.diffusion_dechet,
        }
        if monde.sources
        else None,
        "interne": interne,
        "strength": vie.strength,
        "kinds": kinds,
        "ptbn_uniforme": (
            None
            if not interne
            else exact_brain_kinds(vie.bound)["controle_cerveau"]
            if n_brain == 3
            else sampled_brain_law(n_brain, vie.bound)["controle_cerveau"]
        ),  # fmt: skip
        "trace": trace,
        "steps": args.steps,
        "brain": n_brain,
        "ticks": vie.corps.ticks,
        "scenes": scenes,
    }
    page = (HERE / "voir.html").read_text(encoding="utf-8")
    marker = "/*DONNEES*/null"
    assert page.count(marker) == 1
    suffix = f"_mu{args.mu:g}" if args.regime == "fondateur" else ""
    if args.taux != 1:
        suffix += f"_taux{args.taux}"
    if args.ete != 80:
        suffix += f"_ete{args.ete}"
    if args.premier_ete:
        suffix += f"_premier{args.premier_ete}"
    if args.rampe:
        suffix += f"_rampe{args.rampe}"
    if args.depart:
        suffix += f"_depart{args.depart}"
    if args.ticks != 3:
        suffix += f"_k{args.ticks}"
    if args.cerveau != 3:
        suffix += f"_cerveau{args.cerveau}"
    if args.perception:
        suffix += "_perception"
    if args.relatif:
        suffix += "_relatif"
    if args.sources:
        suffix += f"_sources{args.sources}r{args.rayon}_diffusion{args.diffusion:g}"
    if args.pourriture:
        suffix += f"_pourriture{args.pourriture:g}"
    if args.dechet:
        suffix += f"_dechet{args.dechet:g}"
    if args.tout_manger:
        suffix += "_toutmanger"
    if args.sans_dechet:
        suffix += "_sansdechet"
    if args.signal or args.signal_printemps:
        suffix += "_signalprintemps" if args.signal_printemps else "_signal"
    if args.commandee:
        suffix += "_commandee" + ("_saisoncontinue" if args.saison_continue else "")
    if args.cout_noeud:
        suffix += f"_coutnoeud{args.cout_noeud}"
    if args.echelle != 1:
        suffix += f"_echelle{args.echelle}"
    if args.e_gradue:
        suffix += "_egradue"
    if args.sous_regime != "saisons":
        suffix += "_" + args.sous_regime.replace(" ", "-")
    if args.hiver != 14:
        suffix += f"_hiver{args.hiver}"
    if args.apport != 200:
        suffix += f"_apport{args.apport:g}"
    if args.division != 100:
        suffix += f"_division{args.division}"
    if args.cap != 5:
        suffix += f"_cap{args.cap}"
    if args.manger != 1:
        suffix += f"_manger{args.manger}"
    if args.bouger != 1:
        suffix += f"_bouger{args.bouger}"
    if explicit and args.steps != 20_000:
        suffix += f"_{args.steps}pas"
    path = out / f"monde_2d_{args.regime}{suffix}_pop{args.replicate}.html"  # un fichier par cas
    path.write_text(page.replace(marker, json.dumps(data, separators=(",", ":"))), encoding="utf-8")
    print(f"page : {path} ({path.stat().st_size / 1e6:.1f} Mo)")


if __name__ == "__main__":
    main()
