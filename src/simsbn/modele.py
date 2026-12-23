"""Le modèle courant (journal 2026-12-23_allegement ; SIMULATION.md).

Un monde en grille torique où la nourriture arrive l'été et disparaît l'hiver ; des agents
dont le cerveau est un SBN de ``n`` nœuds. À chaque pas du milieu, un pas d'agent :

- deux perceptions, e et h, sont des nœuds que le cerveau allume ou éteint (un nœud de
  perception s'allume si la somme de ce que le cerveau lui envoie est strictement positive) ;
  allumée, une perception pèse sur le cerveau par ses arcs, poids × mesure ; éteinte, elle ne
  pèse rien. e mesure la variation d'énergie du pas, rapportée au plus que le monde donne en un
  pas (signée : négative quand l'énergie baisse) ; h mesure la saison (1 l'hiver, 0 l'été) ;
- quatre moteurs, ingérer, avancer, tourner à droite, tourner à gauche, lisent le cerveau
  d'avant la mise à jour : l'action décidée à un pas se fait au pas suivant ;
- ingérer prend toute la nourriture de la case, partagée à parts égales entre ceux qui y
  mangent au même pas ;
- un pas coûte le métabolisme, plus chaque moteur allumé, plus chaque nœud du cerveau ou de
  perception allumé, plus ses connexions qui servent (|w| de chaque arc qui part d'un nœud
  allumé, fois ``Monde.connexion``) ; un agent meurt à 0 et se divise au seuil ; à la
  division, les deux copies mutent, chaque poids avec la probabilité ``TAUX``.

Chaque agent porte aussi un **génotype fantôme** : copié et muté comme le sien, jamais lu. Il a
la généalogie de la population sans être sélectionné : c'est le modèle nul des mesures qui
portent sur un génotype.

Convention des génotypes (celle de :mod:`simsbn.core`) : ``W[i, j]`` est le poids de l'arc
``i -> j`` ; lignes et colonnes dans l'ordre e, h, cerveau (n nœuds), moteurs (4).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from simsbn.evolution import mutate_weights

PERCEPTIONS = ("e", "h")
MOTEURS = ("ingérer", "avancer", "droite", "gauche")
K, M = len(PERCEPTIONS), len(MOTEURS)
INGERER, AVANCER, DROITE, GAUCHE = range(M)
BORNE = 2  # poids dans [−BORNE, BORNE]
TAUX = 1 / 96  # mutation par poids, pour chacune des deux copies, à chaque division
CAPS = np.array([[-1, 0], [0, 1], [1, 0], [0, -1]])  # nord, est, sud, ouest (sens horaire)


@dataclass(frozen=True)
class Monde:
    """Règles du monde. Énergies décimales ; une unité de nourriture vaut ``gain``.

    Le calendrier (``ete`` pas d'été puis un hiver, l'année commençant par l'été) règle
    toujours la mesure h ; avec ``saisons=False``, la nourriture arrive aussi l'hiver : h ne
    dit alors rien d'utile (modèle nul de la saison). Les hivers sont progressifs : celui de
    l'année k dure min(``hiver``, ``hiver_depart`` + ``rampe`` × k) pas (``rampe=0`` : toujours
    ``hiver``), pour que des génotypes au hasard passent les premiers hivers (résultat 60).
    L'été dure juste le temps que la population retrouve son plateau (journal
    2026-12-23_rampe-ete).
    """

    hauteur: int = 32
    largeur: int = 32
    apport: float = 800.0  # unités par pas d'été sur tout le monde (Poisson, au hasard des cases)
    plafond: int = 5  # nourriture maximale d'une case
    gain: float = 4.0
    metabolisme: float = 1.0  # coût de base d'un pas
    moteur: float = 1.0  # coût de chaque moteur allumé
    noeud: float = 0.1  # coût de chaque nœud du cerveau ou de perception allumé
    # coût fonctionnel des connexions (Quentin, 23 décembre ; journal 2026-12-23_cout-connexions) :
    # par unité de |w| de chaque arc qui part d'un nœud allumé (cerveau ou perception)
    connexion: float = 0.0
    division: float = 100.0  # seuil de division (énergie de départ : la moitié)
    ete: int = 60
    hiver: int = 30
    rampe: int = 1
    hiver_depart: int = 10
    saisons: bool = True

    def __post_init__(self):
        rampe_ok = not self.rampe or 1 <= self.hiver_depart <= self.hiver
        if self.rampe < 0 or self.ete < 1 or not rampe_ok:
            raise ValueError("rampe ≥ 0 ; été d'au moins un pas ; 1 ≤ hiver_depart ≤ hiver")

    @property
    def cases(self) -> int:
        return self.hauteur * self.largeur

    @property
    def annee(self) -> int:
        """Durée d'une année une fois la rampe finie."""
        return self.ete + self.hiver

    def duree_hiver(self, k: int) -> int:
        """Durée de l'hiver de l'année ``k`` (k = 0 : la première)."""
        return min(self.hiver, self.hiver_depart + self.rampe * k) if self.rampe else self.hiver

    def debut_annee(self, k: int) -> int:
        """Premier pas de l'année ``k``."""
        return sum(self.ete + self.duree_hiver(j) for j in range(k))

    def instant(self, t: int) -> tuple[int, int]:
        """(année, pas dans l'année) du pas ``t``."""
        k, debut = 0, 0
        while self.rampe and self.duree_hiver(k) < self.hiver:  # années de la rampe
            longueur = self.ete + self.duree_hiver(k)
            if t < debut + longueur:
                return k, t - debut
            debut, k = debut + longueur, k + 1
        return k + (t - debut) // self.annee, (t - debut) % self.annee

    @property
    def plein(self) -> float:
        """Le plus que le monde donne en un pas : une case pleine, mangée seul."""
        return self.gain * self.plafond

    def est_ete(self, t: int) -> bool:
        return self.instant(t)[1] < self.ete


