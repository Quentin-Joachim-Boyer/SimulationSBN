"""Saisons cachées dans la configuration actuelle (capteur dans le cerveau, mutation par poids).

    python experiments/saisons_interne/run.py    # écrit out/saisons_interne.png et .csv
    python experiments/saisons_interne/run.py --vide --hiver 25    # hiver vide de 25 pas

Protocole et hypothèses : journal/2026-12-19_saisons-interne.md. Une valeur par année (80 pas
d'été puis 20 d'hiver) ; comparaisons à génération égale et à pas égal.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import warnings
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from simsbn import attracteurs as att
from simsbn.monde import Vie
from simsbn.stats import format_p, permutation_test
from simsbn.structure import (
    CERVEAU_KINDS,
    CerveauClassifier,
    CerveauClassifierN,
    cerveau_kinds_n,
    sampled_brain_law,
)
from simsbn.viz import BLUE, INK, MUTED, ORANGE, apply_style

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location(
    "mutation_poids_run", HERE.parent / "mutation_poids" / "run.py"
)
mp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mp)
ci = mp.ci  # capteur interne : corps, borne, loi uniforme

SUMMER, WINTER = 80, 20
YEAR = SUMMER + WINTER


def build(
    pourriture: float = 0.0,
    vide: bool = False,
    division: int = 40,
    eat: int = 1,
    move: int = 1,
    cap: int = 5,
    inflow: float = 200.0,
    premier: int = 0,
    rampe: int = 0,
    depart: int = 0,
    sources: int = 0,
    rayon: int = 2,
    diffusion: float = 0.0,
    dechet: float = 0.0,
    tout: bool = False,
    sans_dechet: bool = False,
    node: int = 0,
    echelle: int = 1,
) -> dict:
    """Régimes ; ``pourriture`` > 0 : nourriture périssable dans les deux mondes spatiaux ;
    ``vide`` : l'hiver vide les cases (régime saisons seulement) ; ``division`` : seuil de
    division, dans les trois régimes ; ``echelle`` multiplie toutes les énergies (gain, coûts,
    seuil de division, donc énergie de départ) sauf le coût d'un nœud allumé ``node``
    (journal 2026-12-23_cout-differencie)."""
    e, t = echelle, ci.TEMOIN
    sans = replace(t, pourriture=pourriture, divide_at=division * e, eat_cost=eat * e,
                   move_cost=move * e, gain=t.gain * e, upkeep=t.upkeep * e,
                   poison=t.poison * e, food_cap=cap, inflow=inflow, sources=sources,
                   rayon_source=rayon, diffusion=diffusion, diffusion_dechet=dechet,
                   tout_manger=tout, dechet=not sans_dechet, node_cost=node)  # fmt: skip
    saisons = replace(sans, summer=SUMMER, winter=WINTER, premier_ete=premier, hiver_rampe=rampe,
                      hiver_depart=depart)  # fmt: skip
    return {  # nom : (monde, couleur)
        "saisons": (replace(saisons, hiver_vide=vide), ORANGE),
        "sans saisons": (sans, BLUE),
        # le neutre reste le nul de la dérive : avec « tout manger », un repas y vaut toujours
        # une unité, et on lui garde le coût de manger de référence (1) pour qu'il vive
        "neutre à saisons": (replace(saisons, neutral=True, pourriture=0.0, sources=0,
                                     diffusion=0.0, diffusion_dechet=0.0, tout_manger=False,
                                     eat_cost=(1 if tout else eat) * e), MUTED),
    }


REGIMES = build()
SEED_ID, STEM = 13, "saisons_interne"  # flux de nombres aléatoires et nom des sorties
CORPS = ci.CORPS  # perception en contrôle ; configure(forcage=1) : en impulsion
TAUX = 1  # multiplie le taux de mutation (journal 2026-12-19_mutation-famine)
EXTRA = 0  # pas d'été ajoutés au début (première année plus longue)
RAMPE = 0  # hivers progressifs : l'hiver s'allonge de RAMPE pas par an jusqu'à WINTER
DEPART = 0  # durée du premier hiver de la rampe (0 : RAMPE)


def winter_of(y: int) -> int:
    """Durée de l'hiver de l'année ``y``."""
    return min(WINTER, (DEPART or RAMPE) + RAMPE * y) if RAMPE else WINTER


def year_end(y: int) -> int:
    """Pas de la fin de l'année ``y`` (y = 0 : la première)."""
    return EXTRA + sum(SUMMER + winter_of(k) for k in range(y + 1))


