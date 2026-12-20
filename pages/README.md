# Pages de visualisation archivées

Pages autonomes (à ouvrir dans un navigateur) qui rejouent une population mesurée, trois
scènes de 300 pas. Exception à la règle « aucun résultat dans git », décidée par Quentin
le 15 novembre 2026 pour pouvoir les consulter plus tard. Chacune se régénère à
l'identique par `python experiments/monde_dechet/voir.py --regime <régime>` après
l'expérience correspondante (graine 0, population 0).

| Fichier | Expérience | Journal |
|---|---|---|
| `monde_2d_directions_pop0.html` | directions absolues, mutation 0,1 | `journal/2026-11-15_directions-absolues.md` |
| `monde_2d_fondateur_mu0.3_pop0.html` | fondateur unique, mutation 0,3 | `journal/2026-11-15_fondateur-unique.md` |
| `monde_2d_saisons-directions_pop0.html` | saisons, cinq moteurs, mutation 0,5 | `journal/2026-11-15_saisons-directions.md` |
| `monde_2d_saisons-directions_100000pas_pop0.html` | la même, prolongée à 100 000 pas (cinq scènes) | `journal/2026-11-15_saisons-directions.md` |
| `monde_2d_capteur-interne_pop0.html` | capteur dans le cerveau (3 nœuds dont le capteur, B = 2, k = 3), témoin, mutation 0,5 | `journal/2026-12-19_capteur-interne.md` |
| `monde_2d_mutation-poids_pop0.html` | capteur dans le cerveau, mutation par poids (deux copies, 1/96), témoin | `journal/2026-12-19_mutation-par-poids.md` |
| `monde_2d_saisons-interne_pop0.html` | saisons, capteur dans le cerveau, mutation par poids | `journal/2026-12-19_saisons-interne.md` |
| `monde_2d_hiver-vide_pop1.html` | hiver vide (80 pas d'été, 14 d'hiver, division à 100), capteur dans le cerveau, mutation par poids ; **population 1** (la 0 s'est éteinte ; `--replicate 1`) | `journal/2026-12-19_hiver-vide.md` |
| `monde_2d_hiver-vide_100016pas_pop1.html` | la même, prolongée à 100 016 pas (cinq scènes ; `--replicate 1 --steps 100016`) | `journal/2026-12-19_hiver-vide-long.md` |
| `monde_2d_impulsion_pop0.html` | témoin du capteur dans le cerveau, mutation par poids, perception en impulsion (le stimulus n'agit qu'au premier des trois pas internes) | `journal/2026-12-19_perception-impulsion.md` |
| `monde_2d_impulsion_taux4_pop0.html` | la même, mutation ×4 (1/24 par poids ; `--taux 4`) | `journal/2026-12-19_taux-mutation.md` |
| `monde_2d_hiver-vide-impulsion_pop0.html` | hiver vide (14 pas, division à 100), perception en impulsion ; population 0, la première qui survit | `journal/2026-12-19_hiver-impulsion.md` |
| `monde_2d_hiver-vide-impulsion_cap20_pop0.html` | hiver vide en impulsion, limite de 20 unités par case (`--cap 20`), coûts de 1 ; population 0 | `journal/2026-12-19_limite-nourriture.md` |
| `monde_2d_hiver-vide-impulsion_apport800_pop0.html` | hiver vide en impulsion, été plus faste (`--apport 800`) ; population 0 | `journal/2026-12-19_ete-faste.md` |
| `monde_2d_hiver-vide-impulsion_hiver20_apport800_pop0.html` | hiver vide de 20 pas, été faste (apport 800), impulsion (`--hiver 20 --apport 800`) ; population 0 | `journal/2026-12-19_hiver-long.md` |
| `monde_2d_hiver-vide-impulsion_ete400_hiver30_apport800_pop0.html` | été de 400 pas, hiver vide de 30 pas, apport 800, impulsion (`--ete 400 --hiver 30 --apport 800`) ; population 0 | `journal/2026-12-19_ete-long.md` |
| `monde_2d_hiver-vide-impulsion_ete300_hiver25_apport800_pop0.html` | été de 300 pas, hiver vide de 25 pas, apport 800, impulsion ; population 0 ; scènes d'une année et 50 pas, calées sur l'hiver | `journal/2026-12-19_ete300-hiver25.md` |
| `monde_2d_hiver-vide-impulsion_taux2_ete300_hiver25_apport800_pop0.html` | été 300, hiver 25, apport 800, impulsion, mutation ×2 (`--taux 2`) ; population 0 | `journal/2026-12-19_mutation-famine.md` |
| `monde_2d_hiver-vide-impulsion_ete300_premier1000_hiver25_apport800_pop0.html` | premier été de 1 000 pas, puis été 300 et hiver 25 (`--premier-ete 1000`) ; population 0 ; quatre scènes, dont le premier hiver | `journal/2026-12-19_premier-ete.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe5_hiver25_apport800_pop0.html` | été 300, hivers progressifs (5 pas la première année, +5 par an jusqu'à 25, `--rampe 5`), apport 800, impulsion ; population 0 ; quatre scènes, dont le premier hiver de 25 pas (hiver 5) | `journal/2026-12-19_hivers-progressifs.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart20_hiver25_apport800_pop0.html` | été 300, rampe lente (hiver de 20 pas la première année, +1 par an jusqu'à 25, `--rampe 1 --depart 20`), apport 800, impulsion ; population 0 ; quatre scènes, dont le premier hiver de 25 pas (hiver 6) | `journal/2026-12-19_rampe-lente.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart20_k4_hiver25_apport800_pop1.html` | rampe lente, k = 4 pas internes par pas du milieu (`--ticks 4`), impulsion ; population 1 (la première vivante) | `journal/2026-12-19_rythme-k.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart20_k2_hiver25_apport800_pop0.html` | rampe lente, k = 2 (`--ticks 2`) ; population 0 (la première vivante ; elle mange presque sans arrêt) | `journal/2026-12-19_rythme-k-suite.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart20_cerveau4_hiver25_apport800_pop0.html` | rampe lente, cerveau de 4 nœuds (`--cerveau 4`) ; population 0 ; graphe de transition à 2 cubes | `journal/2026-12-19_cerveau-4-5.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart20_cerveau5_hiver25_apport800_pop0.html` | rampe lente, cerveau de 5 nœuds (`--cerveau 5`) ; population 0 ; graphe de transition à 4 cubes | `journal/2026-12-19_cerveau-4-5.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart20_perception_hiver25_apport800_pop0.html` | rampe lente, arcs de perception −E, 0, +E (`--perception`) ; population 0 ; ligne e dans le tableau des poids | `journal/2026-12-20_perception-arcs.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart20_perception_relatif_hiver25_apport800_pop0.html` | rampe lente, arcs de perception, moteurs relatifs avancer, droite, gauche (`--perception --relatif`) ; population 0 (rythmée) ; cap dessiné sur chaque agent | `journal/2026-12-20_moteurs-relatifs.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart20_perception_relatif_hiver25_apport800_pop1.html` | rampe lente, arcs de perception, moteurs relatifs avancer, droite, gauche (`--perception --relatif`) ; population 1 (aveugle : mange à chaque pas, avance un pas sur deux) ; cap dessiné sur chaque agent | `journal/2026-12-20_moteurs-relatifs.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart20_perception_relatif_sources4r4_diffusion0.5_pourriture0.03_dechet0.5_toutmanger_sans-saisons_hiver25_apport400_pop0.html` | monde à 4 sources fixes (rayon 4, apport 400, diffusion 0,5, pourriture 0,03, déchet 0,5, tout manger), régime sans saisons, moteurs relatifs ; population 0 ; sources en cercles en tirets | `journal/2026-12-20_sources-diffusion.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart20_perception_sources4r4_diffusion0.5_pourriture0.03_dechet0.5_toutmanger_sans-saisons_hiver25_apport400_pop0.html` | monde à 4 sources fixes (rayon 4, apport 400, diffusion 0,5, pourriture 0,03, déchet 0,5, tout manger), régime sans saisons, directions absolues (contrôle) ; population 0 ; sources en cercles en tirets | `journal/2026-12-20_sources-diffusion.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart20_perception_relatif_sources1r8_diffusion0.5_pourriture0.03_dechet0.5_toutmanger_sans-saisons_hiver25_apport400_division50_6485pas_pop0.html` | une seule source (rayon 8, apport 400, diffusion 0,5, pourriture 0,03, déchet 0,5, tout manger), division à 50, 20 ans, régime sans saisons, moteurs relatifs ; population 0 | `journal/2026-12-20_source-unique.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart10_perception_relatif_sources1r8_diffusion0.5_pourriture0.03_toutmanger_sansdechet_hiver15_apport400_manger5_9435pas_pop0.html` | monde simplifié (une source de rayon 8, sans déchet, manger 5, division 100, hiver de 15 pas, 30 ans), régime saisons, moteurs relatifs ; population 0 | `journal/2026-12-20_monde-simplifie.md` |
| `monde_2d_hiver-vide-impulsion_ete300_rampe1_depart10_perception_relatif_sources1r8_diffusion0.5_pourriture0.03_toutmanger_sansdechet_hiver15_apport400_manger5_18885pas_pop0.html` | monde simplifié, **arrêt à la convergence** (60 ans), régime saisons, moteurs relatifs ; population 0 ; panneau « Convergence de l'expérience » | `journal/2026-12-20_arret-convergence.md` |
