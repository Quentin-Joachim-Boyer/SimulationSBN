"""Monde en grille : une ressource, un déchet toxique, des agents qui se déplacent.

Chaque case d'une grille torique porte un stock de nourriture et un stock de déchet.
Un agent est un capteur et un cerveau SBN de trois nœuds (``ARCH``, le même génotype
que dans :mod:`simsbn.milieu`) :

- nœud ``EAT`` du cerveau : « ingérer » ; nœud ``MOVE`` : « se déplacer » ; le
  troisième est caché ;
- le capteur « bien-être » vaut 1 si l'énergie de l'agent a augmenté au pas précédent.

Ingérer, c'est absorber le milieu de sa case : une unité de nourriture s'il en reste,
et le déchet présent, qui empoisonne. Chaque unité ingérée laisse une unité de déchet.
Les agents ne s'influencent donc qu'à travers les cases qu'ils vident et polluent.

Une grille 1 × 1 est un milieu bien mélangé : :meth:`Monde.melange` la construit avec
les mêmes totaux. Protocole : ``journal/2026-11-14_monde-dechet.md``.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from simsbn.agents import Architecture
from simsbn.evolution import mutate, mutate_choices, mutate_weights
from simsbn.milieu import ARCH, step_brains

EAT, MOVE = 0, 1  # nœuds d'action, parmi les trois nœuds du cerveau
STEPS = np.array([[-1, 0], [1, 0], [0, -1], [0, 1]])  # déplacements (ligne, colonne)
DIRECTIONS = {"nord": (-1, 0), "sud": (1, 0), "ouest": (0, -1), "est": (0, 1)}
# Moteurs relatifs (Quentin, 20 décembre) : un cap dans le corps, « droite » et « gauche »
# le tournent d'un quart de tour, « avancer » déplace d'une case dans le cap.
RELATIVE = ("avancer", "droite", "gauche")
HEADINGS = np.array([[-1, 0], [0, 1], [1, 0], [0, -1]])  # nord, est, sud, ouest (sens horaire)
ROLES = ("ingérer", "bouger", *DIRECTIONS, *RELATIVE)  # « bouger » : une case voisine au hasard


@dataclass(frozen=True)
class Corps:
    """Comment les actions d'un agent se lisent sur son réseau.

    Sans moteur (le défaut), elles se lisent directement sur les nœuds ``EAT`` et
    ``MOVE`` du cerveau. Sinon chaque moteur est un nœud lecteur, rangé après le cerveau
    dans la matrice : il lit le cerveau seul, et rien ne revient de lui.

    - ``delay=True`` : le moteur est un nœud SBN ordinaire, mis à jour en même temps que
      le cerveau ; il a donc un pas de retard sur lui, et l'agent réagit en deux pas ;
    - ``delay=False`` : le moteur suit le cerveau du pas même.

    Les effets des moteurs de déplacement s'additionnent : nord et sud s'annulent, nord
    et est donnent une diagonale. Chaque moteur allumé coûte.

    ``ticks`` est le nombre de pas d'agent par pas du milieu : le capteur est tenu
    pendant ces pas, le cerveau et les moteurs se mettent à jour ``ticks`` fois, et
    l'action est lue à la fin. Avec ``ticks=1``, rien ne change. Ces pas ne coûtent
    rien de plus : le coût d'un rythme rapide est une question laissée ouverte.

    ``capteur_interne=True`` (décision du 19 décembre, ``SIMULATION.md`` section 15) : le
    capteur est le premier des trois nœuds du cerveau. Le stimulus extérieur y entre avec
    un poids supérieur à tout ce que le cerveau peut lui ajouter : présent, il allume le
    capteur ; absent, le capteur est un nœud ordinaire, que le cerveau peut allumer. Les
    moteurs lisent les trois nœuds, capteur compris. Il n'y a plus de nœud d'entrée.

    Trois types de nœuds (19 décembre, après-midi, ``SIMULATION.md`` section 15) : le nœud
    de perception e, écrit par le monde, relié au cerveau par un seul arc e → s de poids
    fixe ``E`` (aucun arc n'entre dans e) ; le cerveau (s, c1, c2) ; les moteurs.
    ``forcage`` est le nombre de pas internes, parmi les ``ticks``, pendant lesquels le
    monde tient e allumé quand le stimulus est présent : ``None`` (tous, la règle d'origine,
    un contrôle) ou 1 (une impulsion, comme un récepteur phasique).

    ``cerveau`` (19 décembre, nuit) : nombre de nœuds du cerveau avec le capteur interne
    (s, c1, …), 3 dans la version de référence. Le poids du stimulus est ``cerveau × B + 1``,
    toujours plus que tout ce que le cerveau peut ajouter au capteur.

    ``perception_arcs`` (Quentin, 20 décembre, ``SIMULATION.md`` section 19) : le nœud de
    perception e devient le nœud d'entrée 0 de la matrice, avec un arc vers **chaque** nœud
    du cerveau, de poids −E, 0 ou +E (E = cerveau × B + 1, dominant) ; ces arcs évoluent et
    mutent comme les autres poids, parmi ces trois valeurs. Stimulus présent, un arc +E
    allume son nœud, un arc −E l'éteint, un arc nul le laisse suivre le cerveau. Aucun nœud
    du cerveau n'est plus « le capteur ». La règle de l'arc unique e → s, fixe, en est le cas
    (+E, 0, 0). Le cerveau et les moteurs gardent leur place relative (lignes et colonnes 1
    et suivantes).

    Moteurs relatifs (Quentin, 20 décembre, ``SIMULATION.md`` section 20) : ``avancer``,
    ``droite``, ``gauche``, à la place des directions absolues (on ne mélange pas les deux).
    L'agent a un cap (nord, est, sud ou ouest), tiré au hasard à sa naissance ; à chaque pas,
    les virages tournent d'abord le cap d'un quart de tour (droite et gauche ensemble
    s'annulent), puis « avancer » déplace d'une case dans le cap. Chaque moteur allumé coûte.
    """

    motors: tuple[str, ...] = ()
    delay: bool = True
    ticks: int = 1
    capteur_interne: bool = False
    forcage: int | None = None
    cerveau: int = ARCH.n_brain
    perception_arcs: bool = False
    # Signal d'hiver (Quentin, 20 décembre, ``SIMULATION.md`` section 23) : un second nœud de
    # perception h, hors du cerveau, reçoit une impulsion au premier pas de chaque hiver ; ses
    # arcs h → cerveau valent −E, 0 ou +E et évoluent, comme ceux de e. Exige les arcs de
    # perception ; h est l'entrée 1, le cerveau commence à la ligne 2.
    signal_hiver: bool = False
    # Moment du signal (Quentin, 20 décembre, 19 h 39) : « hiver », premier pas de l'hiver ;
    # « printemps », premier pas de l'été (le début de l'hiver n'est alors pas annoncé) ;
    # « continu » (23 décembre) : 1 à chaque pas d'hiver, une mesure de la saison.
    moment_signal: str = "hiver"
    # Perceptions commandées par le cerveau (Quentin, 23 décembre ; journal
    # 2026-12-23_perception-commandee) : chaque nœud de perception s'allume selon ce que le
    # cerveau lui envoie (il ne lit que le cerveau) ; ses arcs vers le cerveau sont pondérés
    # par la mesure du milieu (w·x_p·m_p) ; tous les arcs dans [−B, B], aucun poids dominant.
    perception_commandee: bool = False
    # Mesure e graduée et signée (Quentin, 23 décembre ; journal 2026-12-23_e-gradue) : avec
    # les perceptions commandées, m_e = (variation d'énergie du pas) / (gain × cap de
    # nourriture d'une case, le plus que le monde donne en un pas), bornée à [−1, 1], au lieu
    # de 1 si l'énergie a monté et 0 sinon. Une baisse donne une mesure négative.
    e_gradue: bool = False

    def __post_init__(self):
        if self.ticks < 1:
            raise ValueError(f"ticks doit valoir au moins 1, pas {self.ticks}")
        if self.forcage is not None and not (
            self.capteur_interne and 1 <= self.forcage <= self.ticks
        ):
            raise ValueError("forcage : capteur interne, et entre 1 et ticks pas internes")
        if self.capteur_interne and not self.motors:
            raise ValueError("le capteur interne demande des moteurs pour porter les actions")
        if self.cerveau != ARCH.n_brain and not self.capteur_interne:
            raise ValueError("un cerveau d'une autre taille demande le capteur interne")
        if self.cerveau < 1:
            raise ValueError("le cerveau a au moins un nœud")
        if self.signal_hiver and not self.perception_arcs:
            raise ValueError("le signal d'hiver exige les arcs de perception")
        if self.perception_commandee and not self.perception_arcs:
            raise ValueError("les perceptions commandées exigent les arcs de perception")
        if self.e_gradue and not self.perception_commandee:
            raise ValueError("la mesure e graduée exige les perceptions commandées")
        if self.moment_signal not in ("hiver", "printemps", "continu"):
            raise ValueError(f"moment du signal inconnu : {self.moment_signal}")
        if self.perception_arcs and not self.capteur_interne:
            raise ValueError("les arcs de perception demandent le capteur interne")
        unknown = set(self.motors) - set(ROLES)
        if unknown or len(set(self.motors)) != len(self.motors):
            raise ValueError(f"moteurs inconnus ou répétés : {self.motors}")
        if self.relatif and set(self.motors) & {"bouger", *DIRECTIONS}:
            raise ValueError("moteurs relatifs et directions absolues ne se mélangent pas")

    @property
    def relatif(self) -> bool:
        """Vrai si l'agent a un cap (moteurs avancer, droite, gauche)."""
        return bool(set(self.motors) & set(RELATIVE))

    @property
    def forced_ticks(self) -> int:
        """Pas internes pendant lesquels le stimulus agit sur le capteur."""
        return self.ticks if self.forcage is None else self.forcage

    @property
    def arch(self) -> Architecture:
        if self.perception_arcs:
            n_in = self.n_perception
        else:
            n_in = 0 if self.capteur_interne else ARCH.n_in
        return Architecture(n_in, self.cerveau, len(self.motors))

    @property
    def n_perception(self) -> int:
        """Nœuds de perception hors du cerveau : e, et h avec le signal d'hiver."""
        return (1 + self.signal_hiver) if self.perception_arcs else 0

    def random(self, rng: np.random.Generator, n: int, bound: int) -> np.ndarray:
        """Population de départ : poids uniformes dans [-bound, bound] (``Architecture.random``) ;
        avec les arcs de perception, chaque arc e → cerveau (et h → cerveau) vaut −E, 0 ou +E
        au hasard."""
        if not self.perception_arcs:
            return self.arch.random(rng, n, bound)
        population = self.arch.random(rng, n, bound)
        k = self.n_perception
        if self.perception_commandee:  # arcs dans [−B, B], dans les deux sens
            population[:, np.arange(k), np.arange(k)] = 0
            brain = slice(k, k + self.cerveau)
            population[:, brain, :k] = rng.integers(-bound, bound + 1, (n, self.cerveau, k))
            return population
        strength = stimulus_strength(bound, self.cerveau)
        for i in range(k):
            population[:, i, i] = 0  # aucun arc entrant, pas même vers lui-même
            population[:, i, k : k + self.cerveau] = strength * rng.integers(
                -1, 2, (n, self.cerveau)
            )
        return population

    def evolving_mask(self) -> np.ndarray:
        """Poids qui évoluent : ceux de l'architecture, plus, avec les perceptions commandées,
        les arcs cerveau → perception."""
        m = self.arch.mask()
        if self.perception_commandee:
            k = self.n_perception
            m[k : k + self.cerveau, :k] = True
        return m

    def perception_mask(self) -> np.ndarray:
        """Poids des arcs de perception → cerveau (vide sans arcs de perception)."""
        m = np.zeros((self.arch.d, self.arch.d), dtype=bool)
        k = self.n_perception
        m[:k, k : k + self.cerveau] = True
        return m

    @property
    def lagged(self) -> bool:
        """Vrai si les actions ont un pas de retard sur le cerveau."""
        return bool(self.motors) and self.delay

    def one_hot(self, genotype: np.ndarray) -> np.ndarray:
        """Génotype à lecture directe, porté dans ce corps : un nœud, un moteur.

        ``genotype`` est une matrice ``(4, 4)`` de :mod:`simsbn.milieu`. Le moteur
        « ingérer » lit le seul nœud ``EAT`` et « bouger » le seul nœud ``MOVE``, avec
        un poids 1 ; les autres moteurs ne lisent rien.
        """
        W = np.zeros((self.arch.d, self.arch.d), dtype=np.int64)
        W[: ARCH.d, : ARCH.d] = genotype
        for j, role in enumerate(self.motors):
            node = {"ingérer": EAT, "bouger": MOVE}.get(role)
            if node is not None:
                W[ARCH.n_in + node, ARCH.d + j] = 1
        return W


def read_motors(population, brain, first: int = ARCH.n_in) -> np.ndarray:
    """Valeur des moteurs ``(N, k)`` lue sur des cerveaux ``(N, n)`` (n = 3 dans la version
    de référence).

    ``first`` est l'indice du premier nœud du cerveau dans la matrice (1 avec un capteur
    d'entrée, 0 avec le capteur interne) ; les moteurs suivent le cerveau.
    """
    last = first + np.shape(brain)[1]
    weights = population[:, first:last, last:]
    return (np.einsum("ni,nij->nj", brain, weights) > 0).astype(np.int64)


def stimulus_strength(bound: int, n_brain: int = ARCH.n_brain) -> int:
    """Poids du stimulus dans le capteur interne : plus que ``n_brain`` poids de ``bound``."""
    return n_brain * bound + 1


def step_brains_perception(population, stimulus, brain, cue=None) -> np.ndarray:
    """État suivant de cerveaux ``(N, n)`` avec arcs de perception : le stimulus ``(N,)`` (0 ou
    1) entre dans chaque nœud j avec le poids de l'arc e → j (ligne 0), −E, 0 ou +E. Avec le
    signal d'hiver ``cue`` (0 ou 1), h est la ligne 1 et le cerveau commence à la ligne 2 ;
    sans lui, le cerveau commence à la ligne 1."""
    n = np.shape(brain)[1]
    k = 1 if cue is None else 2
    weights = population[:, k : k + n, k : k + n]
    sums = np.einsum("ni,nij->nj", brain, weights)
    sums += np.asarray(stimulus)[:, None] * population[:, 0, k : k + n]
    if cue is not None:
        sums += np.asarray(cue)[:, None] * population[:, 1, k : k + n]
    return (sums > 0).astype(np.int64)


def step_brains_commandee(population, inputs, perception, brain) -> tuple[np.ndarray, np.ndarray]:
    """Perceptions commandées (journal 2026-12-23_perception-commandee). ``inputs`` ``(N, k)``
    vaut x_p·m_p pour chaque nœud de perception p (allumé et mesure) ; ``perception``
    ``(N, k)`` et ``brain`` ``(N, n)`` sont les états. Renvoie les états suivants : un nœud du
    cerveau lit le cerveau et les arcs de perception pondérés ; un nœud de perception ne lit
    que le cerveau."""
    k, n = np.shape(perception)[1], np.shape(brain)[1]
    w_bb = population[:, k : k + n, k : k + n]
    w_pb = population[:, :k, k : k + n]
    w_bp = population[:, k : k + n, :k]
    sums_b = np.einsum("ni,nij->nj", brain, w_bb) + np.einsum("ni,nij->nj", inputs, w_pb)
    sums_p = np.einsum("ni,nij->nj", brain, w_bp)
    return (sums_p > 0).astype(np.int64), (sums_b > 0).astype(np.int64)


def step_brains_interne(population, stimulus, brain, strength: int) -> np.ndarray:
    """État suivant de cerveaux ``(N, n)`` dont le premier nœud est le capteur.

    Le stimulus ``(N,)`` (0 ou 1) entre dans le capteur avec le poids ``strength``. Le
    cerveau ne lit que lui-même : la matrice cerveau → cerveau est le coin ``n × n``.
    """
    n = np.shape(brain)[1]
    weights = population[:, :n, :n]
    sums = np.einsum("ni,nij->nj", brain, weights)
    sums[:, 0] += strength * np.asarray(stimulus)
    return (sums > 0).astype(np.int64)


@dataclass(frozen=True)
class Monde:
    """Règles du monde. Les stocks et le seuil ``tox`` sont donnés par case.

    Avec ``neutral=True``, la nourriture est tirée au sort entre les vivants et chacun
    paie ``upkeep + eat_cost`` : ni la position ni le comportement n'ont d'effet.
    """

    height: int = 32
    width: int = 32
    inflow: float = 200.0  # unités de nourriture par pas, sur tout le monde
    food_cap: int = 5  # nourriture maximale d'une case
    tox: float = 20.0  # stock de déchet d'une case où l'empoisonnement est certain
    decay: float = 0.05  # part du déchet qui disparaît à chaque pas
    gain: int = 4
    upkeep: int = 1
    eat_cost: int = 1
    move_cost: int = 1
    # Coût par nœud allumé (Quentin, 23 décembre ; journal 2026-12-23_cout-noeuds) : chaque
    # nœud du cerveau ou de perception allumé pendant le pas coûte node_cost (les moteurs ont
    # leurs coûts eat_cost et move_cost).
    node_cost: int = 0
    poison: int = 4
    divide_at: int = 20
    neutral: bool = False
    summer: int | None = None  # durée d'un été en pas ; None : pas de saisons
    winter: int = 0  # durée d'un hiver ; la nourriture n'arrive qu'en été
    # Variantes du flux d'énergie (journal/2026-11-17_energie-milieu.md). L'unité est celle
    # de l'énergie des agents ; une unité de nourriture en vaut ``gain``. Le déchet n'en
    # porte pas.
    recyclage: float = 0.0  # part du déchet qui disparaît et redevient nourriture sur sa case
    conservation: bool = False  # rien n'entre (``inflow`` ignoré) : toute énergie perdue
    #   (dépenses, cadavres, débordements) revient en nourriture sur des cases au hasard
    diffusion: float = 0.0  # probabilité par pas qu'une unité de nourriture passe à côté
    accident: float = 0.0  # probabilité par pas qu'un agent meure, quelle que soit son énergie
    cadavres: bool = False  # un mort par accident laisse son énergie en nourriture sur sa case
    # Nourriture périssable (19 décembre) : chaque unité pourrit et disparaît avec cette
    # probabilité à chaque pas, toute l'année. Sans effet en régime neutre.
    pourriture: float = 0.0
    # Hiver vide (19 décembre) : à chaque pas d'hiver, la nourriture des cases disparaît
    # (perdue) ; manger ne peut alors rien rapporter. Sans effet en régime neutre, où l'hiver
    # n'apporte déjà rien.
    hiver_vide: bool = False
    # Première année plus longue (19 décembre) : le premier été dure ``premier_ete`` pas (s'il
    # dépasse ``summer``) ; les années suivantes sont inchangées.
    premier_ete: int = 0
    # Hivers progressifs (19 décembre) : l'hiver de l'année k dure min(winter, hiver_rampe
    # × (k + 1)) pas, puis ``winter`` une fois atteint.
    hiver_rampe: int = 0
    # Rampe lente (19 décembre) : durée du premier hiver ; l'hiver de l'année k dure alors
    # min(winter, hiver_depart + hiver_rampe × k). 0 : hiver_depart = hiver_rampe.
    hiver_depart: int = 0
    # Sources fixes (Quentin, 20 décembre) : l'apport d'été n'arrive que sur les cases à
    # distance au plus ``rayon_source`` du centre d'une des ``sources`` (1, 4, 9… placées en
    # grille régulière sur le tore) ; avec ``diffusion``, la nourriture s'en écarte, et avec
    # ``pourriture``, elle disparaît en chemin : un gradient autour de chaque source.
    sources: int = 0
    rayon_source: int = 2
    part_sources: float = 1.0  # part de l'apport qui va aux sources ; le reste sur toutes les cases
    # Le déchet diffuse aussi (sans plafond) : probabilité par pas qu'une unité passe à côté.
    diffusion_dechet: float = 0.0
    # Tout manger (Quentin, 20 décembre) : un agent qui mange prend toute la nourriture de sa
    # case, partagée à parts égales entre ceux qui y mangent au même pas (en énergie, le reste
    # de la division tiré au hasard) ; chaque unité mangée laisse une unité de déchet. Sans
    # effet dans le neutre, où la nourriture vient de hors des cases.
    tout_manger: bool = False
    # Monde simplifié (Quentin, 20 décembre) : ``dechet=False`` supprime le déchet et le poison
    # (rien n'est laissé là où l'on mange) ; un coût de manger plus élevé le remplace.
    dechet: bool = True

    def __post_init__(self):
        for name in ("recyclage", "diffusion", "accident", "pourriture", "diffusion_dechet",
                     "part_sources"):
            if not 0.0 <= getattr(self, name) <= 1.0:
                raise ValueError(f"{name} doit être entre 0 et 1")
        side = int(round(self.sources**0.5))
        if self.sources < 0 or side * side != self.sources or self.rayon_source < 0:
            raise ValueError("sources : un carré (1, 4, 9…), et un rayon positif ou nul")
        if self.sources and self.conservation:
            raise ValueError("les sources fixes ne se combinent pas avec la conservation")
        variants = self.recyclage or self.conservation or self.diffusion or self.accident
        variants = variants or self.sources or self.diffusion_dechet
        if self.neutral and variants:
            raise ValueError("le régime neutre ne se combine pas avec une variante d'énergie")
        if self.conservation and self.recyclage:
            raise ValueError("le recyclage crée de l'énergie : incompatible avec la conservation")
        if self.cadavres and not self.accident:
            raise ValueError("sans accident, un mort n'a plus d'énergie à laisser")
        if (self.premier_ete or self.hiver_rampe) and self.summer is None:
            raise ValueError(
                "un premier été plus long ou des hivers progressifs demandent des saisons"
            )
        if self.hiver_rampe < 0 or self.hiver_depart < 0:
            raise ValueError("hiver_rampe et hiver_depart doivent être positifs")
        if self.hiver_depart and not self.hiver_rampe:
            raise ValueError("hiver_depart demande une rampe (hiver_rampe)")
        if self.hiver_vide and (self.summer is None or self.conservation):
            raise ValueError("un hiver vide demande des saisons, et un apport extérieur")

    @property
    def cells(self) -> int:
        return self.height * self.width

    def is_summer(self, t: int) -> bool:
        """Vrai si la nourriture arrive au pas ``t``. L'année commence par l'été.

        Les agents ne perçoivent pas la saison. En régime neutre, l'hiver ne coûte que
        l'entretien, comme à un agent en veille.
        """
        if self.summer is None:
            return True
        t -= self.extra_summer  # le premier été allongé décale tout le calendrier
        if t < 0:
            return True
        k = 0
        while self.hiver_rampe and self.winter_length(k) < self.winter:  # hivers progressifs
            length = self.summer + self.winter_length(k)
            if t < length:
                return t < self.summer
            t -= length
            k += 1
        return t % (self.summer + self.winter) < self.summer

    def winter_length(self, k: int) -> int:
        """Durée de l'hiver de l'année ``k`` (k = 0 : la première)."""
        if not self.hiver_rampe:
            return self.winter
        return min(self.winter, (self.hiver_depart or self.hiver_rampe) + self.hiver_rampe * k)

    @property
    def extra_summer(self) -> int:
        """Pas d'été ajoutés au début (première année plus longue)."""
        return max(0, self.premier_ete - self.summer) if self.summer else 0

    def source_centers(self) -> np.ndarray:
        """Centres des sources (ligne, colonne), en grille régulière : 1 au milieu, 4 aux
        centres des quarts, etc."""
        side = int(round(self.sources**0.5))
        rows = [(2 * i + 1) * self.height // (2 * side) for i in range(side)]
        cols = [(2 * j + 1) * self.width // (2 * side) for j in range(side)]
        return np.array([(r, c) for r in rows for c in cols], dtype=np.int64).reshape(-1, 2)

    def distance_source(self, cells) -> np.ndarray:
        """Distance (euclidienne, sur le tore) de chaque case à la source la plus proche."""
        cells = np.asarray(cells)
        centers = self.source_centers()
        dr = np.abs(cells[:, None] // self.width - centers[None, :, 0])
        dc = np.abs(cells[:, None] % self.width - centers[None, :, 1])
        dr = np.minimum(dr, self.height - dr)
        dc = np.minimum(dc, self.width - dc)
        return np.sqrt(dr**2 + dc**2).min(axis=1)

    def source_cells(self) -> np.ndarray:
        """Cases où arrive l'apport : toutes sans source, sinon les disques des sources."""
        if not self.sources:
            return np.arange(self.cells)
        near = self.distance_source(np.arange(self.cells)) <= self.rayon_source + 1e-9
        return np.flatnonzero(near)

    def melange(self) -> Monde:
        """Le même monde réduit à une seule case, à totaux égaux."""
        return replace(
            self, height=1, width=1, food_cap=self.food_cap * self.cells, tox=self.tox * self.cells
        )


class Vie:
    """Une population vivant dans un monde ; :meth:`step` avance d'un pas.

    Attributs, un élément par agent vivant : ``population`` (génotypes ``(N, d, d)``,
    ``d = 4`` sans moteur), ``brain`` ``(N, 3)``, ``motor`` ``(N, k)``, ``sensor``,
    ``energy``, ``cell`` (indice ``ligne * largeur + colonne``), ``ident`` (numéro
    unique) et ``lineage`` (numéro de l'ancêtre de départ). ``generation`` compte les
    divisions de la lignée depuis le départ (une division est une fission : le parent et
    l'enfant passent tous deux à la génération suivante) ; ``mutations`` compte les
    mutations portées par la lignée (seul l'enfant peut muter). ``sensor_prev`` est le capteur
    du pas d'avant. ``fed`` et ``poisoned`` disent ce qui est arrivé à l'agent au dernier
    pas (faux pour un nouveau-né). ``food`` et ``waste`` ont un élément par case.
    """

    def __init__(
        self,
        population: np.ndarray,
        monde: Monde,
        rng: np.random.Generator,
        mutation_rate: float = 0.1,
        bound: int = 3,
        corps: Corps | None = None,
        par_poids: bool = False,
    ):
        """``mutation_rate`` : avec ``par_poids=False`` (la règle d'avant le 19 décembre),
        probabilité qu'un enfant porte une mutation d'un poids tiré au hasard ; avec
        ``par_poids=True``, probabilité que **chaque** poids qui évolue mute, pour chacune
        des deux copies (le parent et l'enfant) à chaque division."""
        self.monde, self.rng = monde, rng
        self.mutation_rate, self.bound = mutation_rate, bound
        self.par_poids = par_poids
        self.corps = corps or Corps()
        self.population = np.array(population, dtype=np.int64)
        n, d = len(self.population), self.corps.arch.d
        if self.population.shape[1:] != (d, d):
            raise ValueError(f"génotypes de forme {self.population.shape[1:]}, attendu {(d, d)}")
        n_brain = self.corps.arch.n_brain
        self.brain = rng.integers(0, 2, size=(n, n_brain))
        self.sensor = np.ones(n, dtype=np.int64)  # le stimulus, avec le capteur interne
        self.level = np.zeros(n)  # mesure e graduée et signée (Corps.e_gradue), dans [−1, 1]
        self.strength = stimulus_strength(bound, n_brain)
        self.perception = np.zeros((n, 0), dtype=np.int64)
        if self.corps.perception_commandee:  # états des nœuds de perception, au hasard
            k = self.corps.n_perception
            self.perception = rng.integers(0, 2, size=(n, k))
            if np.abs(self.population).max(initial=0) > bound:
                raise ValueError("poids hors de la borne")
        elif self.corps.perception_arcs:  # aucun nœud n'est le capteur ; e domine chaque nœud
            k = self.corps.n_perception
            core = self.population[:, k : k + n_brain, k : k + n_brain]
            arcs = self.population[:, :k, k : k + n_brain]
            if not np.isin(arcs, (-self.strength, 0, self.strength)).all():
                raise ValueError("arcs de perception hors de {−E, 0, +E}")
            if len(core) and np.abs(core).sum(axis=1).max() >= self.strength:
                raise ValueError("poids du cerveau hors borne : le stimulus ne domine plus")
        elif self.corps.capteur_interne:
            self.brain[:, 0] = 1  # le capteur part allumé, comme le stimulus
            incoming = np.abs(self.population[:, :n_brain, 0]).sum(axis=1)
            if len(incoming) and incoming.max() >= self.strength:
                raise ValueError("poids vers le capteur hors borne : le stimulus ne domine plus")
        self.energy = np.full(n, monde.divide_at // 2, dtype=np.int64)
        self.cell = rng.integers(0, monde.cells, size=n)
        self.ident = np.arange(n)
        self.lineage = np.arange(n)
        self.generation = np.zeros(n, dtype=np.int64)
        self.mutations = np.zeros(n, dtype=np.int64)
        self.next_ident = n
        # numéros des agents finis par division au dernier pas
        self.divided = np.zeros(0, dtype=np.int64)
        self.born_at = np.zeros(n, dtype=np.int64)  # pas de naissance de chaque agent
        self.ended_ages = np.zeros(0, dtype=np.int64)  # âges des agents finis au dernier pas
        self.ended_divided = np.zeros(0, dtype=bool)  # et, pour chacun, fini par division ?
        # généalogie : numéros des agents nés au dernier pas, et numéro de leur parent
        self.born_ident = np.zeros(0, dtype=np.int64)
        self.born_parent = np.zeros(0, dtype=np.int64)
        # Relevé des sœurs (journal 2026-12-20_soeurs), sans effet sur le déroulement :
        # naissances (fille, sœur, parent, pas, poids mutés, génotype du parent) et fins
        # (agent, pas, fini par division ?).
        self.record_sisters = False
        self.sister_births: list[tuple] = []
        self.sister_ends: list[tuple] = []
        self.fed = np.zeros(n, dtype=bool)
        self.poisoned = np.zeros(n, dtype=bool)
        self.sensor_prev = np.ones(n, dtype=np.int64)
        self.last_delta = np.zeros((n, 2), dtype=np.int64)  # dernier déplacement de chaque agent
        # cap (indice dans HEADINGS), tiré seulement avec les moteurs relatifs : les autres
        # simulations gardent le même flux de nombres aléatoires
        self.heading = (
            rng.integers(0, len(HEADINGS), size=n) if self.corps.relatif else np.zeros(n, int)
        )
        if self.corps.lagged:  # un nœud ordinaire part d'un état quelconque
            self.motor = rng.integers(0, 2, size=(n, len(self.corps.motors)))
        else:
            self.motor = read_motors(self.population, self.brain, self.corps.arch.n_in)
        self.food = np.full(monde.cells, monde.food_cap, dtype=np.int64)
        self.waste = np.zeros(monde.cells, dtype=np.int64)
        self.source = monde.source_cells() if monde.sources else None  # cases des sources
        # Énergie perdue en attente de retour au milieu (conservation seulement), et bilan
        # cumulé depuis le départ : ``entree`` et ``sortie`` traversent les bords du système,
        # ``depense`` est ce que les agents ont payé (sorti ou rendu au milieu).
        self.pool = 0
        self.bilan = {"entree": 0, "sortie": 0, "depense": 0}
        self.t = 0
        # calendrier du signal d'hiver : celui du monde, ou un autre (contrôle sans saisons)
        self.cue_world = None
        self.last_cue = 0  # signal d'hiver reçu au dernier pas (pour rejouer les cerveaux)
        self._reset_counts()

    def energie_totale(self) -> int:
        """Énergie des agents, de la nourriture des cases et de la réserve.

        À chaque pas, sa variation est exactement ``entree - sortie`` (bilan) ; elle est
        constante avec ``conservation``.
        """
        return int(self.energy.sum()) + self.monde.gain * int(self.food.sum()) + self.pool

    def _lose(self, amount: int) -> None:
        """Énergie qui quitte les agents ou le milieu : perdue, ou gardée pour revenir."""
        if self.monde.conservation:
            self.pool += int(amount)
        else:
            self.bilan["sortie"] += int(amount)

    def _add_food(self, units: np.ndarray, external: bool) -> None:
        """Ajoute de la nourriture aux cases, plafonnée. Ce qui déborde n'est pas ajouté.

        ``external`` : l'énergie vient de hors du système (apport, recyclage) et ce qui
        déborde n'y est jamais entré ; sinon elle vient du système (réserve, cadavre) et
        ce qui déborde est perdu (ou rendu à la réserve).
        """
        w = self.monde
        kept = np.minimum(self.food + units, w.food_cap)
        added = int((kept - self.food).sum())
        if external:
            self.bilan["entree"] += w.gain * added
        else:
            self._lose(w.gain * (int(units.sum()) - added))
        self.food = kept

    def _diffuse(self) -> None:
        """Chaque unité de nourriture part vers une case voisine avec la probabilité donnée.

        Une unité qui irait sur une case pleine reste où elle est : la diffusion ne crée ni
        ne détruit de nourriture, et aucune case ne dépasse le plafond. Les quatre
        directions sont traitées dans un ordre tiré au hasard à chaque pas.
        """
        w, rng = self.monde, self.rng
        leaving = rng.binomial(self.food, w.diffusion)
        moves = rng.multinomial(leaving, [0.25] * len(STEPS))  # (cases, 4), dans l'ordre de STEPS
        food = self.food.reshape(w.height, w.width).copy()
        for k in rng.permutation(len(STEPS)):
            shift = tuple(STEPS[k])
            room = np.roll(w.food_cap - food, (-shift[0], -shift[1]), axis=(0, 1))  # à l'arrivée
            moved = np.minimum(moves[:, k].reshape(w.height, w.width), room)
            food = food - moved + np.roll(moved, shift, axis=(0, 1))
        self.food = food.ravel()

    def _diffuse_waste(self) -> None:
        """Chaque unité de déchet part vers une case voisine avec la probabilité donnée (pas de
        plafond) ; le déchet total ne change pas."""
        w, rng = self.monde, self.rng
        leaving = rng.binomial(self.waste, w.diffusion_dechet)
        moves = rng.multinomial(leaving, [0.25] * len(STEPS))  # (cases, 4)
        waste = (self.waste - leaving).reshape(w.height, w.width)
        for k in range(len(STEPS)):
            waste = waste + np.roll(moves[:, k].reshape(w.height, w.width), tuple(STEPS[k]), (0, 1))
        self.waste = waste.ravel()

    def __len__(self) -> int:
        return len(self.population)

    def _reset_counts(self) -> None:
        # Les trois premiers sont ventilés selon la valeur du capteur (0 ou 1) à laquelle
        # l'action a pu réagir : celui du pas d'avant, ou d'il y a deux pas avec retard.
        # Les trois suivants selon la saison (0 : hiver, 1 : été).
        names = ("agents", "eat", "move", "agents_season", "eat_season", "move_season",
                 "served_season", "poisoned_season", "turn", "turn_season")  # fmt: skip
        self.counts = {key: np.zeros(2) for key in names}
        self.counts |= dict.fromkeys(
            (
                "served",
                "poisoned",
                "births",
                "deaths",
                "accidents",
                "steps",
                "persist_sum",
                "persist_n",
                "life_sum",
                "life_n",
                "right",
                "left",
                "cues",
                "cue_listen",
                "cue_agents",
            ),
            0,
        )
        self.counts |= {"listen_e_season": np.zeros(2), "listen_h_season": np.zeros(2),
                        "brain_on_season": np.zeros(2)}  # fmt: skip

    def stats(self) -> dict[str, float]:
        """Activité depuis le dernier appel, puis remise à zéro des compteurs."""
        c = self.counts
        with np.errstate(invalid="ignore", divide="ignore"):
            eat, move = c["eat"] / c["agents"], c["move"] / c["agents"]
            out = {
                "manger_0": eat[0],
                "manger_1": eat[1],
                "bouger_0": move[0],
                "bouger_1": move[1],
                "dependance": move[0] - move[1],
                "capteur": c["agents"][1] / c["agents"].sum(),
                "servies": c["served"] / c["eat"].sum() if c["eat"].sum() else np.nan,
                "empoisonnees": c["poisoned"] / c["eat"].sum() if c["eat"].sum() else np.nan,
                "naissances": c["births"] / max(c["steps"], 1),
                "morts": c["deaths"] / max(c["steps"], 1),
                "accidents": c["accidents"] / max(c["steps"], 1),
                # longévité : âge moyen des agents finis (morts, ou divisés avec la mutation
                # par poids, où une division est la fin de l'agent)
                "longevite": c["life_sum"] / c["life_n"] if c["life_n"] else np.nan,
                "persistance": c["persist_sum"] / c["persist_n"] if c["persist_n"] else np.nan,
            }
            turn = c["turn"] / c["agents"]
            out |= {
                "tourner_0": turn[0],
                "tourner_1": turn[1],
                "dependance_virage": turn[0] - turn[1],
                "tourner_hiver": c["turn_season"][0] / c["agents_season"][0],
                "tourner_ete": c["turn_season"][1] / c["agents_season"][1],
                # virages nets : +1 si l'on ne tourne qu'à droite, −1 qu'à gauche
                "chiralite": (c["right"] - c["left"]) / (c["right"] + c["left"])
                if c["right"] + c["left"]
                else np.nan,
            }
            eat, move = c["eat_season"] / c["agents_season"], c["move_season"] / c["agents_season"]
            out |= {
                "manger_hiver": eat[0],
                "manger_ete": eat[1],
                "bouger_hiver": move[0],
                "bouger_ete": move[1],
                "economie_hiver": eat[1] - eat[0],
            }
            if self.corps.perception_commandee:  # écoute : nœuds de perception allumés
                agents = c["agents_season"]
                out |= {
                    "ecoute_e_hiver": c["listen_e_season"][0] / agents[0],
                    "ecoute_e_ete": c["listen_e_season"][1] / agents[1],
                    "ecoute_h_hiver": c["listen_h_season"][0] / agents[0],
                    "ecoute_h_ete": c["listen_h_season"][1] / agents[1],
                    "noeuds_hiver": c["brain_on_season"][0] / agents[0],
                    "noeuds_ete": c["brain_on_season"][1] / agents[1],
                    "ecoute_signal": c["cue_listen"] / c["cue_agents"]
                    if c["cue_agents"]
                    else np.nan,
                }
            asked = c["eat_season"]  # tentatives par saison (0 : hiver, 1 : été)
            served, poisoned = c["served_season"] / asked, c["poisoned_season"] / asked
            out |= {
                "servies_hiver": served[0],
                "servies_ete": served[1],
                "empoisonnees_hiver": poisoned[0],
                "empoisonnees_ete": poisoned[1],
            }
        self._reset_counts()
        return {key: float(value) for key, value in out.items()}

    def step(self) -> None:
        w, rng = self.monde, self.rng
        self.divided = np.zeros(0, dtype=np.int64)
        self.ended_ages = np.zeros(0, dtype=np.int64)
        self.ended_divided = np.zeros(0, dtype=bool)
        self.born_ident = np.zeros(0, dtype=np.int64)
        self.born_parent = np.zeros(0, dtype=np.int64)
        n = len(self)
        # Actions du pas : ingérer, bouger au hasard, et poussées des moteurs de direction.
        wander = np.zeros(n, dtype=bool)
        forward, right, left = (np.zeros(n, dtype=bool) for _ in range(3))
        pushes = []
        if not self.corps.motors:
            eat = self.brain[:, EAT].astype(bool)
            wander = self.brain[:, MOVE].astype(bool)
        else:
            eat = np.zeros(n, dtype=bool)
            for j, role in enumerate(self.corps.motors):
                on = self.motor[:, j].astype(bool)
                if role == "ingérer":
                    eat = on
                elif role == "bouger":
                    wander = on
                elif role == "avancer":
                    forward = on
                elif role == "droite":
                    right = on
                elif role == "gauche":
                    left = on
                else:
                    pushes.append((on, DIRECTIONS[role]))
        moves = wander.astype(np.int64)  # nombre de moteurs de déplacement allumés (coût)
        for on in (forward, right, left):
            moves += on
        for on, _ in pushes:
            moves += on
        # Moteurs relatifs : les virages d'abord (ils s'annulent ensemble), puis l'avance.
        self.heading = (self.heading + right.astype(np.int64) - left) % len(HEADINGS)
        # Capteur auquel l'action a pu réagir : avec un seul pas d'agent et des moteurs
        # retardés, celui d'il y a deux pas ; sinon, le dernier connu.
        reacts_late = self.corps.lagged and self.corps.ticks == 1
        context = self.sensor_prev if reacts_late else self.sensor
        moving = forward if self.corps.relatif else moves > 0  # avancer : déplacement réel
        turning = right | left
        self.counts["right"] += int((right & ~left).sum())
        self.counts["left"] += int((left & ~right).sum())
        for key, flags in (("agents", np.ones(n)), ("eat", eat), ("move", moving),
                           ("turn", turning)):  # fmt: skip
            self.counts[key] += np.bincount(context, weights=flags, minlength=2)
            self.counts[key + "_season"][int(w.is_summer(self.t))] += flags.sum()
        summer = w.is_summer(self.t)

        # 1. Le milieu : arrivée de nourriture, disparition de déchet.
        if not w.neutral:
            if w.hiver_vide and not summer and self.food.any():  # l'hiver vide les cases
                self._lose(w.gain * int(self.food.sum()))
                self.food = np.zeros_like(self.food)
            if w.pourriture:  # la nourriture déjà posée pourrit avant les arrivées du pas
                kept = rng.binomial(self.food, 1 - w.pourriture)
                self._lose(w.gain * int((self.food - kept).sum()))
                self.food = kept
            if w.diffusion:
                self._diffuse()
            if w.diffusion_dechet and w.dechet:
                self._diffuse_waste()
            if w.conservation:  # la réserve revient en nourriture, sur des cases au hasard
                placed = self.pool // w.gain
                self.pool -= w.gain * placed
                arrivals = np.bincount(rng.integers(0, w.cells, placed), minlength=w.cells)
                self._add_food(arrivals, external=False)  # ce qui déborde retourne à la réserve
            elif w.sources:  # l'apport arrive sur les disques des sources (et un fond partout)
                arrivals = np.zeros(w.cells, dtype=np.int64)
                rate = w.part_sources * w.inflow / len(self.source) if summer else 0.0
                arrivals[self.source] = rng.poisson(rate, size=len(self.source))
                if w.part_sources < 1:
                    background = (1 - w.part_sources) * w.inflow / w.cells if summer else 0.0
                    arrivals += rng.poisson(background, size=w.cells)
                self._add_food(arrivals, external=True)
            else:
                arrivals = rng.poisson(w.inflow / w.cells if summer else 0.0, size=w.cells)
                self._add_food(arrivals, external=True)
            remaining = rng.binomial(self.waste, 1 - w.decay)
            if w.recyclage:  # une part du déchet disparu redevient nourriture sur sa case
                self._add_food(rng.binomial(self.waste - remaining, w.recyclage), external=True)
            self.waste = remaining

        # 2. Déplacement sur le tore : une case voisine au hasard pour « bouger », plus la
        #    somme des poussées des moteurs de direction.
        delta = np.zeros((n, 2), dtype=np.int64)
        movers = np.flatnonzero(wander)
        if len(movers):
            delta[movers] = STEPS[rng.integers(0, len(STEPS), size=len(movers))]
        for on, vector in pushes:
            delta[on] += vector
        delta[forward] += HEADINGS[self.heading[forward]]
        # Persistance : cosinus entre deux déplacements successifs d'un même agent, compté
        # quand il se déplace aux deux pas. Une marche au hasard donne 0 en moyenne.
        both = (delta != 0).any(axis=1) & (self.last_delta != 0).any(axis=1)
        if both.any():
            a, b = delta[both].astype(float), self.last_delta[both].astype(float)
            cos = (a * b).sum(axis=1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1))
            self.counts["persist_sum"] += float(cos.sum())
            self.counts["persist_n"] += int(both.sum())
        self.last_delta = delta
        row = (self.cell // w.width + delta[:, 0]) % w.height
        col = (self.cell % w.width + delta[:, 1]) % w.width
        self.cell = row * w.width + col

        # 3. Ingestion : nourriture tirée au sort par case, poison selon le déchet présent.
        units = np.zeros(n, dtype=np.int64)
        gained = None  # énergie reçue, quand elle n'est pas « gain × unités »
        poisoned = np.zeros(n, dtype=bool)
        if w.neutral:
            units[rng.permutation(n)[: rng.poisson(w.inflow if summer else 0.0)]] = 1
            cost = np.full(n, w.upkeep + (w.eat_cost if summer else 0))
        else:
            askers = np.flatnonzero(eat)
            if len(askers):
                where = self.cell[askers]
                if w.dechet:
                    poisoned[askers] = rng.random(len(askers)) < self.waste[where] / w.tox
                order = np.lexsort((rng.random(len(askers)), where))  # par case, puis au hasard
                sorted_cells = where[order]
                position = np.arange(len(order))
                first = np.r_[True, sorted_cells[1:] != sorted_cells[:-1]]
                rank = position - np.maximum.accumulate(np.where(first, position, 0))
                if w.tout_manger:  # toute la case, partagée entre ceux qui y mangent
                    stock = self.food[sorted_cells]
                    count = np.bincount(where, minlength=w.cells)[sorted_cells]
                    total = w.gain * stock
                    gained = np.zeros(n, dtype=np.int64)
                    gained[askers[order]] = total // count + (rank < total % count)
                    units[askers[order]] = stock > 0  # servi : a reçu quelque chose
                    eaten = np.unique(where)
                    if w.dechet:  # une unité de déchet par unité mangée
                        self.waste[eaten] += self.food[eaten]
                    self.food[eaten] = 0
                else:
                    winners = askers[order[rank < self.food[sorted_cells]]]
                    units[winners] = 1
                    np.subtract.at(self.food, self.cell[winners], 1)
                    if w.dechet:
                        np.add.at(self.waste, self.cell[winners], 1)
            cost = w.upkeep + w.eat_cost * eat + w.move_cost * moves + w.poison * poisoned
            if w.node_cost:  # nœuds allumés pendant le pas (état d'avant la mise à jour)
                on = self.brain.sum(axis=1) + self.perception.sum(axis=1)
                cost = cost + w.node_cost * on
        self.counts["served"] += int(units.sum())
        self.counts["poisoned"] += int(poisoned.sum())
        self.counts["served_season"][int(summer)] += int(units.sum())
        self.counts["poisoned_season"][int(summer)] += int(poisoned.sum())

        # 4. Énergie, capteur, puis cerveau et moteurs. Un moteur retardé lit le cerveau
        #    d'avant la mise à jour, comme tout nœud d'un SBN synchrone.
        if w.neutral:  # la nourriture du neutre vient de hors des cases
            self.bilan["entree"] += w.gain * int(units.sum())
        before = self.energy + (w.gain * units if gained is None else gained)
        energy = before - cost
        spent = int(np.minimum(cost, before).sum())  # un mourant ne paie que ce qu'il a
        self.bilan["depense"] += spent
        self._lose(spent)
        self.sensor_prev = self.sensor
        self.sensor = (energy > self.energy).astype(np.int64)
        if self.corps.e_gradue:  # variation d'énergie rapportée au plus que le monde donne
            self.level = np.clip((energy - self.energy) / (w.gain * w.food_cap), -1.0, 1.0)
        self.energy = energy
        self.fed, self.poisoned = units > 0, poisoned
        first = self.corps.arch.n_in
        silent = np.zeros_like(self.sensor)
        cue = None
        if self.corps.signal_hiver:  # impulsion au premier pas de l'hiver (ou de l'été), pour tous
            calendar = w if self.cue_world is None else self.cue_world
            before, now = calendar.is_summer(self.t - 1), calendar.is_summer(self.t)
            if self.corps.moment_signal == "printemps":
                before, now = not before, not now
            start = self.t > 0 and before and not now
            if self.corps.moment_signal == "continu":  # mesure de la saison : 1 tout l'hiver
                start = not now
            cue = np.full(len(self.sensor), int(start), dtype=np.int64)
            self.counts["cues"] += int(start)
            self.last_cue = int(start)
        if self.corps.perception_commandee:  # écoute, avant la mise à jour
            self.counts["brain_on_season"][int(summer)] += self.brain.sum()
            p = self.perception
            self.counts["listen_e_season"][int(summer)] += p[:, 0].sum()
            if p.shape[1] > 1:
                self.counts["listen_h_season"][int(summer)] += p[:, 1].sum()
                if cue is not None and cue.any():
                    self.counts["cue_listen"] += int(p[:, 1].sum())
                    self.counts["cue_agents"] += len(p)
        for tick in range(self.corps.ticks):
            previous = self.brain
            if self.corps.perception_commandee:
                forced = tick < self.corps.forced_ticks
                k = self.perception.shape[1]
                e = self.level if self.corps.e_gradue else self.sensor
                measures = np.stack([e, silent if cue is None else cue], axis=1)[:, :k]
                inputs = self.perception * measures if forced else np.zeros_like(self.perception)
                self.perception, self.brain = step_brains_commandee(
                    self.population, inputs, self.perception, previous
                )
            elif self.corps.perception_arcs:
                forced = tick < self.corps.forced_ticks
                stimulus = self.sensor if forced else silent
                pulse = None if cue is None else (cue if forced else silent)
                self.brain = step_brains_perception(self.population, stimulus, previous, pulse)
            elif self.corps.capteur_interne:
                stimulus = self.sensor if tick < self.corps.forced_ticks else silent
                self.brain = step_brains_interne(self.population, stimulus, previous, self.strength)
            else:
                self.brain = step_brains(self.population, self.sensor, previous)
            read = previous if self.corps.delay else self.brain
            self.motor = read_motors(self.population, read, first)

        # 5. Morts, puis divisions sur la case du parent.
        alive = self.energy > 0
        if w.accident:
            accident = alive & (rng.random(n) < w.accident)
            alive &= ~accident
            self.counts["accidents"] += int(accident.sum())
            lost = self.energy[accident]
            if w.cadavres:
                units = np.bincount(self.cell[accident], lost // w.gain, w.cells).astype(np.int64)
                self._add_food(units, external=False)  # ce qui déborde est perdu
                self._lose(int((lost % w.gain).sum()))  # le reste d'une unité aussi
            else:
                self._lose(int(lost.sum()))
        self.counts["deaths"] += int(n - alive.sum())
        end = self.t + 1  # fin du pas en cours
        self.ended_ages = end - self.born_at[~alive]
        self.ended_divided = np.zeros(len(self.ended_ages), dtype=bool)
        if self.record_sisters and (~alive).any():
            self.sister_ends.append((self.ident[~alive].copy(), end, False))
        names = ("population", "brain", "perception", "sensor", "level", "energy", "cell",
                 "ident", "lineage", "generation", "mutations", "born_at")  # fmt: skip
        for name in (*names, "fed", "poisoned", "motor", "sensor_prev", "last_delta", "heading"):
            setattr(self, name, getattr(self, name)[alive])
        parents = np.flatnonzero(self.energy >= w.divide_at)
        if len(parents):
            share = self.energy[parents] // 2
            self.energy[parents] -= share
            children = self.population[parents].copy()
            mask = self.corps.evolving_mask()
            before = self.mutations[parents]
            original = self.population[parents].copy() if self.record_sisters else None
            old_arcs = self.corps.perception_arcs and not self.corps.perception_commandee
            if self.par_poids and old_arcs:
                # arcs de perception : mêmes taux, valeurs parmi −E, 0, +E (20 décembre)
                arcs = self.corps.perception_mask()
                values = (-self.strength, 0, self.strength)
                kept = self.population[parents]
                parent_hits = mutate_weights(
                    kept, rng, self.mutation_rate, self.bound, mask & ~arcs
                )
                parent_hits += mutate_choices(kept, rng, self.mutation_rate, arcs, values)
                self.population[parents] = kept
                child_hits = mutate_weights(
                    children, rng, self.mutation_rate, self.bound, mask & ~arcs
                )
                child_hits += mutate_choices(children, rng, self.mutation_rate, arcs, values)
                self.mutations[parents] = before + parent_hits
            elif self.par_poids:  # fission : les deux copies peuvent muter, poids par poids
                kept = self.population[parents]  # copie (indexation par tableau)
                parent_hits = mutate_weights(kept, rng, self.mutation_rate, self.bound, mask)
                self.population[parents] = kept
                child_hits = mutate_weights(children, rng, self.mutation_rate, self.bound, mask)
                self.mutations[parents] = before + parent_hits
            else:  # règle d'avant : au plus une mutation, sur l'enfant seul
                child_hits = rng.random(len(parents)) < self.mutation_rate
                for k in np.flatnonzero(child_hits):
                    children[k] = mutate(children[k], rng, self.bound, mask)
            self.generation[parents] += 1  # fission : le parent aussi change de génération
            self.generation = np.concatenate([self.generation, self.generation[parents]])
            self.born_at = np.concatenate([self.born_at, np.full(len(parents), end)])
            self.mutations = np.concatenate([self.mutations, before + child_hits])
            idents = self.next_ident + np.arange(len(parents))
            self.next_ident += len(parents)
            origin = self.ident[parents].copy()  # numéros des parents, avant renumérotation
            self.born_ident, self.born_parent = idents, origin
            if self.par_poids:
                # Une division crée deux filles : l'agent qui se divise s'arrête, et la copie
                # restée à sa place reçoit, elle aussi, un nouveau numéro (19 décembre).
                self.divided = self.ident[parents].copy()
                self.ended_ages = np.concatenate([self.ended_ages, end - self.born_at[parents]])
                self.ended_divided = np.concatenate(
                    [self.ended_divided, np.ones(len(parents), bool)]
                )
                self.born_at[parents] = end
                self.ident[parents] = self.next_ident + np.arange(len(parents))
                self.next_ident += len(parents)
                self.born_ident = np.concatenate([self.ident[parents], idents])
                self.born_parent = np.concatenate([origin, origin])
                if self.record_sisters:
                    self.sister_ends.append((origin.copy(), end, True))
                    stay = self.ident[parents].copy()
                    self.sister_births.append((
                        np.concatenate([stay, idents]), np.concatenate([idents, stay]),
                        np.concatenate([origin, origin]), end,
                        np.concatenate([self.population[parents] != original,
                                        children != original]),
                        np.concatenate([original, original]).astype(np.int8),
                    ))  # fmt: skip
                self.fed[parents] = self.poisoned[parents] = False
            self.population = np.concatenate([self.population, children])
            self.energy = np.concatenate([self.energy, share])
            self.ident = np.concatenate([self.ident, idents])
            for name in ("fed", "poisoned"):
                born = np.zeros(len(parents), dtype=bool)
                setattr(self, name, np.concatenate([getattr(self, name), born]))
            copied = ("brain", "perception", "sensor", "level", "cell", "lineage", "motor",
                      "sensor_prev")  # fmt: skip
            for name in copied:
                values = getattr(self, name)
                setattr(self, name, np.concatenate([values, values[parents]]))
            self.last_delta = np.concatenate([self.last_delta, np.zeros((len(parents), 2), int)])
            if self.corps.relatif:  # l'enfant reçoit un cap au hasard, le parent garde le sien
                born = rng.integers(0, len(HEADINGS), size=len(parents))
            else:
                born = np.zeros(len(parents), dtype=np.int64)
            self.heading = np.concatenate([self.heading, born])
            self.counts["births"] += len(parents)
        self.counts["life_sum"] += int(self.ended_ages.sum())
        self.counts["life_n"] += len(self.ended_ages)
        self.counts["steps"] += 1
        self.t += 1


def handmade(**arcs: int) -> np.ndarray:
    """Génotype dont les seuls poids non nuls sont donnés, par exemple ``e_e=1``.

    Noms des nœuds : ``s`` (capteur), ``e`` (ingérer), ``m`` (se déplacer), ``h`` (caché).
    """
    index = {"s": 0, "e": 1, "m": 2, "h": 3}
    W = np.zeros((ARCH.d, ARCH.d), dtype=np.int64)
    W[0, 0] = 1
    for name, weight in arcs.items():
        source, target = name.split("_")
        W[index[source], index[target]] = weight
    return W


# Agents de référence, construits à la main. Le poids capteur -> ingérer ne sert qu'à
# lancer l'ingestion au départ ; elle s'entretient ensuite seule.
IMMOBILE = handmade(s_e=1, e_e=1)  # ingère toujours, ne bouge jamais
MARCHEUR = handmade(s_e=1, e_e=1, e_m=1)  # ingère et bouge toujours
REACTIF = handmade(s_e=1, e_e=1, e_m=1, s_m=-3)  # bouge seulement quand le capteur vaut 0
# Bouge toujours quand le capteur vaut 0, un pas sur deux quand il vaut 1 (ajouté après
# l'expérience : c'est le comportement que l'évolution a trouvé en régime espace).
ALTERNANT = handmade(s_e=1, e_e=1, e_m=2, m_m=-1, s_m=-1)