def configure(
    pourriture: float = 0.0,
    winter: int = 20,
    vide: bool = False,
    division: int = 40,
    forcage: int | None = None,
    eat_cost: int = 1,
    move_cost: int = 1,
    cap: int = 5,
    inflow: float = 200.0,
    summer: int = 80,
    taux: int = 1,
    premier: int = 0,
    rampe: int = 0,
    depart: int = 0,
    ticks: int = 3,
    cerveau: int = 3,
    perception: bool = False,
    relatif: bool = False,
    sources: int = 0,
    rayon: int = 2,
    diffusion: float = 0.0,
    dechet: float = 0.0,
    tout: bool = False,
    sans_dechet: bool = False,
    signal: bool = False,
    printemps: bool = False,
    commandee: bool = False,
    saison_continue: bool = False,
    cout_noeud: int = 0,
    echelle: int = 1,
    e_gradue: bool = False,
) -> None:
    """Autres régimes, autre flux de nombres aléatoires, autres fichiers de sortie :
    nourriture périssable (journal/2026-12-19_nourriture-perissable.md) ou hiver vide de
    ``winter`` pas (journal/2026-12-19_hiver-vide.md)."""
    global REGIMES, SEED_ID, STEM, SUMMER, WINTER, YEAR, CORPS, TAUX, EXTRA, RAMPE, DEPART
    global SOURCES, SIGNAL, COMMANDEE
    SOURCES, SIGNAL, COMMANDEE = sources, signal, commandee
    TAUX, RAMPE, DEPART = taux, rampe, depart
    EXTRA = max(0, premier - summer)  # pas d'été ajoutés au début
    SUMMER, WINTER, YEAR = summer, winter, summer + winter
    # mêmes flux : mêmes populations au départ ; ticks = k (journal 2026-12-19_rythme-k)
    CORPS = replace(ci.CORPS, forcage=forcage, ticks=ticks, cerveau=cerveau,
                    perception_arcs=perception)  # fmt: skip
    if relatif:  # avancer, tourner à droite, à gauche (journal 2026-12-20_moteurs-relatifs)
        CORPS = replace(CORPS, motors=RELATIFS)
    if signal:  # signal d'hiver (journal 2026-12-20_signal-hiver)
        CORPS = replace(CORPS, signal_hiver=True)
        if printemps:  # signal au premier pas de l'été (même journal, 19 h 39)
            CORPS = replace(CORPS, moment_signal="printemps")
    if commandee:  # perceptions commandées, k = 1 (journal 2026-12-23_perception-commandee)
        CORPS = replace(CORPS, perception_commandee=True, ticks=1, forcage=1)
        if saison_continue:  # la mesure de la saison vaut 1 à chaque pas d'hiver
            CORPS = replace(CORPS, moment_signal="continu")
        if e_gradue:  # e = variation d'énergie / (gain × cap) (journal 2026-12-23_e-gradue)
            CORPS = replace(CORPS, e_gradue=True)
    set_brain(cerveau, perception, relatif)  # mesures de structure selon la taille du cerveau
    REGIMES = build(pourriture, vide, division, eat_cost, move_cost, cap, inflow, premier, rampe,
                    depart, sources, rayon, diffusion, dechet, tout, sans_dechet,
                    cout_noeud, echelle)  # fmt: skip
    if vide:
        SEED_ID, STEM = 17, f"hiver_vide_{winter}" + (f"_division_{division}" * (division != 40))
    elif pourriture:
        SEED_ID, STEM = 14, "saisons_perissable"
    else:
        SEED_ID, STEM = 13, "saisons_interne"
    if summer != 80:  # été long (journal 2026-12-19_ete-long)
        STEM += f"_ete{summer}"
    if forcage == 1:
        STEM += "_impulsion"
    if inflow != 200:  # été plus faste (journal 2026-12-19_ete-faste)
        STEM += f"_apport{inflow:g}"
    if cap != 5:  # limite de nourriture par case (journal 2026-12-19_limite-nourriture)
        STEM += f"_cap{cap}"
    if eat_cost != 1:  # coûts relevés (journal 2026-12-19_couts)
        STEM += f"_manger{eat_cost}"
    if move_cost != 1:
        STEM += f"_bouger{move_cost}"
    if taux != 1:
        STEM += f"_taux{taux}"
    if EXTRA:  # première année plus longue (journal 2026-12-19_premier-ete)
        STEM += f"_premier{premier}"
    if rampe:  # hivers progressifs (journal 2026-12-19_hivers-progressifs)
        STEM += f"_rampe{rampe}"
    if depart:  # rampe lente (journal 2026-12-19_rampe-lente)
        STEM += f"_depart{depart}"
    if ticks != ci.CORPS.ticks:  # autre rythme interne (journal 2026-12-19_rythme-k)
        STEM += f"_k{ticks}"
    if cerveau != 3:  # cerveau de 4 ou 5 nœuds (journal 2026-12-19_cerveau-4-5)
        STEM += f"_cerveau{cerveau}"
    if perception:  # arcs de perception −E, 0, +E (journal 2026-12-20_perception-arcs)
        STEM += "_perception"
    if relatif:
        STEM += "_relatif"
    if sources:  # sources fixes et diffusion (journal 2026-12-20_sources-diffusion)
        STEM += f"_sources{sources}r{rayon}_diffusion{diffusion:g}"
    if vide and pourriture:
        STEM += f"_pourriture{pourriture:g}"
    if dechet:
        STEM += f"_dechet{dechet:g}"
    if tout:  # tout manger (journal 2026-12-20_sources-diffusion)
        STEM += "_toutmanger"
    if sans_dechet:  # monde simplifié (journal 2026-12-20_monde-simplifie)
        STEM += "_sansdechet"
    if signal:
        STEM += "_signalprintemps" if printemps else "_signal"
    if commandee:
        STEM += "_commandee" + ("_saisoncontinue" if saison_continue else "")
    if cout_noeud:  # coût par nœud allumé (journal 2026-12-23_cout-noeuds)
        STEM += f"_coutnoeud{cout_noeud}"
    if echelle != 1:  # énergies multipliées (journal 2026-12-23_cout-differencie)
        STEM += f"_echelle{echelle}"
    if e_gradue:  # mesure e graduée (journal 2026-12-23_e-gradue)
        STEM += "_egradue"


