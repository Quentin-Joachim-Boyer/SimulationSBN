"""Page du monde 2D : rejoue pas à pas une population d'une série de run.py.

    PYTHONPATH=src python experiments/modele/voir.py [--ete 60 --hiver 30 --rampe 1] [--noeud 0.1]
        [--regime saisons] [--population 0] [--annees N] [--sans-milieu]

Resimule la population (même graine que run.py), enregistre trois ou quatre scènes d'une année
et 50 pas (du départ, d'un hiver du milieu, du dernier hiver) et les insère dans ``voir.html``,
une page autonome. Vérifie que l'effectif final est celui que run.py a relevé.
"""

from __future__ import annotations

import argparse
import base64
import csv
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
import run

from simsbn.modele import AVANCER, DROITE, GAUCHE, INGERER, MOTEURS, K, mise_a_jour

HERE = Path(__file__).parent
FAMILIES = 7  # au plus 7 familles colorées par scène (palette d'Okabe et Ito, sans le vert)
LIFE_WINDOW = 100  # pas sur lesquels les âges moyens sont calculés
SCALE = 30000  # m_e est enregistrée en entier signé : round(m_e × SCALE)
# Octet d'état d'un agent : ce qu'il a fait pendant le pas, et ce qui lui est arrivé.
SENSOR, EAT, MOVE, TURN, BORN, FED, _, CUE = (1 << k for k in range(8))
FOOD_SAT = 10.0  # la teinte de la nourriture est pleine à 10 unités (enregistrée sur 0 à 255)


def encode(values, dtype) -> str:
    """Base64 coupé d'un point tous les 16 caractères (retiré par la page avant décodage) :
    sans cela, une suite de données peut ressembler par hasard à une clé d'accès, et la
    détection de secrets de GitHub refuse le fichier (20 décembre)."""
    text = base64.b64encode(np.asarray(values, dtype=dtype).tobytes()).decode("ascii")
    return ".".join(text[i : i + 16] for i in range(0, len(text), 16))


class Genealogy:
    """Parent, naissance, fin et génotype de chaque agent de la simulation rejouée."""

    def __init__(self, vie):
        self.parent, self.born, self.ended, self.geno = {}, {}, {}, {}
        self.keys: dict[bytes, int] = {}
        self.matrices: list[np.ndarray] = []
        for k, ident in enumerate(vie.ident.tolist()):
            self.parent[ident], self.born[ident] = -1, vie.t
            self.geno[ident] = self._key(vie.genome[k])

    def _key(self, W) -> int:
        raw = np.asarray(W, dtype=np.int8).tobytes()
        if raw not in self.keys:
            self.keys[raw] = len(self.matrices)
            self.matrices.append(np.array(W))
        return self.keys[raw]

    def update(self, vie) -> None:
        """À appeler après chaque ``vie.step()``."""
        for ident in vie.finis.tolist():
            self.ended[ident] = vie.t
        if len(vie.nes):
            rows = dict(zip(vie.ident.tolist(), range(len(vie)), strict=True))
            for c, p in zip(vie.nes.tolist(), vie.parents_nes.tolist(), strict=True):
                self.parent[c], self.born[c] = p, vie.t
                self.geno[c] = self._key(vie.genome[rows[c]])

    def ancestor_at(self, ident: int, t: int) -> int:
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
        else:
            while hi - lo > 1:
                mid = (lo + hi) // 2
                lo, hi = (mid, hi) if count(mid) <= FAMILIES else (lo, mid)
            cut = lo
        roots = [self.ancestor_at(i, cut) for i in scene_agents]
        rank = {r: min(k, FAMILIES) for k, (r, _) in enumerate(Counter(roots).most_common())}
        return cut, [rank[r] for r in roots]

    def tree(self, scene_agents, end) -> dict:
        """Les agents de la scène et leurs ancêtres jusqu'à leur ancêtre commun."""
        paths = []
        for ident in scene_agents:
            path = [ident]
            while self.parent[path[-1]] >= 0:
                path.append(self.parent[path[-1]])
            paths.append(path[::-1])
        common = 0
        while paths and all(len(p) > common and p[common] == paths[0][common] for p in paths):
            common += 1
        keep = common - 1 if common else 0
        index: dict[int, int] = {}
        nodes = []
        for path in paths:
            for ident in path[keep:]:
                if ident not in index:
                    index[ident] = len(nodes)
                    nodes.append(ident)
        geno_ids = sorted({self.geno[i] for i in nodes})
        local = {g: k for k, g in enumerate(geno_ids)}
        parent, mut = [], []
        for ident in nodes:
            p = self.parent[ident]
            parent.append(index.get(p, -1))
            mine = self.matrices[self.geno[ident]]
            mut.append(int(np.count_nonzero(mine != self.matrices[self.geno[p]])) if p >= 0 else 0)
        return {"parent": parent, "born": [self.born[i] for i in nodes],
                "ended": [min(self.ended.get(i, end + 1), end + 1) for i in nodes],
                "geno": [local[self.geno[i]] for i in nodes], "mut": mut,
                "node": [index[i] for i in scene_agents], "common": common > 0}  # fmt: skip


