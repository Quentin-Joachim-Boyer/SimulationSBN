"""Le modèle courant (src/simsbn/modele.py) et le protocole d'hibernation."""

from dataclasses import replace

import numpy as np
import pytest

from simsbn import hibernation as hb
from simsbn.modele import Corps, K, M, Monde, Vie, mesure_e, mise_a_jour

CORPS = Corps()
VIDE = Monde(apport=0.0, saisons=False)  # rien n'arrive : seuls les coûts jouent


def vie(monde=VIDE, corps=CORPS, n=50, seed=0, **kw):
    rng = np.random.default_rng(seed)
    return Vie(corps.aleatoire(rng, n), monde, corps, rng, **kw)


def test_masque_et_genomes():
    m = CORPS.masque()
    assert m.sum() == 2 * 3 + 3 * 2 + 3 * 3 + 3 * 4  # 33 poids
    g = CORPS.aleatoire(np.random.default_rng(1), 200)
    assert (g[:, ~m] == 0).all() and g.min() == -2 and g.max() == 2
    with pytest.raises(ValueError):
        Vie(g + 1, VIDE, CORPS, np.random.default_rng(0))


@pytest.mark.parametrize("reflexes", [False, True])
def test_regle_de_mise_a_jour(reflexes):
    """Contre un calcul nœud par nœud : seuil strict, perception ne lisant que le cerveau,
    perception éteinte sans poids, moteurs lus sur le cerveau d'avant (et, avec les réflexes,
    sur les perceptions du pas, poids × mesure)."""
    corps = replace(CORPS, reflexes=reflexes)
    assert corps.masque().sum() == 33 + 8 * reflexes
    rng = np.random.default_rng(2)
    g = corps.aleatoire(rng, 300)
    b, p = rng.integers(0, 2, (300, 3)), rng.integers(0, 2, (300, K))
    mes = np.stack([rng.uniform(-1, 1, 300), rng.integers(0, 2, 300)], axis=1)
    p2, b2, m2 = mise_a_jour(corps, g, b, p, mes)
    for a in range(300):
        x = np.concatenate([p[a] * mes[a], b[a]])  # ce qui pèse : perceptions × mesures, cerveau
        for j in range(3):
            assert b2[a, j] == (x @ g[a, : K + 3, K + j] > 0)
        for q in range(K):
            assert p2[a, q] == (b[a] @ g[a, K : K + 3, q] > 0)
        for j in range(M):
            assert m2[a, j] == (x @ g[a, : K + 3, K + 3 + j] > 0)  # sans réflexes : zéros


def test_couts_et_mesure_e():
    v = vie()
    v.nourriture[:] = 0
    e0, act = v.energie.copy(), v.moteurs.copy()
    allumes = v.cerveau.sum(1) + v.perception.sum(1)
    v.step()
    cout = 1.0 + act.sum(1) + 0.1 * allumes
    assert np.allclose(v.energie, e0 - cout)
    assert np.allclose(v.mesure, np.clip(-cout / 20.0, -1, 1)) and (v.mesure < 0).all()
    binaire = replace(CORPS, e_signee=False)
    assert (mesure_e(binaire, VIDE, np.array([-3.0, 0.0, 2.5])) == [0, 0, 1]).all()


def test_cout_des_connexions():
    """Coût fonctionnel : |w| de chaque arc qui part d'un nœud allumé (cerveau ou
    perception), vers n'importe quel nœud, fois ``connexion``."""
    v = vie(monde=replace(VIDE, connexion=0.01))
    v.nourriture[:] = 0
    e0, act, b, p, g = (v.energie.copy(), v.moteurs.copy(), v.cerveau.copy(), v.perception.copy(),
                        v.genome.copy())  # fmt: skip
    v.step()
    for a in range(len(e0)):
        allumes = [q for q in range(K) if p[a, q]] + [K + i for i in range(3) if b[a, i]]
        arcs = sum(abs(g[a, q, j]) for q in allumes for j in range(CORPS.d))
        cout = 1.0 + act[a].sum() + 0.1 * len(allumes) + 0.01 * arcs
        assert np.isclose(v.energie[a], e0[a] - cout)


def test_repas_partage_et_case_videe():
    v = vie(n=2)
    v.case[:] = 5
    v.cap[:] = 0
    v.moteurs[:] = [1, 0, 0, 0]  # manger sans bouger
    v.cerveau[:] = 0
    v.perception[:] = 0
    v.nourriture[5] = 5
    e0 = v.energie.copy()
    v.step()
    assert np.allclose(v.energie, e0 + 4.0 * 5 / 2 - 2.0) and v.nourriture[5] == 0
    assert v.servi.all()


def test_division_fantome_et_mutation():
    v = vie(monde=replace(VIDE, division=60.0), n=10, taux=1.0)  # tout poids mute
    v.nourriture[:] = 0
    v.energie[:3] = 200.0
    g0, f0, ident0 = v.genome[:3].copy(), v.fantome[:3].copy(), v.ident[:3].copy()
    apres = 200.0 - (1.0 + v.moteurs[:3].sum(1) + 0.1 * (v.cerveau[:3].sum(1)
                                                         + v.perception[:3].sum(1)))  # fmt: skip
    v.step()
    assert len(v) == 13
    nes = list(v.nes)
    assert len(nes) == 6 and set(v.parents_nes) == set(ident0)
    m = CORPS.masque()
    for a in range(len(v)):
        if v.ident[a] not in nes:
            continue
        k = list(ident0).index(v.parents_nes[nes.index(v.ident[a])])
        assert np.isclose(v.energie[a], apres[k] / 2)  # l'énergie partagée en deux
        assert v.generation[a] == 1 and v.mutations[a] == 33
        assert (v.genome[a][m] != g0[k][m]).all() and (v.fantome[a][m] != f0[k][m]).all()
        assert (v.genome[a][~m] == 0).all() and (v.fantome[a][~m] == 0).all()