SOURCES = 0  # sources fixes (configure)
RELATIFS = ("ingérer", "avancer", "droite", "gauche")
# moteurs relatifs : virages l'été et l'hiver, après un échec moins après un repas, chiralité
RELATIF_KINDS = ["tourner_ete", "tourner_hiver", "dependance_virage", "chiralite"]


PERCEPTION_KINDS = ["arcs_controles", "arcs_aucun", "arcs_tous", "arcs_positifs"]


def perception_measures(population, n: int) -> list[float]:
    """Arcs de perception (ligne 0) : part des arcs non nuls (nœuds que le stimulus force),
    part des agents sans aucun arc (stimulus sans effet), avec tous les arcs (le stimulus
    remet tout le cerveau dans un même état), part des arcs non nuls qui valent +E."""
    k = CORPS.n_perception
    arcs = np.asarray(population)[:, 0, k : k + n]
    on = arcs != 0
    positive = (arcs > 0).sum() / max(on.sum(), 1)
    return [on.mean(), (~on).all(axis=1).mean(), on.all(axis=1).mean(), positive]


# Signal d'hiver (journal 2026-12-20_signal-hiver) : arcs h → cerveau non nuls ; verrou : un
# nœud de contrôle du cerveau (il garde sa valeur sans entrée) que h et e poussent en sens
# contraires (l'un l'allume, l'autre l'éteint) ; verrou lu : un verrou qui agit sur un autre
# nœud (cerveau ou moteur) ; verrou par h : un nœud de contrôle que h force.
SIGNAL_KINDS = ["signal_arcs", "verrou", "verrou_lu", "verrou_h"]
SIGNAL = False
# Perceptions commandées (journal 2026-12-23_perception-commandee) : écoute, part des agents
# dont le nœud de perception est allumé, par saison, et au pas du signal.
COMMANDEE_KINDS = ["ecoute_e_ete", "ecoute_e_hiver", "ecoute_h_ete", "ecoute_h_hiver",
                   "ecoute_signal", "noeuds_ete", "noeuds_hiver"]  # fmt: skip
COMMANDEE = False


def control_nodes(core, n: int) -> np.ndarray:
    """``(N, n)`` : le nœud j garde sa valeur dans tous les états, sans entrée."""
    maps = att.absent_maps(core, n)  # (N, 2^n) état suivant
    states = np.arange(2**n)
    bits = (states[:, None] >> np.arange(n)) & 1  # (2^n, n)
    nxt = (maps[:, :, None] >> np.arange(n)) & 1  # (N, 2^n, n)
    return (nxt == bits[None]).all(axis=1)


def signal_measures(population, core, n: int) -> list[float]:
    population = np.asarray(population)
    e, h = population[:, 0, 2 : 2 + n], population[:, 1, 2 : 2 + n]
    control = control_nodes(core, n)
    latch = control & (h * e < 0)
    out = np.asarray(core)[:, :n, :] != 0
    out[:, np.arange(n), np.arange(n)] = False  # la boucle sur soi ne compte pas
    read = latch & out.any(axis=2)
    by_h = control & (h != 0)
    return [(h != 0).mean(), latch.any(axis=1).mean(), read.any(axis=1).mean(),
            by_h.any(axis=1).mean()]  # fmt: skip


def signal_law(samples: int = 200_000) -> dict[str, float]:
    """Mesures du signal sur des génotypes tirés au hasard (Monte-Carlo, graine fixe)."""
    if not SIGNAL:
        return {}
    population = CORPS.random(np.random.default_rng(0), samples, ci.BOUND)
    k = CORPS.arch.n_in
    values = signal_measures(population, population[:, k:, k:], N_BRAIN)
    return dict(zip(SIGNAL_KINDS, values, strict=True))


