"""Séries d'évolution du modèle courant (SIMULATION.md ; journal 2026-12-23_allegement).

Deux régimes : « saisons » (l'hiver, toutes les dépenses sont multipliées) et « sans saisons »
(elles ne le sont pas ; h suit quand même le calendrier, il ne dit donc rien : modèle nul de la
saison). Dans chaque population, le génotype fantôme sert de modèle nul aux mesures portant sur
un génotype (somme des |w|, réflexe d'hiver). Une ligne par population et par année.

    PYTHONPATH=src python experiments/modele/run.py [--ete 60] [--hiver 30] [--rampe 0]
        [--energie 19000] [--diffusion 0.1] [--hiver-cout 2] [--division 100] [--noeud 0.1]
        [--connexion 0.03] [--depart 300] [--mutation 1]
        [--rep 24] [--annees N | --arret] [--jobs 2] [--graine 0]
"""

from __future__ import annotations

import argparse
import csv
import warnings
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from simsbn.modele import AVANCER, TAUX, Corps, K, Monde, Vie

OUT = Path(__file__).resolve().parent / "out"
REGIMES = ("saisons", "sans saisons")
SAISONS = ("ete", "hiver")
COMPTES = ("mange", "avance", "tourne", "ecoute_e", "ecoute_h", "noeuds")
MESURES = ["effectif_ete", "effectif_hiver", "perte_hiver", "hibernants", "naissances",
           "energie_cases", "poids_genome", "poids_fantome", "reflexe_h_genome",
           "reflexe_h_fantome", "generation",
           *[f"{c}_{s}" for c in COMPTES for s in SAISONS]]  # fmt: skip
SUIVIES = ["perte_hiver", "avance_ete", "avance_hiver", "ecoute_h_ete"]  # arrêt à la convergence
POPULATION = 300  # agents au départ, génotypes au hasard


def nom(args) -> str:
    """Nom des sorties : le calendrier, puis ce qui diffère du modèle par défaut."""
    out = f"modele_ete{args.ete}_hiver{args.hiver}" + (f"_rampe{args.rampe}" if args.rampe else "")
    if args.noeud != Monde.noeud:
        out += f"_noeud{args.noeud:g}"
    if args.energie != Monde.energie_totale:
        out += f"_energie{args.energie:g}"
    if args.diffusion != Monde.diffusion:
        out += f"_diffusion{args.diffusion:g}"
    if args.hiver_cout != Monde.hiver_cout:
        out += f"_cout{args.hiver_cout:g}"
    if args.division != Monde.division:
        out += f"_division{args.division:g}"
    if args.depart != POPULATION:
        out += f"_depart{args.depart}"
    if args.mutation != 1:
        out += f"_mutation{args.mutation:g}"
    if args.connexion != Monde.connexion:
        out += f"_connexion{args.connexion:g}"
    return out + (f"_graine{args.graine}" if args.graine else "")


def mondes(args) -> dict[str, tuple[Monde, Corps]]:
    w = Monde(ete=args.ete, hiver=args.hiver, rampe=args.rampe, noeud=args.noeud,
              connexion=args.connexion, energie_totale=args.energie, diffusion=args.diffusion,
              hiver_cout=args.hiver_cout, division=args.division)  # fmt: skip
    corps = Corps()
    return {"saisons": (w, corps), "sans saisons": (replace(w, saisons=False), corps)}


def naissance(args, regime: str, r: int) -> Vie:
    w, corps = mondes(args)[regime]
    rng = np.random.default_rng([args.graine, r, REGIMES.index(regime)])
    return Vie(corps.aleatoire(rng, args.depart), w, corps, rng, taux=TAUX * args.mutation)


def reflexe_h(genome) -> float:
    """Part des génotypes dont l'arc h → avancer est négatif (au hasard : 2/5) : rester sur
    place l'hiver par un réflexe (journal 2026-12-23_monde-conserve)."""
    n = genome.shape[1] - K - 4
    return float((genome[:, 1, K + n + AVANCER] < 0).mean())


def une_annee(vie: Vie) -> list[float]:
    """Un été puis un hiver ; les mesures de l'année (NaN après une extinction)."""
    w = vie.monde
    effectifs, divisions, pas_agents, pas = [], 0, 0, 0
    for duree in (w.ete, w.duree_hiver(w.instant(vie.t)[0])):
        for _ in range(duree):
            if len(vie):
                pas_agents += len(vie)
                pas += 1
                vie.step()
                divisions += len(vie.nes) // 2
        effectifs.append(len(vie))
    if not len(vie):
        return [float(effectifs[0]), 0.0] + [np.nan] * (len(MESURES) - 2)
    st = vie.stats()
    valeurs = {
        "effectif_ete": effectifs[0], "effectif_hiver": effectifs[1],
        "perte_hiver": 1 - effectifs[1] / effectifs[0], "hibernants": vie.hibernants(),
        # divisions par agent et par an (le renouvellement) ; part de l'énergie posée sur les cases
        "naissances": divisions / (pas_agents / pas),
        "energie_cases": vie.nourriture.sum() / vie.energie_du_monde(),
        # somme des |w| d'un génotype (41 poids), moyenne sur les agents
        "poids_genome": np.abs(vie.genome).sum(axis=(1, 2)).mean(),
        "poids_fantome": np.abs(vie.fantome).sum(axis=(1, 2)).mean(),
        # réflexe d'hiver : arc h → avancer négatif (au hasard : 0,4)
        "reflexe_h_genome": reflexe_h(vie.genome), "reflexe_h_fantome": reflexe_h(vie.fantome),
        "generation": vie.generation.mean(), **st,
    }  # fmt: skip
    return [float(valeurs[m]) for m in MESURES]


