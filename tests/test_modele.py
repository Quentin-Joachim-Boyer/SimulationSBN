"""Le modèle courant (src/simsbn/modele.py) : monde à énergie constante, agents."""

from dataclasses import replace

import numpy as np
import pytest

from simsbn.modele import AVANCER, INGERER, Corps, K, M, Monde, Vie, diffuser, mise_a_jour

CORPS = Corps()
# coûts de base (le coût des connexions et l'hiver ont leur test), rien ne diffuse
VIDE = Monde(saisons=False, connexion=0.0, diffusion=0.0)


def vie(monde=VIDE, corps=CORPS, n=50, seed=0, **kw):
    rng = np.random.default_rng(seed)
    return Vie(corps.aleatoire(rng, n), monde, corps, rng, **kw)


def test_masque_et_genomes():
    m = CORPS.masque()
    assert m.sum() == 2 * 3 + 3 * 2 + 3 * 3 + 3 * 4 + 2 * 4  # 41 poids, dont 8 réflexes
    g = CORPS.aleatoire(np.random.default_rng(1), 200)
    assert (g[:, ~m] == 0).all() and g.min() == -2 and g.max() == 2
    with pytest.raises(ValueError):
        Vie(g + 1, VIDE, CORPS, np.random.default_rng(0))


def test_regle_de_mise_a_jour():
    """Contre un calcul nœud par nœud : seuil strict, perception ne lisant que le cerveau,
    perception éteinte sans poids, moteurs lus sur le cerveau d'avant et sur les perceptions du
    pas (réflexes, poids × mesure)."""
    corps = CORPS
    assert corps.masque().sum() == 41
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
            assert m2[a, j] == (x @ g[a, : K + 3, K + 3 + j] > 0)


def test_couts_et_mesure_e():
    v = vie()
    v.nourriture[:] = 0
    e0, act = v.energie.copy(), v.moteurs.copy()
    allumes = v.cerveau.sum(1) + v.perception.sum(1)
    v.step()
    cout = 1.0 + act.sum(1) + 0.1 * allumes
    assert np.allclose(v.energie, e0 - cout)
    assert np.allclose(v.mesure, np.clip(-cout / 20.0, -1, 1)) and (v.mesure < 0).all()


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
    assert np.allclose(v.energie, e0 + 5 / 2 - 2.0)  # une unité de nourriture vaut 1
    assert np.isclose(v.nourriture[5], 4.0) and v.servi.all()  # la case vidée, puis les dépôts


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
        assert v.generation[a] == 1 and v.mutations[a] == 41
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


def test_hiver_multiplie_les_depenses():
    """Cerveau, perceptions et moteurs éteints : seul le métabolisme, 1 l'été, 2 l'hiver."""
    w = replace(VIDE, saisons=True, ete=5, hiver=3, hiver_cout=2.0)
    e0 = w.division / 2
    for monde, attendu in ((w, e0 - 5 - 3 * 2.0), (replace(w, saisons=False), e0 - 8)):
        v = vie(monde=monde, n=5)
        v.genome[:] = 0
        v.cerveau[:], v.perception[:], v.moteurs[:] = 0, 0, 0
        for _ in range(8):
            v.step()
        assert np.allclose(v.energie, attendu)


def test_diffusion():
    w = Monde(hauteur=4, largeur=5, diffusion=0.2)
    f = np.zeros(w.cases)
    f[0] = 10.0  # case (0, 0) : ses voisines, par le tore, sont (1, 0), (3, 0), (0, 1), (0, 4)
    g = diffuser(w, f).reshape(4, 5)
    assert np.isclose(g[0, 0], 8.0) and np.isclose(g.sum(), 10.0)
    assert all(np.isclose(g[i, j], 0.5) for i, j in ((1, 0), (3, 0), (0, 1), (0, 4)))


def test_depot_puis_diffusion_avant_le_repas():
    """Un sédentaire seul : sa dépense est déposée sur sa case et diffuse avant qu'il la
    reprenne au pas suivant."""
    e0 = Monde.division / 2
    w = Monde(diffusion=0.1, saisons=False, energie_totale=e0)  # rien sur les cases au départ
    v = vie(monde=w, n=1)
    v.genome[:] = 0
    v.genome[0, K, K] = v.genome[0, K, K + 3 + INGERER] = 1  # c1 s'entretient, commande ingérer
    v.cerveau[:] = [[1, 0, 0]]
    v.perception[:] = 0
    v.moteurs[:] = [[1, 0, 0, 0]]
    cout = 1 + 1 + 0.1 + 0.03 * 2
    v.step()
    assert np.isclose(v.energie[0], e0 - cout) and np.isclose(v.nourriture[v.case[0]], cout)
    v.step()
    assert np.isclose(v.energie[0], e0 - cout + 0.9 * cout - cout)
    assert np.isclose(v.energie_du_monde(), e0)


def test_bilan_d_energie_exact():
    """L'énergie des agents et des cases ne change pas, pas après pas, avec morts (qui déposent
    ce qu'il leur restait), divisions et hivers."""
    w = Monde(ete=20, hiver=10)
    v = vie(monde=w, n=300)
    v.energie[:30] = 0.5  # quelques agents meurent au premier pas
    total = v.energie_du_monde()
    morts = naissances = 0
    for _ in range(300):
        v.step()
        morts += len(v.finis) - len(v.nes) // 2
        naissances += len(v.nes) // 2
        assert np.isclose(v.energie_du_monde(), total, rtol=1e-12)
        assert (v.nourriture >= 0).all() and (v.energie > 0).all()
    assert morts > 30 and naissances > 0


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
        Monde(hiver=5, hiver_depart=10, rampe=1)


def test_hibernants_dans_la_simulation():
    w = replace(VIDE, saisons=True, ete=5, hiver=6, division=200.0)  # 100 au départ, nul ne meurt
    v = vie(monde=w, n=20)
    for _ in range(10):
        v.moteurs[:10] = 0  # la moitié n'agit pas l'hiver
        v.genome[:10, :, K + 3 :] = 0  # et ne rallume pas ses moteurs
        v.moteurs[10:] = 0
        v.moteurs[10:, AVANCER] = 1  # l'autre moitié avance à chaque pas (sans manger)
        v.step()
    assert v.pas_hiver.max() == 3 and v.hibernants() == 0.5


def test_une_population_eteinte_le_reste():
    """Une série reprise par tranches ne fait pas renaître une population éteinte (une ``Vie``
    vide est fausse pour ``bool``)."""
    import argparse
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments" / "modele"))
    import run

    args = argparse.Namespace(ete=5, hiver=3, rampe=0, noeud=0.1, graine=0,
                              connexion=Monde.connexion, energie=Monde.energie_totale,
                              diffusion=Monde.diffusion, hiver_cout=Monde.hiver_cout,
                              division=Monde.division, depart=30,
                              mutation=1.0)  # fmt: skip
    vie = run.naissance(args, "saisons", 0)
    vie.energie[:] = 0.5  # sans manger, tous meurent au premier pas
    vie.moteurs[:] = 0
    _, _, lignes, vie = run.tranche((args, "saisons", 0, 2, vie))
    assert len(vie) == 0 and lignes[-1][1] == 0
    _, _, lignes, vie = run.tranche((args, "saisons", 0, 2, vie))
    assert len(vie) == 0 and all(np.isnan(x[-1]) for x in lignes)
