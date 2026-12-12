# Journal des décisions du projet

Chaque décision qui s'écarte du document de cadrage du projet (`cahier_des_charges.md`) ou de la fiche de proposition est notée ici, avec sa raison et les chiffres qui la justifient. Les chiffres proviennent du notebook (données réelles). Ce journal sert à rédiger la note (sections « Données » et « Protocole ») et le README.

## D1. Python 3.12 seulement (tâche 1)

- **Cadrage** : Python 3.11 ou 3.12.
- **Décision** : Python 3.12 seulement.
- **Raison** : les versions figées dans `requirements.txt` (numpy 2.5.5, scipy 1.18.1, contourpy 1.4.0, soupsieve 4.1.4) n'existent pas pour Python 3.11.
- **À reporter dans** : README (prérequis).

## D2. k-core 10/5 au lieu de 10/20 (tâche 6b)

- **Cadrage** : au moins 10 interactions par utilisateur et au moins 20 par recette, puis échantillon de 8 000 utilisateurs.
- **Constat** : avec 10/20, il ne reste que 5 437 utilisateurs (le tirage de 8 000 n'a pas lieu) et 3 905 recettes, qui ont toutes au moins 20 avis. La longue traîne, au cœur de la question d'équité, est en grande partie écartée.
- **Critères fixés avant de regarder la moindre performance de modèle** : (1) catalogue d'environ 10 000 recettes ou plus ; (2) 8 000 utilisateurs disponibles ; (3) calcul faisable sur un portable, l'item-kNN étant calculé par blocs.
- **Effectifs mesurés** (au moins 10 avis par utilisateur, puis tirage de 8 000 utilisateurs, graine 42) :

| Seuil par recette | Utilisateurs disponibles | Utilisateurs retenus | Recettes | Avis | Densité | Recettes < 3 avis | Petits contributeurs |
|---|---|---|---|---|---|---|---|
| ≥ 3  | 10 721 | 8 000 | 71 994 | 463 005 | 0,0008 | 22,8 % | 11,5 % |
| **≥ 5**  | **9 409** | **8 000** | **37 939** | **416 778** | **0,0014** | **0,6 %** | **12,5 %** |
| ≥ 10 | 7 452 | 7 452 | 12 911 | 311 389 | 0,0032 | 0 % | 17,6 % |
| ≥ 20 (cadrage) | 5 437 | 5 437 | 3 905 | 176 140 | 0,0083 | 0 % | 28,6 % |

- **Coût estimé de l'item-kNN** (mesuré à part, sur toutes les interactions de l'échantillon, donc un majorant) :

| Seuil par recette | Paires co-cuisinées (XᵀX) | XᵀX creux complet | Bloc dense de 1 000 recettes | 100 voisins par recette | Temps de XᵀX par blocs |
|---|---|---|---|---|---|
| ≥ 3 | 197 M | 2,4 Go | 576 Mo | 58 Mo | 41 s |
| **≥ 5** | **122 M** | **1,5 Go** | **304 Mo** | **30 Mo** | **14 s** |
| ≥ 10 | 38 M | 0,45 Go | 103 Mo | 10 Mo | 3 s |
| ≥ 20 | 8 M | 0,10 Go | 31 Mo | 3 Mo | 0,5 s |

- **Décision** : k-core **10/5** (`CFG["min_recipe_interactions"] = 5`), puis tirage de 8 000 utilisateurs.
- **Raison** :
  - seuls les seuils 3 et 5 remplissent les deux premiers critères ;
  - avec 5, presque toutes les recettes restent apprenables par les modèles collaboratifs (0,6 % ont moins de 3 avis, contre 22,8 % avec 3) ;
  - le coût est environ trois fois plus faible qu'avec 3, à condition de calculer le kNN par blocs de recettes en ne gardant que les 100 meilleurs voisins, et de scorer les utilisateurs par paquets.
- **Conséquences à écrire dans la note** :
  - les effectifs annoncés sont 8 000 utilisateurs et 37 939 recettes (et non « 8 000 utilisateurs » au sens du k-core 10/20) ;
  - « petit contributeur » (au plus 2 recettes dans le catalogue retenu) dépend de la taille du catalogue : sa part passe de 28,6 % (seuil 20) à 12,5 % (seuil 5) ;
  - après le tirage, quelques recettes n'ont plus que 1 ou 2 avis : c'est la vraie longue traîne de l'échantillon.
- **À reporter dans** : note (sections 2 « Données » et 3 « Protocole », comme un écart assumé au document de cadrage) ; README (méthode, limites).
- **Source dans le notebook** : section 1b, tableau de sensibilité du seuil.

## D3. Étiquette suivie : `african` (tâche 8)

- **Cadrage** : étiquette suivie « par défaut african » (Q3), à confirmer après comptage.
- **Constat** (données réelles, catalogue de 37 939 recettes) :
  - `african` est l'étiquette parente de Food.com : toute recette marquée par un pays d'Afrique (`moroccan`, `south-african`, `egyptian`, `ethiopian`, `libyan`, `nigerian`, `sudanese`, `somalian`, `angolan`, `congolese`) la porte aussi. Il n'existe ni étiquette « ouest-africaine », ni « sénégalaise », ni « maghrébine ».
  - `african` : 2 851 recettes dans le jeu brut ; 504 dans le catalogue (1,33 %), 4 739 avis de l'échantillon (1,14 %), 1 520 utilisateurs en ont cuisiné, 192 contributeurs.
  - Étiquettes de pays dans le catalogue : `moroccan` 158, `south-african` 52, `egyptian` 39, `ethiopian` 11, `libyan` 7, `nigerian` 4, `sudanese` 4, `somalian` 3, `angolan` 0, `congolese` 0 ; 240 recettes `african` ne portent aucune étiquette de pays.
- **Décision** : cible = `african` (`CFG["tracked_tag"]`). C'est le seul groupe assez grand (504 recettes, 192 contributeurs) pour un ratio d'exposition stable ; les sous-groupes de pays font de 0 à 158 recettes.
- **Précisions à reprendre dans la note** :
  1. **Ce que mesure l'étiquette.** Parmi les 264 recettes `african` du catalogue qui portent une étiquette de pays, les marocaines (158) et sud-africaines (52) dominent, telles que les publie une plateforme américaine. `african` est donc un **indicateur de diversité culinaire**, pas une mesure de cuisine sénégalaise.
  2. **Statut du signal 1,33 % / 1,14 %.** Les recettes `african` pèsent 1,33 % du catalogue mais reçoivent 1,14 % des avis. Ce constat est **descriptif**, sans intervalle de confiance : il ne prouve aucune sous-exposition. Q3 y répondra avec l'exposition produite par les modèles (sections 7 et 8).
  3. **Plats ouest-africains quasi absents.** Noms de recettes du jeu brut (231 637 recettes) : `senegal` 15, `jollof` 7, `yassa` 6, `mafe` 5, `suya` 4, `fufu` 2, `egusi` 2, `thieb`/`ceebu` (thiéboudienne) 0. C'est un **exemple qualitatif** pour la note et la section « Transposition au Sénégal » (étiquettes locales nécessaires), **pas une métrique**.
- **À reporter dans** : note (sections 2 « Données », 6 « Biais et équité », 8 « Limites » et « Transposition ») ; README (limites).
- **Source dans le notebook** : section 2, sous-section « Étiquette suivie ».