def tranche(tache):
    """Quelques années d'une population, reprise là où elle s'était arrêtée."""
    args, regime, r, annees, vie = tache
    vie = naissance(args, regime, r) if vie is None else vie  # une population éteinte le reste
    return regime, r, [une_annee(vie) for _ in range(annees)], vie


def convergence(series, fenetre: int, seuil: float, rng) -> list[tuple]:
    """Pour chaque régime et mesure suivie : écart, par population vivante, entre les
    ``fenetre`` dernières années et les ``fenetre`` d'avant ; moyenne et intervalle à 95 %
    (bootstrap sur les populations). Convergée si l'intervalle tient dans ± seuil, ou si l'écart
    moyen y tient sans tendance nette (l'intervalle contient 0)."""
    lignes = []
    for regime, pops in series.items():
        for m in SUIVIES:
            k = MESURES.index(m)
            arr = np.array([[annee[k] for annee in pop] for pop in pops])  # (pops, années)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                avant = np.nanmean(arr[:, -2 * fenetre : -fenetre], 1)
                d = np.nanmean(arr[:, -fenetre:], 1) - avant
            d = d[~np.isnan(d)]
            if len(d) < 3:
                continue
            boot = d[rng.integers(0, len(d), (2000, len(d)))].mean(axis=1)
            lo, hi = np.percentile(boot, [2.5, 97.5])
            ok = (-seuil < lo and hi < seuil) or (abs(d.mean()) < seuil and lo <= 0 <= hi)
            lignes.append((regime, m, float(d.mean()), float(lo), float(hi), bool(ok)))
    return lignes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ete", type=int, default=Monde.ete, help="durée de l'été (pas)")
    parser.add_argument("--hiver", type=int, default=Monde.hiver, help="durée de l'hiver (pas)")
    parser.add_argument("--rampe", type=int, default=Monde.rampe,
                        help="pas d'hiver ajoutés par an, depuis 10 (0 : hiver fixe)")  # fmt: skip
    parser.add_argument("--noeud", type=float, default=Monde.noeud,
                        help="coût d'un nœud allumé (un moteur coûte 1)")  # fmt: skip
    parser.add_argument("--connexion", type=float, default=Monde.connexion,
                        help="coût par |w| des arcs partant d'un nœud allumé")  # fmt: skip
    parser.add_argument("--energie", type=float, default=Monde.energie_totale,
                        help="énergie totale du monde (agents et cases)")  # fmt: skip
    parser.add_argument("--diffusion", type=float, default=Monde.diffusion,
                        help="part de chaque case qui passe aux voisines à chaque pas")  # fmt: skip
    parser.add_argument("--hiver-cout", type=float, default=Monde.hiver_cout,
                        help="facteur des dépenses l'hiver")  # fmt: skip
    parser.add_argument("--division", type=float, default=Monde.division,
                        help="seuil de division (énergie de départ : la moitié)")  # fmt: skip
    parser.add_argument("--mutation", type=float, default=1.0,
                        help="taux de mutation, en multiple de 1/96 par poids")  # fmt: skip
    parser.add_argument("--depart", type=int, default=POPULATION,
                        help="agents au départ (génotypes au hasard)")  # fmt: skip
    parser.add_argument("--rep", type=int, default=24, help="populations par régime")
    parser.add_argument("--annees", type=int, default=40, help="durée sans --arret")
    parser.add_argument("--arret", action="store_true", help="jusqu'à la convergence")
    parser.add_argument("--annees-max", type=int, default=100)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--graine", type=int, default=0)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    rng = np.random.default_rng([args.graine, 777])
    etats = {(g, r): None for g in REGIMES for r in range(args.rep)}
    series = {g: [[] for _ in range(args.rep)] for g in REGIMES}
    fait, cible, pas = 0, (args.annees_max if args.arret else args.annees), 5
    with Pool(args.jobs) as pool:
        while fait < cible:
            n = min(pas, cible - fait)
            taches = [(args, g, r, n, etats[(g, r)]) for g, r in etats]
            for g, r, lignes, v in pool.imap_unordered(tranche, taches):
                series[g][r] += lignes
                etats[(g, r)] = v
            fait += n
            if not args.arret or fait < 20:
                print(f"année {fait}", flush=True)
                continue
            lignes = convergence(series, 10, 0.02, rng)
            print(f"année {fait} : variation sur 10 ans " + " ; ".join(
                f"{g}/{m} {d:+.3f}{'' if ok else ' (non)'}" for g, m, d, _, _, ok in lignes),
                flush=True)  # fmt: skip
            if all(ok for *_, ok in lignes):
                print(f"arrêt : convergence à l'année {fait}")
                break
        else:
            if args.arret:
                print(f"arrêt : durée maximale ({cible} ans) sans convergence complète")
    stem = OUT / f"{nom(args)}_{fait}ans"
    with open(f"{stem}.csv", "w", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["regime", "population", "annee", *MESURES])
        for g in REGIMES:
            for r, pop in enumerate(series[g]):
                for y, valeurs in enumerate(pop):
                    out.writerow([g, r, y, *valeurs])
    finals = {}
    for (g, r), v in etats.items():
        for name in ("genome", "fantome", "cerveau", "perception"):
            finals[f"{g}|{r}|{name}"] = getattr(v, name).astype(np.int8)
    np.savez_compressed(f"{stem}_final.npz", **finals)
    for g in REGIMES:
        dead = sum(not pop or np.isnan(pop[-1][MESURES.index("generation")]) for pop in series[g])
        print(f"extinctions, {g} : {dead}/{args.rep}")
    print(f"sorties : {stem}.csv, {stem}_final.npz")


if __name__ == "__main__":
    main()
