"""Vitesse de convergence des simulations de la rampe lente (journal 2026-12-20_convergence).

Lit les séries par année déjà enregistrées (aucune nouvelle simulation). Pour chaque
simulation, régime et mesure, sur les populations vivantes à la fin :

- temps de premier passage T50 et T90 : première année où la moyenne des populations,
  lissée sur 3 ans, a fait 50 % (90 %) du chemin entre le départ et le plateau (moyenne de
  la seconde moitié), en années et en générations ; intervalle par bootstrap sur les
  populations. Départ : la loi uniforme au temps 0 pour les mesures de génotype (c'est la
  population initiale), l'année 1 pour les mesures de résultat ;
- convergence atteinte ? écart apparié, par population, entre le dernier quart (années 47
  à 62) et le troisième (32 à 46), testé en inversant les signes au hasard : les
  populations sont indépendantes, les années successives d'une population ne le sont pas
  (autocorrélation donnée à titre de contrôle) ;
- en complément, l'ajustement exponentiel m(t) = P + (A − P) exp(−t / τ), instable ici.

    PYTHONPATH=src python experiments/convergence/convergence.py
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit

from simsbn import attracteurs as att

OUT = Path(__file__).resolve().parents[1] / "saisons_interne" / "out"
BASE = "hiver_vide_25_division_100_ete300_impulsion_apport800_rampe1_depart20"
RUNS = {"référence (3 nœuds)": ("", 3), "arcs de perception": ("_perception", 3),
        "4 nœuds": ("_cerveau4", 4), "5 nœuds": ("_cerveau5", 5),
        "moteurs relatifs": ("_perception_relatif", 3)}  # fmt: skip
REGIMES = ["saisons", "sans saisons", "neutre à saisons"]
GENOTYPE = ["cycle_visible", "mange_oscille"]  # départ : loi uniforme au temps 0
OUTCOME = ["perte_hiver", "economie_hiver"]  # départ : année 1
BOOT = 2000
SIGNS = 100_000
BOUND, TICKS = 2, 3


def load(suffix: str) -> dict[str, dict[str, np.ndarray]]:
    """``{régime: {colonne: tableau (populations, années)}}``."""
    rows = list(csv.DictReader(open(OUT / f"{BASE}{suffix}.csv")))
    years = sorted({int(r["year_end"]) for r in rows})
    data: dict[str, dict[str, np.ndarray]] = {}
    for regime in REGIMES:
        sub = [r for r in rows if r["regime"] == regime]
        reps = sorted({int(r["replicate"]) for r in sub})
        cols = [c for c in sub[0] if c not in ("regime", "replicate", "year_end")]
        arr = {c: np.full((len(reps), len(years)), np.nan) for c in cols}
        for r in sub:
            i, j = reps.index(int(r["replicate"])), years.index(int(r["year_end"]))
            for c in cols:
                arr[c][i, j] = float(r[c]) if r[c] not in ("", "nan") else np.nan
        data[regime] = arr
    return data


def law(n: int) -> dict[str, float]:
    """Valeur des mesures de génotype dans la population de départ (loi uniforme)."""
    geno = att.null_law(BOUND, TICKS) if n == 3 else att.sampled_law(BOUND, TICKS, n)
    action = att.sampled_action_law(BOUND, TICKS, n)
    return {"cycle_visible": geno["cycle_visible"], "mange_oscille": action["mange_oscille"]}


def passage(curve: np.ndarray, start: float | None) -> tuple[float, float, float]:
    """(T50, T90, plateau) ; ``curve`` indexée par année 1, 2, … ; ``start`` : valeur au
    temps 0 (sinon l'année 1 sert de départ)."""
    plateau = float(np.mean(curve[len(curve) // 2 :]))
    smooth = np.convolve(curve, np.ones(3) / 3, "same")
    smooth[0], smooth[-1] = curve[0], curve[-1]
    if start is None:
        start, t, smooth = curve[0], np.arange(1, len(curve) + 1), smooth
    else:
        t, smooth = np.arange(len(curve) + 1), np.concatenate([[start], smooth])
    way = (smooth - start) / (plateau - start) if plateau != start else np.full_like(smooth, 1.0)
    out = []
    for frac in (0.5, 0.9):
        hit = np.nonzero(way >= frac)[0]
        out.append(float(t[hit[0]]) if len(hit) else np.nan)
    return out[0], out[1], plateau


def relax(t, plateau, start, tau):
    return plateau + (start - plateau) * np.exp(-t / tau)


def fit_tau(curve: np.ndarray, start: float | None) -> float:
    t = np.arange(1, len(curve) + 1, dtype=float)
    y = curve
    if start is not None:
        t, y = np.concatenate([[0.0], t]), np.concatenate([[start], curve])
    p0 = (np.mean(curve[len(curve) // 2 :]), y[0], 3.0)
    try:
        (_, _, tau), _ = curve_fit(relax, t, y, p0=p0, maxfev=20000,
                                   bounds=([-np.inf, -np.inf, 0.05], [np.inf, np.inf, 500]))
    except RuntimeError:
        return np.nan
    return float(tau)


def late_change(v: np.ndarray, rng) -> tuple[float, float]:
    """Écart moyen (dernier quart − troisième quart) et p bilatéral par inversion des
    signes ; une valeur par population."""
    y = v.shape[1]
    d = np.nanmean(v[:, 3 * y // 4 :], axis=1) - np.nanmean(v[:, y // 2 : 3 * y // 4], axis=1)
    d = d[~np.isnan(d)]
    signs = rng.choice([-1.0, 1.0], size=(SIGNS, len(d)))
    null = np.abs((signs * d).mean(axis=1))
    return float(d.mean()), float((1 + (null >= abs(d.mean())).sum()) / (SIGNS + 1))


def lag1(v: np.ndarray) -> float:
    """Autocorrélation moyenne d'une année à la suivante, seconde moitié, par population."""
    half = v[:, v.shape[1] // 2 :]
    r = [np.corrcoef(h[:-1], h[1:])[0, 1] for h in half if np.nanstd(h) > 0]
    return float(np.nanmean(r))


def main() -> None:
    rng = np.random.default_rng(20261220)
    for label, (suffix, n) in RUNS.items():
        data, start_law = load(suffix), law(n)
        print(f"\n=== {label} === loi au temps 0 : "
              + ", ".join(f"{m} {100 * v:.1f}" for m, v in start_law.items()))
        for regime in REGIMES:
            arr = data[regime]
            alive = arr["effectif_hiver"][:, -1] > 0
            gen = np.concatenate([[0.0], np.nanmean(arr["generation"][alive], axis=0)])
            years = len(gen) - 1
            print(f"  -- {regime} : {alive.sum()} populations vivantes à la fin ; "
                  f"{gen[-1]:.0f} générations en {years} ans ({gen[-1] / years:.1f} par an)")
            for m in GENOTYPE + OUTCOME:
                v = arr[m][alive]
                if np.isnan(v).all():
                    continue
                start = start_law[m] if m in GENOTYPE else None
                curve = np.nanmean(v, axis=0)
                t50, t90, plateau = passage(curve, start)
                boot = np.array([passage(np.nanmean(v[rng.integers(0, len(v), len(v))], axis=0),
                                         start)[:2] for _ in range(BOOT)])  # fmt: skip
                ci = np.nanpercentile(boot, [2.5, 97.5], axis=0)
                gap = plateau - (start if start is not None else curve[0])
                d, p = late_change(v, rng)
                print(f"     {m:15} départ {100 * (start if start is not None else curve[0]):6.1f}"
                      f" plateau {100 * plateau:6.1f} | T50 {t50:3.0f} ans [{ci[0, 0]:.0f}–"
                      f"{ci[1, 0]:.0f}] ({np.interp(t50, np.arange(years + 1), gen):4.0f} gén.)"
                      f"  T90 {t90:3.0f} ans [{ci[0, 1]:.0f}–{ci[1, 1]:.0f}] "
                      f"({np.interp(t90, np.arange(years + 1), gen):4.0f} gén.) | "
                      f"dernier − 3e quart {100 * d:+5.1f} pts (p = {p:.3f}) | "
                      f"τ {fit_tau(curve, start):5.1f} | autocorr. {lag1(v):.2f}"
                      + ("   (écart départ–plateau faible)" if abs(gap) < 0.05 else ""))


if __name__ == "__main__":
    main()