def record(vie, frames: int, history, genealogy) -> dict:
    """Avance ``vie`` de ``frames`` pas et renvoie la scène, prête pour le JSON."""
    w, corps, n = vie.monde, vie.corps, vie.corps.cerveau
    grid = np.zeros((frames, w.cases), dtype=np.uint8)
    counts, index, cell, state, energy, heading, pre, post, level = ([] for _ in range(9))
    summer, geno, generation, mutations = [], [], [], []
    genotypes, matrices, agents, local = {}, [], [], {}
    divided: set[int] = set()
    ended = list(history)
    ages = {"age_division": [], "age_mort": [], "part_division": [], "age_vivants": []}

    def genotype_index(W) -> int:
        # rangée par génotype, aplatie pour la page : lignes e, h, cerveau (colonnes : cerveau
        # et moteurs), puis les arcs cerveau → perception
        key = tuple(W[: K + n, K:].ravel().tolist()) + tuple(W[K : K + n, :K].ravel().tolist())
        if key not in genotypes:
            genotypes[key] = len(genotypes)
            matrices.append(W.copy())
        return genotypes[key]

    for f in range(frames):
        ids = vie.ident.tolist()
        before = {i: (b, p, g, m) for i, b, p, g, m in zip(
            ids, vie.cerveau.tolist(), vie.perception.tolist(), vie.genome.copy(),
            vie.moteurs.tolist(), strict=True)}  # fmt: skip
        summer.append(int(w.est_ete(vie.t)))
        vie.step()
        genealogy.update(vie)
        divided |= {local[i] for i in vie.finis[vie.fins_division].tolist() if i in local}
        ended.append((vie.fins_ages, vie.fins_division))
        recent = ended[-LIFE_WINDOW:]
        age = np.concatenate([a for a, _ in recent])
        split = np.concatenate([d for _, d in recent])
        mean = lambda x: round(float(x.mean()), 2) if len(x) else None  # noqa: E731
        ages["age_division"].append(mean(age[split]))
        ages["age_mort"].append(mean(age[~split]))
        ages["part_division"].append(mean(split.astype(float)))
        ages["age_vivants"].append(mean(vie.t - vie.naissance))
        grid[f] = np.minimum(np.round(vie.nourriture / FOOD_SAT * 255), 255)
        counts.append(len(vie))
        # une fille née à ce pas a l'état et l'action d'avant de son parent
        parent_of = dict(zip(vie.nes.tolist(), vie.parents_nes.tolist(), strict=True))
        check = []
        for k, ident in enumerate(vie.ident.tolist()):
            if ident not in local:
                local[ident] = len(agents)
                agents.append((ident, int(vie.lignee[k]), genotype_index(vie.genome[k]),
                               int(vie.naissance[k])))  # fmt: skip
            src = ident if ident in before else parent_of.get(ident)
            b, p, g, m = before[src]
            geno.append(genotype_index(g))
            bits = SENSOR * int(vie.va_bien[k]) | CUE * (1 - summer[-1]) | FED * int(vie.servi[k])
            bits |= EAT * m[INGERER] | MOVE * m[AVANCER] | TURN * int(m[DROITE] or m[GAUCHE])
            if ident not in before:
                bits |= BORN
            state.append(bits)
            # état du cerveau avant le pas (bits 0 à n − 1), bit n, perceptions e et h ensuite
            pre.append((1 << n) | sum(v << i for i, v in enumerate(b))
                       | sum(v << (n + 1 + i) for i, v in enumerate(p)))  # fmt: skip
            # état du cerveau après le pas (bits 0 à n − 1), puis les moteurs du pas suivant
            apres = [*vie.cerveau[k].tolist(), *vie.moteurs[k].tolist()]
            post.append(sum(v << i for i, v in enumerate(apres)))
            level.append(int(np.rint(vie.mesure[k] * SCALE)))
            index.append(local[ident])
            check.append((g, b, p, k))
        # contrôle : rejouer le pas depuis l'état d'avant redonne l'état d'après
        g = np.array([c[0] for c in check]).reshape(-1, corps.d, corps.d)
        b = np.array([c[1] for c in check]).reshape(-1, n)
        p = np.array([c[2] for c in check]).reshape(-1, K)
        rows = np.array([c[3] for c in check], dtype=int)
        mes = np.stack([vie.mesure[rows], np.full(len(rows), 1.0 - summer[-1])], axis=1)
        p2, b2, m2 = mise_a_jour(corps, g, b, p, mes)
        assert np.array_equal(b2, vie.cerveau[rows]) and np.array_equal(p2, vie.perception[rows])
        assert np.array_equal(m2, vie.moteurs[rows])
        cell.extend(vie.case.tolist())
        heading.extend(vie.cap.tolist())
        energy.extend(np.rint(vie.energie).astype(int).tolist())
        generation.extend(vie.generation.tolist())
        mutations.extend(vie.mutations.tolist())
    return {
        "frames": frames, "grid": encode(grid, np.uint8), "counts": counts, "summer": summer,
        "index": encode(index, "<u2"), "cell": encode(cell, "<u2"),
        "state": encode(state, np.uint8), "energy": encode(energy, np.uint8),
        "pre": encode(pre, np.uint8), "post": encode(post, np.uint8),
        "level": encode(level, "<i2"), "geno": encode(geno, "<u2"),
        "gen": encode(generation, "<u2"), "mut": encode(mutations, "<u2"),
        "ident": [a[0] for a in agents], "lineage": [a[1] for a in agents],
        "divided": [int(a in divided) for a in range(len(agents))],
        "born": [a[3] for a in agents], **ages, "genotype": [a[2] for a in agents],
        "weights": [list(key) for key in genotypes], "heading": encode(heading, np.uint8),
    }  # fmt: skip


