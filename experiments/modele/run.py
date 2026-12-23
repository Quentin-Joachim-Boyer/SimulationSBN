"""Séries d'évolution du modèle courant (SIMULATION.md ; journal 2026-12-23_allegement).

Deux régimes : « saisons » (la nourriture disparaît l'hiver) et « sans saisons » (elle arrive
toute l'année ; h suit quand même le calendrier, il ne dit donc rien : modèle nul de la
saison). Dans chaque population, le génotype fantôme sert de modèle nul aux mesures portant sur
un génotype (part des génotypes qui hibernent). Une ligne par population et par année.

    PYTHONPATH=src python experiments/modele/run.py [--ete 60] [--hiver 30] [--rampe 1]
        [--noeud 0.1] [--e-binaire]
        [--connexion 0.01] [--rep 24] [--annees N | --arret] [--jobs 2] [--graine 0]
"""

from __future__ import annotations

import argparse
import csv
import warnings
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from simsbn import hibernation as hb
from simsbn.modele import AVANCER, INGERER, Corps, K, Monde, Vie

OUT = Path(__file__).resolve().parent / "out"
REGIMES = ("saisons", "sans saisons")
SAISONS = ("ete", "hiver")
COMPTES = ("mange", "avance", "tourne", "ecoute_e", "ecoute_h", "noeuds")
MESURES = ["effectif_ete", "effectif_hiver", "perte_hiver", "hibernants", "hiberne_genome",
           "hiberne_fantome", "poids_genome", "poids_fantome", "reflexe_h_genome",
           "reflexe_h_fantome", "generation",
           *[f"{c}_{s}" for c in COMPTES for s in SAISONS]]  # fmt: skip
SUIVIES = ["perte_hiver", "hibernants", "avance_hiver", "ecoute_h_ete"]  # arrêt à la convergence
POPULATION = 300  # agents au départ, génotypes au hasard


def nom(args) -> str:
    """Nom des sorties : le calendrier, puis ce qui diffère du modèle par défaut."""
    out = f"modele_ete{args.ete}_hiver{args.hiver}" + (f"_rampe{args.rampe}" if args.rampe else "")
    if args.noeud != Monde.noeud:
        out += f"_noeud{args.noeud:g}"
    if args.e_binaire:
        out += "_ebinaire"
    if args.connexion:
        out += f"_connexion{args.connexion:g}"
    if args.reflexes:
        out += "_reflexes"
    return out + (f"_graine{args.graine}" if args.graine else "")


def mondes(args) -> dict[str, tuple[Monde, Corps]]:
    w = Monde(ete=args.ete, hiver=args.hiver, rampe=args.rampe, noeud=args.noeud,
              connexion=args.connexion)  # fmt: skip
    corps = Corps(e_signee=not args.e_binaire, reflexes=args.reflexes)
    return {"saisons": (w, corps), "sans saisons": (replace(w, saisons=False), corps)}


def naissance(args, regime: str, r: int) -> Vie:
    w, corps = mondes(args)[regime]
    rng = np.random.default_rng([args.graine, r, REGIMES.index(regime)])
    return Vie(corps.aleatoire(rng, POPULATION), w, corps, rng)


def reflexe_h(genome) -> float:
    """Part des génotypes dont les arcs h → ingérer et h → avancer sont négatifs."""
    n = genome.shape[1] - K - 4
    return float(((genome[:, 1, K + n + INGERER] < 0) & (genome[:, 1, K + n + AVANCER] < 0)).mean())


def une_annee(vie: Vie) -> list[float]:
    """Un été puis un hiver ; les mesures de l'année (NaN après une extinction)."""
    w = vie.monde
    effectifs = []
    for duree in (w.ete, w.duree_hiver(w.instant(vie.t)[0])):
        for _ in range(duree):
            if len(vie):
                vie.step()
        effectifs.append(len(vie))
    if not len(vie):
        return [float(effectifs[0]), 0.0] + [np.nan] * (len(MESURES) - 2)
    st = vie.stats()
    genome = hb.hibernent(vie.corps, w, vie.genome, vie.cerveau).mean()
    fantome = hb.hibernent(vie.corps, w, vie.fantome, vie.cerveau).mean()
    valeurs = {
        "effectif_ete": effectifs[0], "effectif_hiver": effectifs[1],
        "perte_hiver": 1 - effectifs[1] / effectifs[0], "hibernants": vie.hibernants(),
        "hiberne_genome": genome, "hiberne_fantome": fantome,
        # somme des |w| d'un génotype (33 poids), moyenne sur les agents
        "poids_genome": np.abs(vie.genome).sum(axis=(1, 2)).mean(),
        "poids_fantome": np.abs(vie.fantome).sum(axis=(1, 2)).mean(),
        # réflexe d'hiver : arcs h → ingérer et h → avancer tous deux négatifs (au hasard : 0,16)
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
                        help="pas d'hiver ajoutés par an, depuis 10 (0 : fixe)")  # fmt: skip
    parser.add_argument("--noeud", type=float, default=Monde.noeud,
                        help="coût d'un nœud allumé (un moteur coûte 1)")  # fmt: skip
    parser.add_argument("--e-binaire", action="store_true", help="e = 1 si l'énergie a monté")
    parser.add_argument("--connexion", type=float, default=0.0,
                        help="coût par |w| des arcs partant d'un nœud allumé")  # fmt: skip
    parser.add_argument("--reflexes", action="store_true", help="arcs perception → moteur")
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