def test_le_fantome_ne_change_rien():
    a, b = vie(monde=Monde(), seed=3), vie(monde=Monde(), seed=3)
    b.fantome = Corps().aleatoire(np.random.default_rng(9), len(b))
    for _ in range(400):
        a.step()
        b.step()
    assert np.array_equal(a.ident, b.ident) and np.array_equal(a.genome, b.genome)
    assert np.array_equal(a.energie, b.energie)


def test_saisons_hiver_vide_et_mesure_h():
    w = Monde(ete=5, hiver=3, rampe=0, apport=1e6)
    v = vie(monde=w, n=5)
    for t in range(8):
        v.step()
        assert (v.nourriture == 0).all() == (t >= 5)
    sans = vie(monde=replace(w, saisons=False), n=5)
    for _ in range(8):
        sans.step()
    assert (sans.nourriture == 5).sum() > 0  # la nourriture arrive aussi l'« hiver »


def test_calendrier_et_rampe():
    w = Monde(ete=60, hiver=30, rampe=5, hiver_depart=10)
    assert [w.duree_hiver(k) for k in range(6)] == [10, 15, 20, 25, 30, 30]
    assert [w.debut_annee(k) for k in range(4)] == [0, 70, 145, 225]
    assert w.instant(69) == (0, 69) and w.instant(70) == (1, 0) and w.instant(225) == (3, 0)
    assert w.instant(w.debut_annee(7) + 61) == (7, 61)
    ete = [w.est_ete(t) for t in range(w.debut_annee(6))]
    hivers = [sum(1 for t in range(w.debut_annee(k), w.debut_annee(k + 1)) if not ete[t])
              for k in range(5)]  # fmt: skip
    assert hivers == [10, 15, 20, 25, 30]
    fixe = Monde(ete=5, hiver=3, rampe=0)
    assert [fixe.est_ete(t) for t in range(9)] == [1, 1, 1, 1, 1, 0, 0, 0, 1]
    with pytest.raises(ValueError):
        Monde(hiver=5, hiver_depart=10)


def test_hibernants_dans_la_simulation():
    w = Monde(ete=5, hiver=6, rampe=0, apport=0.0)
    v = vie(monde=w, n=20)
    for _ in range(10):
        v.moteurs[:10] = 0  # la moitié n'agit pas l'hiver
        v.genome[:10, :, K + 3 :] = 0  # et ne rallume pas ses moteurs
        v.step()
    assert v.pas_hiver.max() == 3 and abs(v.hibernants() - 0.5) < 0.2


@pytest.mark.parametrize("signee,connexion,reflexes",
                         [(True, 0.0, False), (False, 0.0, False), (True, 0.03, True)])  # fmt: skip
def test_protocole_contre_la_simulation(signee, connexion, reflexes):
    """Le protocole redonne les moteurs de Vie : monde plein l'été, grande grille, ni mort ni
    division ; un agent qui a partagé une case (son repas, donc e, diffère) est écarté ensuite."""
    corps = replace(CORPS, e_signee=signee, reflexes=reflexes)
    w = Monde(hauteur=64, largeur=64, apport=1e6, ete=hb.ETE, hiver=15, rampe=0, division=1e9,
              connexion=connexion)  # fmt: skip
    rng = np.random.default_rng(4)
    v = Vie(corps.aleatoire(rng, 100), w, corps, rng)
    v.cerveau, v.perception, v.moteurs = hb.depart(corps, v.genome, v.cerveau)
    attendu = hb.simuler(corps, w, v.genome, v.cerveau, v.perception, v.moteurs,
                         hb.calendrier(w))  # fmt: skip
    seul = np.ones(len(v), dtype=bool)
    for t in range(len(attendu)):
        assert np.array_equal(v.moteurs[seul], attendu[t][seul]), t
        v.step()
        seul &= np.bincount(v.case, minlength=w.cases)[v.case] == 1
    assert seul.sum() >= 50


def test_une_population_eteinte_le_reste():
    """Une série reprise par tranches ne fait pas renaître une population éteinte (une ``Vie``
    vide est fausse pour ``bool``)."""
    import argparse
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments" / "modele"))
    import run

    args = argparse.Namespace(ete=5, hiver=3, rampe=0, noeud=0.1, e_binaire=False, graine=0,
                              connexion=0.0, reflexes=False)  # fmt: skip
    vie = run.naissance(args, "saisons", 0)
    vie.energie[:] = 0.5  # sans manger, tous meurent au premier pas
    vie.moteurs[:] = 0
    _, _, lignes, vie = run.tranche((args, "saisons", 0, 2, vie))
    assert len(vie) == 0 and lignes[-1][1] == 0
    _, _, lignes, vie = run.tranche((args, "saisons", 0, 2, vie))
    assert len(vie) == 0 and all(np.isnan(x[-1]) for x in lignes)