@dataclass(frozen=True)
class Corps:
    """Le corps d'un agent : ``cerveau`` nœuds ; ``e_signee`` : e mesure la variation
    d'énergie (sinon 1 si l'énergie a monté, 0 sinon) ; ``reflexes`` : des arcs perception →
    moteur, pondérés par la mesure comme les arcs perception → cerveau (journal
    2026-12-23_reflexes : à l'essai)."""

    cerveau: int = 3
    e_signee: bool = True
    reflexes: bool = False

    @property
    def d(self) -> int:
        return K + self.cerveau + M

    def blocs(self, genome: np.ndarray):
        """Poids cerveau → cerveau, perception → cerveau, cerveau → perception, cerveau →
        moteurs, perception → moteurs (nuls sans réflexes), pour des génotypes ``(N, d, d)``."""
        c, m = slice(K, K + self.cerveau), slice(K + self.cerveau, None)
        g = genome
        return g[:, c, c], g[:, :K, c], g[:, c, :K], g[:, c, m], g[:, :K, m]

    def masque(self) -> np.ndarray:
        """Poids qui existent et évoluent ; aucun arc perception → perception, aucun arc vers
        une perception sinon du cerveau, rien ne sort des moteurs ; perception → moteur avec les
        réflexes seulement."""
        m = np.zeros((self.d, self.d), dtype=bool)
        c = slice(K, K + self.cerveau)
        m[:K, c] = m[c, :K] = m[c, c] = True
        m[c, K + self.cerveau :] = True
        m[:K, K + self.cerveau :] = self.reflexes
        return m

    def aleatoire(self, rng: np.random.Generator, n: int) -> np.ndarray:
        """``n`` génotypes aux poids uniformes dans [−BORNE, BORNE]."""
        genome = np.zeros((n, self.d, self.d), dtype=np.int64)
        m = self.masque()
        genome[:, m] = rng.integers(-BORNE, BORNE + 1, size=(n, int(m.sum())))
        return genome


