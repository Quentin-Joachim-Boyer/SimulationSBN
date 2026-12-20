"""Signal d'hiver : un second nœud de perception h, impulsion au premier pas de chaque hiver
(journal 2026-12-20_signal-hiver, ``SIMULATION.md`` section 23)."""

from dataclasses import replace

import numpy as np
import pytest

from simsbn.monde import Corps, Monde, Vie, step_brains_perception

MOTEURS = ("ingérer", "avancer", "droite", "gauche")


def corps(signal=True):
    return Corps(MOTEURS, ticks=3, capteur_interne=True, forcage=1, perception_arcs=True,
                 signal_hiver=signal)  # fmt: skip


def monde(**kw):
    base = dict(summer=20, winter=5, hiver_vide=True, inflow=0.0, divide_at=1000)
    return Monde(**(base | kw))


def test_layout_and_options():
    c = corps()
    assert c.arch.n_in == 2 and c.arch.d == 2 + 3 + 4
    with pytest.raises(ValueError):
        Corps(MOTEURS, ticks=3, capteur_interne=True, forcage=1, signal_hiver=True)
    pop = c.random(np.random.default_rng(0), 50, 2)
    assert np.isin(pop[:, :2, 2:5], (-7, 0, 7)).all()
    assert (pop[:, :2, :2] == 0).all() and (pop[:, :2, 5:] == 0).all()
    m = c.perception_mask()
    assert m[:2, 2:5].all() and m.sum() == 6


def test_cue_only_at_winter_start():
    c = corps()
    rng = np.random.default_rng(1)
    v = Vie(c.random(rng, 10, 2), monde(), rng, 1 / 96, 2, c, par_poids=True)
    starts = []
    for _ in range(80):
        before = v.counts["cues"]
        t = v.t
        v.step()
        if v.counts["cues"] > before:
            starts.append(t)
    assert starts == [20, 45, 70]  # été 20, hiver 5


def test_cue_drives_brain_like_stimulus():
    pop = np.zeros((1, 9, 9), dtype=np.int64)
    pop[0, 1, 2] = 7  # h → c1 : +E
    pop[0, 0, 3] = -7  # e → c2 : −E
    brain = np.array([[0, 1, 0]])
    out = step_brains_perception(pop, np.array([0]), brain, np.array([1]))
    assert out.tolist() == [[1, 0, 0]]  # c1 allumé par h, c2 sans entrée s'éteint
    out = step_brains_perception(pop, np.array([1]), np.array([[0, 1, 0]]), np.array([0]))
    assert out.tolist() == [[0, 0, 0]]


def test_calendar_from_another_world():
    c = corps()
    rng = np.random.default_rng(2)
    flat = replace(monde(), summer=None, hiver_vide=False)
    v = Vie(c.random(rng, 10, 2), flat, rng, 1 / 96, 2, c, par_poids=True)
    for _ in range(30):
        v.step()
    assert v.counts["cues"] == 0  # sans saisons, pas de signal
    v2 = Vie(c.random(rng, 10, 2), flat, rng, 1 / 96, 2, c, par_poids=True)
    v2.cue_world = monde()
    for _ in range(30):
        v2.step()
    assert v2.counts["cues"] == 1  # le calendrier d'un monde à saisons


def test_arcs_mutate_within_values():
    c = corps()
    rng = np.random.default_rng(3)
    easy = Monde(inflow=800.0, divide_at=40)
    v = Vie(c.random(rng, 300, 2), easy, rng, 0.3, 2, c, par_poids=True)
    for _ in range(200):
        v.step()
    assert len(v) > 0 and v.mutations.max() > 0
    assert np.isin(v.population[:, :2, 2:5], (-7, 0, 7)).all()
    assert (v.population[:, :2, :2] == 0).all() and (v.population[:, :2, 5:] == 0).all()


def test_cue_at_spring():
    c = Corps(MOTEURS, ticks=3, capteur_interne=True, forcage=1, perception_arcs=True,
              signal_hiver=True, moment_signal="printemps")  # fmt: skip
    rng = np.random.default_rng(1)
    v = Vie(c.random(rng, 10, 2), monde(), rng, 1 / 96, 2, c, par_poids=True)
    starts = []
    for _ in range(80):
        before = v.counts["cues"]
        t = v.t
        v.step()
        if v.counts["cues"] > before:
            starts.append(t)
    assert starts == [25, 50, 75]  # été 20, hiver 5 : premier pas de chaque été, sauf le premier
    with pytest.raises(ValueError):
        Corps(MOTEURS, ticks=3, capteur_interne=True, forcage=1, perception_arcs=True,
              signal_hiver=True, moment_signal="automne")  # fmt: skip


def test_sister_record_changes_nothing():
    """Le relevé des sœurs ne change pas le déroulement, et il est cohérent."""
    c = corps()
    finals = []
    for record in (False, True):
        rng = np.random.default_rng(5)
        v = Vie(c.random(rng, 200, 2), Monde(inflow=800.0, divide_at=40), rng, 0.2, 2, c,
                par_poids=True)  # fmt: skip
        v.record_sisters = record
        for _ in range(150):
            v.step()
        finals.append((v.population.copy(), v.energy.copy(), v.ident.copy()))
    assert all(np.array_equal(a, b) for a, b in zip(*finals, strict=True))
    births = v.sister_births
    assert births
    ended = {int(i) for ids, _, _ in v.sister_ends for i in ids}
    for daughters, sisters, parents, _t, diff, _g in births:
        assert len(daughters) == len(sisters) == len(parents) == len(diff)
        assert {int(p) for p in parents} <= ended  # le parent finit par sa division
        assert set(sisters.tolist()) == set(daughters.tolist())
    hits = np.concatenate([b[4].sum(axis=(1, 2)) for b in births])
    assert hits.max() > 0
    allowed = c.arch.mask()
    assert all(not (b[4] & ~allowed).any() for b in births)  # seuls les poids qui évoluent
    alive = set(v.ident.tolist())
    born = {int(i) for b in births for i in b[0]}
    assert alive - born <= set(range(200))  # né d'une division relevée, ou là au départ