def set_brain(n: int, perception: bool = False, relatif: bool = False) -> None:
    """Noms des mesures et classement de structure pour un cerveau de ``n`` nœuds (pour
    n = 3, ceux de la version de référence, inchangés), et mesures des arcs de perception."""
    global N_BRAIN, STRUCT, NAMES, POINTS, TESTED, PANELS, _classify, PERCEPTION, RELATIF
    N_BRAIN, PERCEPTION, RELATIF = n, perception, relatif
    STRUCT = list(CERVEAU_KINDS) if n == 3 else cerveau_kinds_n(n)
    extra = (PERCEPTION_KINDS if perception else []) + (RELATIF_KINDS if relatif else [])
    # monde à sources : distance aux sources, part des tentatives de manger empoisonnées
    extra += ["distance_source", "poison_ete", "poison_hiver"] if SOURCES else []
    extra += SIGNAL_KINDS if SIGNAL else []
    extra += COMMANDEE_KINDS if COMMANDEE else []
    NAMES = ["effectif_ete", "effectif_hiver", "perte_hiver", "economie_hiver",
             "bouger_hiver_moins_ete", "manger_ete", "manger_hiver", "bouger_ete",
             "bouger_hiver", "dependance", "persistance", "imagination", "generation",
             "mutations", "gain_ete", "gain_hiver", "boucles", "diversite", *STRUCT,
             *att.KINDS, *att.ACTION_KINDS, *extra]  # fmt: skip
    POINTS = {"perte_hiver", "economie_hiver", "bouger_hiver_moins_ete", "manger_ete",
              "manger_hiver", "bouger_ete", "bouger_hiver", "dependance", "imagination",
              "boucles", "diversite", *STRUCT, *att.KINDS, *att.ACTION_KINDS,
              *(m for m in extra if m != "distance_source")}  # fmt: skip
    TESTED = ["perte_hiver", "economie_hiver", "bouger_hiver_moins_ete", "gain_hiver",
              "dependance", "persistance", "imagination", "boucles", "diversite", *STRUCT,
              *att.KINDS, *att.ACTION_KINDS, *extra]  # fmt: skip
    pc = ("pc2_po1_poids", "PC de 2 nœuds (poids)") if n == 3 else ("pc_poids", "Une PC (poids)")
    PANELS = [  # (mesure, titre, unité, loi uniforme ou None)
        ("effectif_hiver", "Effectif en fin d'hiver", "agents vivants", None),
        ("economie_hiver", "Économie d'hiver (manger)", "points", None),
        ("bouger_hiver_moins_ete", "Déplacement : hiver moins été", "points", None),
        ("imagination", "Le cerveau peut allumer le capteur", "%", "imagination"),
        (*pc, "%", pc[0]),
        ("controle_cerveau", "PTBN (stimulus absent)", "%", "controle_cerveau"),
    ]
    _classify = CerveauClassifier() if n == 3 else CerveauClassifierN(n)


def null_law() -> dict[str, float]:
    """Loi uniforme des mesures : exacte pour 3 nœuds, estimée sur 200 000 cerveaux sinon."""
    if N_BRAIN == 3:
        return ci.null_law() | att.null_law(ci.BOUND, CORPS.ticks) | perception_law() | signal_law()
    positive = ci.BOUND / (2 * ci.BOUND + 1)
    law = sampled_brain_law(N_BRAIN, ci.BOUND) | att.sampled_law(ci.BOUND, CORPS.ticks, N_BRAIN)
    law |= {"imagination": 1 - (1 - positive) ** (N_BRAIN - 1), "boucles": positive}
    return {m: v for m, v in law.items() if not m.endswith("_se")} | perception_law() | signal_law()


def perception_law() -> dict[str, float]:
    """Arcs de perception tirés au hasard parmi −E, 0, +E (loi exacte)."""
    if not PERCEPTION:
        return {}
    n = N_BRAIN
    if COMMANDEE:  # arcs uniformes dans [−2, 2]
        return {"arcs_controles": 4 / 5, "arcs_aucun": (1 / 5) ** n, "arcs_tous": (4 / 5) ** n,
                "arcs_positifs": 1 / 2}  # fmt: skip
    return {"arcs_controles": 2 / 3, "arcs_aucun": (1 / 3) ** n, "arcs_tous": (2 / 3) ** n,
            "arcs_positifs": 1 / 2}  # fmt: skip


set_brain(3)


def naissance(regime: str, r: int, seed: int = 0, pop: int = 300) -> Vie:
    """La population ``r`` du régime au pas 0 (aussi utilisée par la visualisation)."""
    rng = np.random.default_rng([seed, r, list(REGIMES).index(regime), SEED_ID])
    population = CORPS.random(rng, pop, ci.BOUND)
    vie = Vie(population, REGIMES[regime][0], rng, TAUX * mp.RATE, ci.BOUND, CORPS, par_poids=True)
    if SIGNAL:  # le calendrier du signal est celui du régime saisons, pour tous les régimes
        vie.cue_world = REGIMES["saisons"][0]
    return vie