def mise_a_jour(corps: Corps, genome, cerveau, perception, mesures):
    """Un pas d'agent : renvoie (perception, cerveau, moteurs) suivants. ``mesures`` ``(N, 2)``
    : m_e et m_h ; une perception éteinte ne pèse rien. Les moteurs lisent le cerveau d'avant
    la mise à jour (et, avec les réflexes, les perceptions du pas, poids × mesure)."""
    w_bb, w_pb, w_bp, w_bm, w_pm = corps.blocs(genome)
    entrees = perception * mesures
    somme = np.einsum("ni,nij->nj", cerveau, w_bb) + np.einsum("ni,nij->nj", entrees, w_pb)
    nouvelle_perception = (np.einsum("ni,nij->nj", cerveau, w_bp) > 0).astype(np.int64)
    pousse = np.einsum("ni,nij->nj", cerveau, w_bm)
    if corps.reflexes:
        pousse = pousse + np.einsum("ni,nij->nj", entrees, w_pm)
    moteurs = (pousse > 0).astype(np.int64)
    return nouvelle_perception, (somme > 0).astype(np.int64), moteurs


def cout_du_pas(monde: Monde, corps: Corps, genome, cerveau, perception, moteurs) -> np.ndarray:
    """Coût d'un pas pour chaque agent, sur l'état pendant le pas (celui d'avant la mise à
    jour) et les moteurs qui agissent."""
    cout = (monde.metabolisme + monde.moteur * moteurs.sum(axis=1)
            + monde.noeud * (cerveau.sum(axis=1) + perception.sum(axis=1)))  # fmt: skip
    if monde.connexion:  # |w| des arcs qui partent de chaque nœud, comptés s'il est allumé
        sortants = np.abs(genome).sum(axis=2)
        servis = (perception * sortants[:, :K]).sum(axis=1)
        servis = servis + (cerveau * sortants[:, K : K + corps.cerveau]).sum(axis=1)
        cout = cout + monde.connexion * servis
    return cout


def mesure_e(corps: Corps, monde: Monde, variation: np.ndarray) -> np.ndarray:
    """m_e pour une variation d'énergie du pas."""
    if corps.e_signee:
        return np.clip(variation / monde.plein, -1.0, 1.0)
    return (variation > 0).astype(float)


# Tableaux par agent, filtrés aux morts et copiés aux divisions (dans cet ordre).
PAR_AGENT = ("genome", "fantome", "cerveau", "perception", "moteurs", "energie", "case", "cap",
             "ident", "lignee", "generation", "mutations", "naissance", "mesure", "va_bien",
             "servi", "moteurs_hiver", "pas_hiver")  # fmt: skip