def convergence_data(rows, regime: str, population: int) -> dict | None:
    """Courbes des mesures suivies pour l'arrêt à la convergence (moyenne du régime rejoué,
    cette population, l'autre régime) et verdict de la fin (``run.convergence``)."""
    series = {g: {} for g in run.REGIMES}
    for x in rows:
        series[x["regime"]].setdefault(int(x["population"]), []).append(
            [float(x[m]) if x[m] not in ("", "nan") else np.nan for m in run.MESURES])
    years = max(len(v) for v in series[regime].values())
    if years < 20:
        return None
    lists = {g: [v for _, v in sorted(pops.items())] for g, pops in series.items()}
    checks = run.convergence(lists, 10, 0.02, np.random.default_rng(0))
    other = [g for g in run.REGIMES if g != regime][0]

    def mean(pops, k):
        arr = np.array([[y[k] for y in pop] + [np.nan] * (years - len(pop)) for pop in pops])
        with np.errstate(invalid="ignore"):
            return [None if np.isnan(v) else round(float(v), 4) for v in np.nanmean(arr, axis=0)]

    out = {"t": list(range(1, years + 1)), "window": 10, "measures": run.SUIVIES, "regime": {},
           "mine": {}, "autre": {}, "autre_nom": other, "verdict": {}}  # fmt: skip
    for m in run.SUIVIES:
        k = run.MESURES.index(m)
        out["regime"][m] = mean(lists[regime], k)
        out["autre"][m] = mean(lists[other], k)
        mine = series[regime].get(population, [])
        out["mine"][m] = [None if np.isnan(y[k]) else round(float(y[k]), 4) for y in mine]
    for g, m, d, lo, hi, ok in checks:
        if g == regime:
            out["verdict"][m] = {"d": d, "lo": lo, "hi": hi, "tol": 0.02, "ok": ok}
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ete", type=int, default=run.Monde.ete)
    parser.add_argument("--hiver", type=int, default=run.Monde.hiver)
    parser.add_argument("--rampe", type=int, default=run.Monde.rampe)
    parser.add_argument("--noeud", type=float, default=run.Monde.noeud)
    parser.add_argument("--connexion", type=float, default=run.Monde.connexion)
    parser.add_argument("--energie", type=float, default=run.Monde.energie_totale)
    parser.add_argument("--diffusion", type=float, default=run.Monde.diffusion)
    parser.add_argument("--hiver-cout", type=float, default=run.Monde.hiver_cout)
    parser.add_argument("--division", type=float, default=run.Monde.division)
    parser.add_argument("--depart", type=int, default=run.POPULATION, help="agents au départ")
    parser.add_argument("--mutation", type=float, default=1.0, help="multiple de 1/96 par poids")
    parser.add_argument("--graine", type=int, default=0)
    parser.add_argument("--regime", default="saisons", choices=run.REGIMES)
    parser.add_argument("--population", type=int, default=0)
    parser.add_argument("--annees", type=int, help="défaut : la durée de la série dans out/")
    parser.add_argument("--sans-milieu", action="store_true", help="sans la scène du milieu")
    args = parser.parse_args()
    stem = run.nom(args)
    # la série de ce nom exactement (pas une variante dont le nom commence pareil)
    found = sorted(p for p in run.OUT.glob(f"{stem}_*ans.csv")
                   if re.fullmatch(rf"{re.escape(stem)}_\d+ans\.csv", p.name))  # fmt: skip
    rows = list(csv.DictReader(open(found[-1]))) if found else []
    years = args.annees or (max(int(x["annee"]) for x in rows) + 1 if rows else 40)
    finals = {int(x["population"]): float(x["effectif_hiver"]) for x in rows
              if x["regime"] == args.regime and int(x["annee"]) == years - 1}  # fmt: skip
    if finals and not finals.get(args.population, 0) > 0:
        vivantes = [r for r, v in sorted(finals.items()) if v > 0]
        raise SystemExit(f"population {args.population} éteinte ; vivantes : {vivantes}")
    vie = run.naissance(args, args.regime, args.population)
    w = vie.monde
    steps, frames = w.debut_annee(years), w.annee + 50
    starts = [w.debut_annee(y) + w.ete for y in range(years)]  # premiers pas des hivers
    middle = next(k for k, t in enumerate(starts) if t - 50 >= 2_000)
    last = max(k for k, t in enumerate(starts) if t - 50 + frames <= steps)
    plan = [("Départ", 0), (f"Hiver {middle + 1}", starts[middle] - 50),
            (f"Hiver {last + 1}", starts[last] - 50)]  # fmt: skip
    if args.sans_milieu:
        plan.pop(1)
    genealogy, scenes, history = Genealogy(vie), [], []
    for name, start in plan:
        while vie.t < start:
            vie.step()
            genealogy.update(vie)
            history = [*history[-LIFE_WINDOW + 1 :], (vie.fins_ages, vie.fins_division)]
        present = vie.ident.tolist()
        scene = record(vie, frames, history, genealogy)
        cut, family = genealogy.families(present, scene["ident"], start)
        tree = genealogy.tree(scene["ident"], vie.t)
        scenes.append({"name": name, "start": start + 1, **scene, "family": family,
                       "family_cut": cut, "tree": tree})  # fmt: skip
        print(f"scène « {name} » : pas {start + 1} à {vie.t}, {len(scene['ident'])} agents")
    while vie.t < steps and len(vie):
        vie.step()
    if rows and years == max(int(x["annee"]) for x in rows) + 1:
        expected = next(int(float(x["effectif_hiver"])) for x in rows if x["regime"] == args.regime
                        and int(x["population"]) == args.population
                        and int(x["annee"]) == years - 1)  # fmt: skip
        print(f"effectif final {len(vie)}, relevé par run.py : {expected}")
        if len(vie) != expected:
            raise SystemExit("la population rejouée n'est pas celle de l'expérience")
    data = {
        "convergence": convergence_data(rows, args.regime, args.population) if rows else None,
        "height": w.hauteur, "width": w.largeur, "food_cap": f"{FOOD_SAT:g}",
        "divide_at": w.division, "diffusion": w.diffusion,
        "hiver_cout": w.hiver_cout, "energie_totale": w.energie_totale,
        "costs": {"upkeep": w.metabolisme, "eat": w.moteur, "move": w.moteur,
                  "node": w.noeud, "connexion": w.connexion},
        "summer": w.ete, "winter": w.hiver, "rampe": w.rampe, "hiver_depart": w.hiver_depart,
        "debuts": [w.debut_annee(y) for y in range(years + 1)],
        "saisons": w.saisons,
        "e_max": w.echelle_e, "level_scale": SCALE, "mu": vie.taux, "replicate": args.population,
        "brain": vie.corps.cerveau,
        "nodes": ["e", "h", *[f"c{i}" for i in range(1, vie.corps.cerveau + 1)], *MOTEURS],
        "ncols": vie.corps.cerveau + len(MOTEURS), "scenes": scenes,
    }  # fmt: skip
    page = (HERE / "voir.html").read_text(encoding="utf-8")
    marker = "/*DONNEES*/null"
    assert page.count(marker) == 1
    suffix = "" if args.regime == "saisons" else "_sanssaisons"
    path = run.OUT / f"page_{stem}_{years}ans{suffix}_pop{args.population}.html"
    path.write_text(page.replace(marker, json.dumps(data, separators=(",", ":"))), encoding="utf-8")
    print(f"page : {path} ({path.stat().st_size / 1e6:.1f} Mo)")


if __name__ == "__main__":
    main()
