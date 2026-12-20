"""Moteurs relatifs : avancer, tourner à droite, tourner à gauche (journal
2026-12-20_moteurs-relatifs, ``SIMULATION.md`` section 20)."""

import hashlib

import numpy as np
import pytest

from simsbn.monde import HEADINGS, Corps, Monde, Vie

RELATIFS = ("ingérer", "avancer", "droite", "gauche")
ABSOLUS = ("ingérer", "nord", "sud", "est", "ouest")
COMBOS = {  # moteurs allumés (avancer, droite, gauche) -> (cap après le pas, déplacement)
    (0, 0, 0): (0, (0, 0)),
    (1, 0, 0): (0, (-1, 0)),  # cap nord : une case vers le haut
    (0, 1, 0): (1, (0, 0)),  # un quart de tour à droite : est, sans bouger
    (0, 0, 1): (3, (0, 0)),  # à gauche : ouest
    (0, 1, 1): (0, (0, 0)),  # les deux virages s'annulent
    (1, 1, 0): (1, (0, 1)),  # tourner puis avancer : une case vers l'est
    (1, 0, 1): (3, (0, -1)),
    (1, 1, 1): (0, (-1, 0)),
}


def corps(motors=RELATIFS):
    return Corps(motors, ticks=3, capteur_interne=True, forcage=1, perception_arcs=True)


def vie(n, motors=RELATIFS, seed=0, **monde):
    c = corps(motors)
    rng = np.random.default_rng(seed)
    return Vie(c.random(rng, n, 2), Monde(**monde), rng, 1 / 96, 2, c, par_poids=True)


def test_options():
    assert corps().relatif and not corps(ABSOLUS).relatif
    with pytest.raises(ValueError):
        corps(("ingérer", "avancer", "nord"))
    with pytest.raises(ValueError):
        corps(("ingérer", "bouger", "droite"))
    assert corps().arch.n_out == 4 and corps().arch.d == 1 + 3 + 4


def test_turn_then_advance_and_cost():
    v = vie(len(COMBOS), inflow=0.0, divide_at=1000)
    combos = list(COMBOS)
    v.heading[:] = 0  # tous au nord
    v.motor[:] = 0
    v.motor[:, 1:] = np.array(combos)  # ingérer éteint : seuls les déplacements coûtent
    start, energy = v.cell.copy(), v.energy.copy()
    width = v.monde.width
    v.step()
    assert len(v) == len(combos)
    for k, combo in enumerate(combos):
        heading, (dr, dc) = COMBOS[combo]
        assert v.heading[k] == heading, combo
        row = (start[k] // width + dr) % v.monde.height
        col = (start[k] % width + dc) % width
        assert v.cell[k] == row * width + col, combo
        assert energy[k] - v.energy[k] == 1 + sum(combo), combo  # entretien + chaque moteur


def test_turns_go_round_and_counts():
    v = vie(30, inflow=0.0, divide_at=1000, seed=1)
    v.heading[:] = 2
    for _ in range(4):  # quatre virages à droite : retour au cap de départ
        v.motor[:] = 0
        v.motor[:, 2] = 1
        v.step()
    assert (v.heading == 2).all()
    st = v.stats()
    assert st["chiralite"] == 1.0
    assert st["tourner_0"] + st["tourner_1"] > 0
    v.motor[:] = 0
    v.motor[:, 3] = 1
    v.step()
    assert v.stats()["chiralite"] == -1.0


def test_straight_line_is_persistent():
    v = vie(20, inflow=0.0, divide_at=1000, seed=2)
    v.heading[:] = np.arange(20) % 4
    cells = [v.cell.copy()]
    for _ in range(3):
        v.motor[:] = 0
        v.motor[:, 1] = 1  # avancer seul
        v.step()
        cells.append(v.cell.copy())
    w = v.monde.width
    for k in range(20):
        steps = {(((b // w - a // w + 1) % v.monde.height) - 1, ((b % w - a % w + 1) % w) - 1)
                 for a, b in zip([c[k] for c in cells[:-1]], [c[k] for c in cells[1:]],
                                 strict=True)}  # fmt: skip
        assert steps == {tuple(HEADINGS[k % 4])}
    assert v.stats()["persistance"] == pytest.approx(1.0)


def test_birth_heading_and_alignment():
    v = vie(200, divide_at=60, seed=3)
    births = deaths = 0
    for _ in range(300):
        n = len(v)
        v.step()
        births += len(v.born_ident) // 2
        deaths += n + len(v.born_ident) // 2 - len(v)
        assert len(v.heading) == len(v)  # le cap suit les morts et les naissances
        assert ((v.heading >= 0) & (v.heading < 4)).all()
    assert births > 0 and deaths > 0


def test_parent_keeps_heading_child_drawn():
    v = vie(50, inflow=0.0, divide_at=100, seed=4)
    v.motor[:] = 0  # aucun virage pendant le pas
    v.energy[:10] = 200  # dix parents
    before = v.heading.copy()
    v.step()
    assert len(v) == 60
    assert np.array_equal(v.heading[:50], before)  # les parents gardent leur cap
    children = v.heading[50:]
    assert len(set(children.tolist())) > 1  # tirés au hasard, pas copiés du parent
    assert not np.array_equal(children, before[:10])


def test_absolute_motors_with_perception_unchanged():
    """Empreinte relevée avant l'ajout des moteurs relatifs (20 décembre, 11 h)."""
    c = Corps(ABSOLUS, ticks=3, capteur_interne=True, forcage=1, perception_arcs=True)
    monde = Monde(divide_at=100, inflow=800.0, summer=300, winter=25, hiver_vide=True,
                  hiver_rampe=1, hiver_depart=20)  # fmt: skip
    rng = np.random.default_rng([7, 2])
    v = Vie(c.random(rng, 200, 2), monde, rng, 1 / 96, 2, c, par_poids=True)
    h = hashlib.sha256()
    for _ in range(600):
        v.step()
        for a in (v.energy, v.brain, v.motor, v.cell):
            h.update(np.ascontiguousarray(a).tobytes())
    h.update(np.ascontiguousarray(v.population).tobytes())
    assert len(v) == 91
    assert h.hexdigest() == "1b5ea566f339c9fa25e5e6c433e5fa707b9b6fcbdb6fbec09037cbad50439e5f"


def test_relative_life_runs():
    monde = dict(divide_at=100, inflow=800.0, summer=300, winter=25, hiver_vide=True,
                 hiver_rampe=1, hiver_depart=20)  # fmt: skip
    v = vie(300, seed=5, **monde)
    for _ in range(400):
        v.step()
    assert len(v) > 0
    st = v.stats()
    assert 0 <= st["tourner_ete"] <= 1 and 0 <= st["bouger_ete"] <= 1