class Vie:
    """Une population dans un monde ; :meth:`step` avance d'un pas.

    Par agent : ``genome`` et ``fantome`` ``(N, d, d)``, ``cerveau`` ``(N, n)``,
    ``perception`` ``(N, 2)``, ``moteurs`` ``(N, 4)`` (l'action du pas suivant), ``energie``,
    ``case`` (ligne × largeur + colonne), ``cap`` (indice dans ``CAPS``), ``ident`` (numéro
    unique ; à une division, les deux filles reçoivent un nouveau numéro), ``lignee`` (ancêtre de
    départ), ``generation``, ``mutations`` (portées par la lignée), ``naissance`` (pas),
    ``mesure`` (m_e du dernier pas), ``va_bien`` (l'énergie a monté), ``servi`` (a mangé
    quelque chose), ``moteurs_hiver`` et ``pas_hiver`` (moteurs allumés et pas comptés depuis
    le 3e pas de l'hiver en cours). ``nourriture`` : une valeur par case.
    """

    def __init__(self, genome, monde: Monde, corps: Corps, rng: np.random.Generator,
                 taux: float = TAUX):  # fmt: skip
        self.monde, self.corps, self.rng, self.taux = monde, corps, rng, taux
        self.genome = np.array(genome, dtype=np.int64)
        n = len(self.genome)
        if self.genome.shape[1:] != (corps.d, corps.d):
            raise ValueError(f"génotypes de forme {self.genome.shape[1:]}, attendu {corps.d}")
        if (self.genome[:, ~corps.masque()] != 0).any() or np.abs(self.genome).max() > BORNE:
            raise ValueError("poids hors du masque ou de la borne")
        self.fantome = self.genome.copy()  # même départ ; ensuite, jamais sélectionné
        self.cerveau = rng.integers(0, 2, size=(n, corps.cerveau))
        self.perception = rng.integers(0, 2, size=(n, K))
        self.moteurs = rng.integers(0, 2, size=(n, M))
        self.energie = np.full(n, monde.division / 2)
        self.case = rng.integers(0, monde.cases, size=n)
        self.cap = rng.integers(0, len(CAPS), size=n)
        self.ident, self.lignee = np.arange(n), np.arange(n)
        self.prochain = n
        self.generation = np.zeros(n, dtype=np.int64)
        self.mutations = np.zeros(n, dtype=np.int64)
        self.naissance = np.zeros(n, dtype=np.int64)
        self.mesure = np.zeros(n)
        self.va_bien = np.zeros(n, dtype=bool)
        self.servi = np.zeros(n, dtype=bool)
        self.moteurs_hiver = np.zeros(n)
        self.pas_hiver = np.zeros(n, dtype=np.int64)
        self.nourriture = np.full(monde.cases, monde.plafond, dtype=np.int64)
        self.t = 0
        # au dernier pas : agents nés (les deux filles) et leur parent, agents finis
        self.nes = self.parents_nes = self.finis = np.zeros(0, dtype=np.int64)
        self.fins_division = np.zeros(0, dtype=bool)
        self.fins_ages = np.zeros(0, dtype=np.int64)
        self._remise_a_zero()

    def __len__(self) -> int:
        return len(self.genome)

    def _remise_a_zero(self) -> None:
        names = ("agents", "mange", "avance", "tourne", "ecoute_e", "ecoute_h", "noeuds")
        self.comptes = {name: np.zeros(2) for name in names}  # 0 : hiver, 1 : été

    def stats(self) -> dict[str, float]:
        """Parts par saison depuis le dernier appel (par pas-agent), puis remise à zéro."""
        c, out = self.comptes, {}
        for name in ("mange", "avance", "tourne", "ecoute_e", "ecoute_h", "noeuds"):
            for s, saison in enumerate(("hiver", "ete")):
                n = c["agents"][s]
                out[f"{name}_{saison}"] = float(c[name][s] / n) if n else np.nan
        self._remise_a_zero()
        return out

    def hibernants(self) -> float:
        """Part des agents comptés cet hiver qui ont gardé au plus 0,5 moteur allumé en moyenne
        (à appeler au dernier pas de l'hiver)."""
        compte = self.pas_hiver > 0
        if not compte.any():
            return np.nan
        return float(np.mean(self.moteurs_hiver[compte] / self.pas_hiver[compte] <= 0.5))

    def step(self) -> None:
        w, corps, rng = self.monde, self.corps, self.rng
        n = len(self)
        ete = w.est_ete(self.t)
        s = int(ete)
        act = self.moteurs.astype(bool)
        c = self.comptes
        c["agents"][s] += n
        c["mange"][s] += act[:, INGERER].sum()
        c["avance"][s] += act[:, AVANCER].sum()
        c["tourne"][s] += (act[:, DROITE] | act[:, GAUCHE]).sum()
        c["ecoute_e"][s] += self.perception[:, 0].sum()
        c["ecoute_h"][s] += self.perception[:, 1].sum()
        c["noeuds"][s] += self.cerveau.sum()
        if not ete:  # moteurs de l'hiver, à partir du 3e pas (latence de deux pas)
            rang = w.instant(self.t)[1] - w.ete
            if rang == 0:
                self.moteurs_hiver[:] = 0
                self.pas_hiver[:] = 0
            if rang >= 2:
                self.moteurs_hiver += act.sum(axis=1)
                self.pas_hiver += 1

        # 1. Le milieu : l'hiver vide les cases ; l'été (ou toute l'année sans saisons),
        #    l'apport arrive au hasard des cases, plafonné.
        if w.saisons and not ete:
            self.nourriture[:] = 0
        else:
            arrivees = rng.poisson(w.apport / w.cases, size=w.cases)
            self.nourriture = np.minimum(self.nourriture + arrivees, w.plafond)

        # 2. Déplacement : les virages (qui s'annulent ensemble), puis l'avance dans le cap.
        self.cap = (self.cap + act[:, DROITE] - act[:, GAUCHE]) % len(CAPS)
        delta = np.zeros((n, 2), dtype=np.int64)
        delta[act[:, AVANCER]] = CAPS[self.cap[act[:, AVANCER]]]
        ligne = (self.case // w.largeur + delta[:, 0]) % w.hauteur
        colonne = (self.case % w.largeur + delta[:, 1]) % w.largeur
        self.case = ligne * w.largeur + colonne

        # 3. Repas : toute la case, à parts égales entre ceux qui y mangent.
        gains = np.zeros(n)
        qui = np.flatnonzero(act[:, INGERER])
        if len(qui):
            ou = self.case[qui]
            gains[qui] = w.gain * self.nourriture[ou] / np.bincount(ou, minlength=w.cases)[ou]
            self.nourriture[ou] = 0

        # 4. Énergie et mesures, puis le cerveau (sur l'état pendant le pas).
        cout = cout_du_pas(w, corps, self.genome, self.cerveau, self.perception, act)
        variation = gains - cout
        self.energie = self.energie + variation
        self.va_bien, self.servi = variation > 0, gains > 0
        self.mesure = mesure_e(corps, w, variation)
        mesures = np.stack([self.mesure, np.full(n, 0.0 if ete else 1.0)], axis=1)
        self.perception, self.cerveau, self.moteurs = mise_a_jour(
            corps, self.genome, self.cerveau, self.perception, mesures
        )

        # 5. Morts, puis divisions sur la case du parent.
        fin = self.t + 1
        vivants = self.energie > 0
        self.finis = self.ident[~vivants]
        self.fins_ages = fin - self.naissance[~vivants]
        self.fins_division = np.zeros(len(self.finis), dtype=bool)
        for name in PAR_AGENT:
            setattr(self, name, getattr(self, name)[vivants])
        self.nes = self.parents_nes = np.zeros(0, dtype=np.int64)
        parents = np.flatnonzero(self.energie >= w.division)
        if len(parents):
            self._diviser(parents, fin)
        self.t += 1

    def _diviser(self, parents: np.ndarray, fin: int) -> None:
        """Fission : les deux copies (celle qui reste et l'enfant) reçoivent un nouveau numéro et
        mutent, chaque poids avec la probabilité ``taux`` ; le fantôme de même."""
        rng, masque = self.rng, self.corps.masque()
        self.energie[parents] /= 2
        origine = self.ident[parents].copy()
        self.finis = np.concatenate([self.finis, origine])
        self.fins_ages = np.concatenate([self.fins_ages, fin - self.naissance[parents]])
        self.fins_division = np.concatenate([self.fins_division, np.ones(len(parents), bool)])
        copies = {name: getattr(self, name)[parents].copy() for name in PAR_AGENT}
        for name in ("genome", "fantome"):
            reste = getattr(self, name)[parents]
            coups = mutate_weights(reste, rng, self.taux, BORNE, masque)
            getattr(self, name)[parents] = reste
            coups_enfant = mutate_weights(copies[name], rng, self.taux, BORNE, masque)
            if name == "genome":
                self.mutations[parents] += coups
                copies["mutations"] = copies["mutations"] + coups_enfant
        m = len(parents)
        nouveaux = self.prochain + np.arange(2 * m)
        self.prochain += 2 * m
        self.ident[parents] = nouveaux[:m]
        copies["ident"] = nouveaux[m:]
        self.generation[parents] += 1
        copies["generation"] = self.generation[parents].copy()
        self.naissance[parents] = fin
        copies["naissance"] = np.full(m, fin)
        copies["cap"] = rng.integers(0, len(CAPS), size=m)  # l'enfant prend un cap au hasard
        for name in PAR_AGENT:
            setattr(self, name, np.concatenate([getattr(self, name), copies[name]]))
        self.nes = nouveaux
        self.parents_nes = np.concatenate([origine, origine])