def one_population(task):
    """Une valeur de chaque mesure par année (``SUMMER`` pas d'été puis ``WINTER`` d'hiver)."""
    regime, r, pop, years, seed = task
    vie = naissance(regime, r, seed, pop)
    series = live_years(vie, 0, years)
    final = {"population": vie.population.astype(np.int8), "brain": vie.brain.astype(np.int8)}
    return regime, r, series, len(vie), final


def one_chunk(task):
    """Une tranche d'années d'une population, reprise là où elle s'était arrêtée (arrêt à la
    convergence) : ``vie`` vaut None à la première tranche. Rend aussi l'état, pour la suite."""
    regime, r, pop, first, years, seed, vie = task
    if vie is None:
        vie = naissance(regime, r, seed, pop)
    return regime, r, live_years(vie, first, years), vie


def live_years(vie, first: int, years: int) -> np.ndarray:
    """Fait vivre ``vie`` pendant les années ``first`` à ``first + years - 1`` ; une colonne de
    mesures par année (NaN après une extinction)."""
    series = np.full((len(NAMES), years), np.nan)
    for i in range(years):
        y = first + i
        sizes = []
        near = np.nan  # distance moyenne à la source la plus proche, en fin d'été
        for length in (SUMMER + (EXTRA if y == 0 else 0), winter_of(y)):
            for _ in range(length):
                if len(vie):
                    vie.step()
            sizes.append(len(vie))
            if SOURCES and len(sizes) == 1 and len(vie) and not vie.monde.neutral:
                near = float(vie.monde.distance_source(vie.cell).mean())
        if not len(vie):
            break
        st = vie.stats()
        series[:, i] = [
            sizes[0], sizes[1], 1 - sizes[1] / sizes[0] if sizes[0] else np.nan,
            st["economie_hiver"], st["bouger_hiver"] - st["bouger_ete"], st["manger_ete"],
            st["manger_hiver"], st["bouger_ete"], st["bouger_hiver"], st["dependance"],
            st["persistance"], ci.imagination(core(vie), N_BRAIN), vie.generation.mean(),
            vie.mutations.mean(), gain(st, "ete"), gain(st, "hiver"),
            ci.boucles(core(vie), N_BRAIN),
            len(np.unique(vie.population.reshape(len(vie), -1), axis=0)) / len(vie),
            *_classify(core(vie)),
            *att.measures(core(vie), vie.brain, CORPS.ticks),  # attracteurs, fin d'hiver
            *att.action_measures(core(vie), vie.brain, CORPS.ticks, eat_column()),
            *(perception_measures(vie.population, N_BRAIN) if PERCEPTION else []),
            *([st[m] for m in RELATIF_KINDS] if RELATIF else []),
            *([near, st["empoisonnees_ete"], st["empoisonnees_hiver"]] if SOURCES else []),
            *(signal_measures(vie.population, core(vie), N_BRAIN) if SIGNAL else []),
            *([st[m] for m in COMMANDEE_KINDS] if COMMANDEE else []),
        ]  # fmt: skip
    return series


def core(vie) -> np.ndarray:
    """Le bloc cerveau et moteurs de chaque génotype (sans la ligne et la colonne du nœud de
    perception quand il y en a une) : la forme qu'attendent les mesures du cerveau."""
    n_in = CORPS.arch.n_in
    return vie.population[:, n_in:, n_in:]


def eat_column() -> int:
    """Colonne du moteur « ingérer » dans le bloc cerveau et moteurs (``core``)."""
    return CORPS.arch.n_brain + CORPS.motors.index("ingérer")


def gain(st: dict, season: str) -> float:
    """Gain net moyen d'une tentative de manger dans la saison : 4 × servie − 1 − 4 × poison."""
    w = REGIMES["saisons"][0]  # le coût de manger peut être relevé
    return w.gain * st[f"servies_{season}"] - w.eat_cost - w.poison * st[f"empoisonnees_{season}"]


def scale(name):
    return 100 if name in POINTS else 1


def figure(results, null, path, suptitle):
    import matplotlib.pyplot as plt

    apply_style()
    fig, axes = plt.subplots(2, 3, figsize=(14, 7.2), layout="constrained", sharex=True)
    g = NAMES.index("generation")
    for ax, (measure, title, unit, law) in zip(axes.flat, PANELS, strict=True):
        m = NAMES.index(measure)
        for regime, (_, color) in REGIMES.items():
            data = scale(measure) * results[regime][m]
            gens = results[regime][g]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                if np.isnan(data).all():
                    continue
                x = np.nanmean(gens, axis=0)
                low, high = np.nanpercentile(data, [25, 75], axis=0)
                mean = np.nanmean(data, axis=0)
            ax.fill_between(x, low, high, color=color, alpha=0.12, linewidth=0)
            ax.plot(x, mean, color=color, linewidth=1.6, label=f"régime {regime}")
        if law is not None:
            ax.axhline(100 * null[law], color=INK, linewidth=1, linestyle=(0, (1, 2)),
                       label="loi uniforme")  # fmt: skip
        if unit == "points":
            ax.axhline(0, color=INK, linewidth=0.8)
        else:
            ax.set_ylim(bottom=0)
        ax.set_ylabel(unit)
        ax.set_title(title)
    for ax in axes[1]:
        ax.set_xlabel("génération moyenne")
    handles, labels = axes[1, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=len(labels))
    fig.suptitle(suptitle, x=0.01, ha="left", color=INK, fontsize=12)
    fig.savefig(path, dpi=160)
    plt.close(fig)


# Arrêt à la convergence (Quentin, 20 décembre ; journal 2026-12-20_arret-convergence) : les
# mesures suivies, et la variation tolérée d'une fenêtre à la suivante (fractions : en valeur
# absolue ; effectif : relative)
STOP_MEASURES = ["dependance_virage", "cycle_visible", "mange_oscille", "effectif_ete"]
CHECK_COLUMNS = ["annee", "regime", "mesure", "variation", "bas", "haut", "seuil", "convergee"]


def convergence_checks(results, years: int, window: int, seuil: float, rng) -> list[tuple]:
    """Pour chaque régime non neutre et chaque mesure suivie : écart, par population vivante,
    entre la moyenne des ``window`` dernières années et celle des ``window`` d'avant ; moyenne
    et intervalle à 95 % (bootstrap sur les populations). Tolérance : ± seuil (fractions) ou
    ± seuil × 2,5 de la moyenne (effectif : ± 5 % avec seuil 0,02). Convergée si tout
    l'intervalle tient dans la tolérance, ou si l'écart moyen y tient sans tendance nette
    (l'intervalle contient 0) : une mesure bruitée mais plate converge aussi."""
    rows = []
    for g, arr in results.items():
        if g == "neutre à saisons":
            continue
        for m in STOP_MEASURES + (["bouger_hiver", "verrou_lu"] if SIGNAL else []):
            if m not in NAMES:
                continue
            k = NAMES.index(m)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                last = np.nanmean(arr[k, :, years - window : years], axis=1)
                prev = np.nanmean(arr[k, :, years - 2 * window : years - window], axis=1)
            d = (last - prev)[~np.isnan(last - prev)]
            if len(d) < 3:
                continue
            boot = d[rng.integers(0, len(d), (2000, len(d)))].mean(axis=1)
            lo, hi = np.percentile(boot, [2.5, 97.5])
            tol = seuil * 2.5 * float(np.nanmean(last)) if m == "effectif_ete" else seuil
            flat = abs(d.mean()) < tol and lo <= 0 <= hi
            rows.append((years, g, m, float(d.mean()), float(lo), float(hi), tol,
                         bool((-tol < lo and hi < tol) or flat)))  # fmt: skip
    return rows


def run_until_converged(args, reps):
    """Toutes les populations avancent par tranches de ``args.tranche`` années ; après chaque
    tranche, dès que deux fenêtres sont disponibles, on mesure la convergence ; on s'arrête
    quand toutes les mesures suivies ont convergé, ou à ``args.annees_max``."""
    rng = np.random.default_rng([args.seed, 13, 777])
    states = {(g, r): None for g in REGIMES for r in range(reps[g])}
    parts = {g: [] for g in REGIMES}
    checks, done = [], 0
    with Pool(args.jobs) as pool:
        while done < args.annees_max:
            n = min(args.tranche, args.annees_max - done)
            tasks = [(g, r, args.pop, done, n, args.seed, states[(g, r)]) for g, r in states]
            chunk = {g: np.full((len(NAMES), reps[g], n), np.nan) for g in REGIMES}
            for regime, r, series, vie in pool.imap_unordered(one_chunk, tasks):
                chunk[regime][:, r] = series
                states[(regime, r)] = vie
            for g in REGIMES:
                parts[g].append(chunk[g])
            done += n
            results = {g: np.concatenate(parts[g], axis=2) for g in REGIMES}
            if done < 2 * args.fenetre:
                print(f"année {done} : pas encore deux fenêtres de {args.fenetre} ans", flush=True)
                continue
            rows = convergence_checks(results, done, args.fenetre, args.seuil, rng)
            checks += rows
            print(f"année {done} : variation entre les {args.fenetre} dernières années et les "
                  f"{args.fenetre} d'avant (intervalle à 95 %)", flush=True)  # fmt: skip
            for _, g, m, d, lo, hi, tol, ok in rows:
                print(f"   {g:13} {m:18} {d:+8.3f} [{lo:+.3f} ; {hi:+.3f}]  seuil ±{tol:.3f}  "
                      f"{'convergée' if ok else '—'}", flush=True)  # fmt: skip
            if rows and all(row[-1] for row in rows):
                print(f"arrêt : convergence à l'année {done}", flush=True)
                break
        else:
            print(f"arrêt : durée maximale ({args.annees_max} ans) sans convergence complète")
    alive = {g: np.zeros(reps[g], dtype=bool) for g in REGIMES}
    finals = {}
    for (g, r), vie in states.items():
        alive[g][r] = len(vie) > 0
        finals[f"{g}|{r}|population"] = vie.population.astype(np.int8)
        finals[f"{g}|{r}|brain"] = vie.brain.astype(np.int8)
    return results, alive, finals, checks


def write_checks(path, checks) -> None:
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(CHECK_COLUMNS)
        for row in checks:
            writer.writerow([row[0], row[1], row[2], *(round(x, 5) for x in row[3:7]),
                             int(row[7])])  # fmt: skip


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--pop", type=int, default=300)
    parser.add_argument("--years", type=int, help="nombre d'années ; défaut : 20 000 pas")
    parser.add_argument("--rep", type=int, default=24)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--pourriture", type=float, default=0.0, help="nourriture périssable")
    parser.add_argument("--vide", action="store_true", help="l'hiver vide les cases")
    parser.add_argument("--hiver", type=int, default=WINTER, help="durée de l'hiver, en pas")
    parser.add_argument("--division", type=int, default=40, help="seuil de division")
    parser.add_argument("--impulsion", action="store_true", help="perception en impulsion")
    parser.add_argument("--manger", type=int, default=1, help="coût d'une tentative de manger")
    parser.add_argument("--bouger", type=int, default=1, help="coût d'un moteur de direction")
    parser.add_argument("--cap", type=int, default=5, help="nourriture maximale d'une case")
    parser.add_argument("--apport", type=float, default=200.0, help="unités par pas (été)")
    parser.add_argument("--ete", type=int, default=SUMMER, help="durée de l'été, en pas")
    parser.add_argument("--taux", type=int, default=1, help="multiplie le taux de mutation")
    parser.add_argument("--premier-ete", type=int, default=0, help="durée du premier été")
    parser.add_argument("--rampe", type=int, default=0, help="hivers progressifs : +n pas par an")
    parser.add_argument("--depart", type=int, default=0, help="durée du premier hiver de la rampe")
    parser.add_argument("--ticks", type=int, default=3, help="pas internes par pas du milieu (k)")
    parser.add_argument("--cerveau", type=int, default=3, help="nœuds du cerveau (capteur compris)")
    parser.add_argument("--perception", action="store_true", help="arcs de perception −E, 0, +E")
    parser.add_argument("--relatif", action="store_true", help="avancer, droite, gauche")
    parser.add_argument("--sources", type=int, default=0, help="sources fixes (1, 4, 9…)")
    parser.add_argument("--rayon", type=int, default=2, help="rayon des sources")
    parser.add_argument("--diffusion", type=float, default=0.0, help="diffusion de la nourriture")
    parser.add_argument("--dechet", type=float, default=0.0, help="diffusion du déchet")
    parser.add_argument("--tout-manger", action="store_true", help="manger toute la case")
    parser.add_argument("--rep-neutre", type=int, default=0, help="populations du neutre")
    parser.add_argument("--sans-dechet", action="store_true", help="ni déchet ni poison")
    parser.add_argument("--signal", action="store_true", help="signal au premier pas de l'hiver")
    parser.add_argument("--signal-printemps", action="store_true", help="signal au début de l'été")
    parser.add_argument("--commandee", action="store_true",
                        help="perceptions commandées par le cerveau, k = 1")  # fmt: skip
    parser.add_argument("--saison-continue", action="store_true",
                        help="avec --commandee : h mesure la saison (1 tout l'hiver)")  # fmt: skip
    parser.add_argument("--cout-noeud", type=int, default=0,
                        help="coût par nœud du cerveau ou de perception allumé")  # fmt: skip
    parser.add_argument("--echelle", type=int, default=1,
                        help="multiplie toutes les énergies sauf le coût d'un nœud")  # fmt: skip
    parser.add_argument("--e-gradue", action="store_true",
                        help="avec --commandee : e = variation d'énergie / (gain × cap)")
    parser.add_argument("--arret", action="store_true",
                        help="par tranches, jusqu'à la convergence (ou --annees-max)")
    parser.add_argument("--annees-max", type=int, default=100, help="arrêt : durée maximale")
    parser.add_argument("--tranche", type=int, default=5, help="arrêt : années par tranche")
    parser.add_argument("--fenetre", type=int, default=10, help="arrêt : fenêtre, en années")
    parser.add_argument("--seuil", type=float, default=0.02,
                        help="arrêt : variation par fenêtre tolérée (fractions)")
    args = parser.parse_args()
    configure(args.pourriture, args.hiver, args.vide, args.division,
              1 if args.impulsion else None, args.manger, args.bouger, args.cap,
              args.apport, args.ete, args.taux, args.premier_ete, args.rampe,
              args.depart, args.ticks, args.cerveau, args.perception,
              args.relatif, args.sources, args.rayon, args.diffusion, args.dechet,
              args.tout_manger, args.sans_dechet, args.signal or args.signal_printemps,
              args.signal_printemps, commandee=args.commandee,
              saison_continue=args.saison_continue, cout_noeud=args.cout_noeud,
              echelle=args.echelle, e_gradue=args.e_gradue)  # fmt: skip
    global STEM
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    # nombre de populations par régime : le neutre, coûteux, peut en avoir moins
    reps = {g: args.rep for g in REGIMES} | {"neutre à saisons": args.rep_neutre or args.rep}
    if args.arret:  # par tranches, jusqu'à la convergence ou à la durée maximale
        results, alive, finals, checks = run_until_converged(args, reps)
        args.years = results["saisons"].shape[2]
    else:
        args.years = args.years or round(20_000 / YEAR)
        tasks = [(g, r, args.pop, args.years, args.seed) for g in REGIMES for r in range(reps[g])]
        results = {g: np.full((len(NAMES), reps[g], args.years), np.nan) for g in REGIMES}
        alive = {g: np.zeros(reps[g], dtype=bool) for g in REGIMES}
        finals = {}  # génotypes et états des cerveaux à la fin, pour les analyses suivantes
        with Pool(args.jobs) as pool:
            for regime, r, series, size, final in pool.imap_unordered(one_population, tasks):
                results[regime][:, r] = series
                alive[regime][r] = size > 0
                for key, value in final.items():
                    finals[f"{regime}|{r}|{key}"] = value
    if args.vide and args.years != round(20_000 / YEAR):  # autre durée que 20 000 pas
        STEM += f"_{args.years * YEAR}pas"
    if args.arret:
        write_checks(out / f"{STEM}_convergence.csv", checks)
    np.savez_compressed(out / f"{STEM}_final.npz", **finals)
    for g in REGIMES:
        print(f"extinctions, {g} : {(~alive[g]).sum()}/{reps[g]}")

    gi, mi = NAMES.index("generation"), NAMES.index("mutations")
    final = {g: v[gi, :, -1] for g, v in results.items()}
    print("\ngénération moyenne à la fin, et mutations par génération")
    for g, v in final.items():
        ratio = results[g][mi, :, -1] / v
        print(f"   {g:17} {v.mean():7.1f} ± {v.std():5.1f}   mutations/génération "
              f"{ratio.mean():.3f} ± {ratio.std():.3f}")  # fmt: skip
    star = min(np.nanmin(v) for v in final.values())
    print(f"G* = {star:.1f} : comparaison à génération égale sur [{star / 2:.1f} ; {star:.1f}]")

    at_gen, by_step = {}, {}
    for g, data in results.items():
        keep = (data[gi] >= star / 2) & (data[gi] <= star)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            at_gen[g] = np.array([[np.nanmean(data[k, r][keep[r]]) for r in range(reps[g])]
                                  for k in range(len(NAMES))])  # fmt: skip
            by_step[g] = np.nanmean(data[:, :, args.years // 2 :], axis=2)

    null = null_law()
    for label, values in (("à génération égale", at_gen), ("à pas égal (seconde moitié)", by_step)):
        print(f"\n{label} : moyenne ± écart-type entre populations (en % ou points)")
        print(f"{'':24}" + "".join(f"{g:>22}" for g in REGIMES) + f"{'uniforme':>10}")
        for name in NAMES:
            m = NAMES.index(name)
            cells = []
            for g in REGIMES:
                v = scale(name) * values[g][m]
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    cells.append(f"{np.nanmean(v):9.2f} ± {np.nanstd(v):<7.2f}")
            uniform = f"{100 * null[name]:10.2f}" if name in null else ""
            print(f"{name:24}" + "".join(c.rjust(22) for c in cells) + uniform)
        rng = np.random.default_rng([args.seed, 13, 555])
        print(f"   test par permutation, {label} : saisons contre sans saisons, contre neutre")
        for name in TESTED:
            m = NAMES.index(name)
            ps = []
            for other in ("sans saisons", "neutre à saisons"):
                a, b = values["saisons"][m], values[other][m]
                ps.append("n.d." if np.isnan(b).all() else format_p(permutation_test(a, b, rng)))
            print(f"      {name:24}{ps[0]:>12}{ps[1]:>12}")

    with open(out / f"{STEM}.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["regime", "replicate", "year_end", *NAMES])
        for g, series in results.items():
            for r in range(reps[g]):
                for y in range(args.years):
                    writer.writerow([g, r, year_end(y), *series[:, r, y].round(5)])
    suptitle = (
        f"Saisons cachées, capteur dans le cerveau, mutation par poids — {args.rep} populations "
        "par régime : moyenne par année, et bande entre quartiles"
    )
    if args.vide:
        suptitle = suptitle.replace(
            "Saisons cachées", f"Hiver vide ({SUMMER} pas d'été, {WINTER} d'hiver)"
        )
    elif args.pourriture:
        suptitle = suptitle.replace(
            "Saisons cachées", f"Saisons, nourriture périssable ({args.pourriture:g})"
        )
    figure(results, null, out / f"{STEM}.png", suptitle)
    print(f"\nfigure : {out / f'{STEM}.png'}")


if __name__ == "__main__":
    main()
