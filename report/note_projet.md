---
title: "Recettes pour tous : un recommandeur de recettes équitable"
subtitle: "MIAD-EC133 Systèmes de recommandation · Projet de prototype (sujet libre) · Dr Evrard NGUEMEYOU"
author: "Adama DIOP, Marie Soukèye RWIYAMIRIRA, Khémesse DIOUF, Atou DIAGNE"
lang: fr
---

# 1. Problème et contexte

Une application mobile de recettes, basée à Dakar et à Ziguinchor, veut un fil « Pour vous » qui remplisse quatre exigences :

- être **précis** ;
- **exposer aussi les petits contributeurs et la longue traîne**, au lieu des seules recettes déjà très cuisinées ;
- ne **jamais proposer de porc ni d'alcool** à quelqu'un qui n'en cuisine pas ;
- bien servir les **nouveaux venus** et les **nouvelles recettes**.

Il n'existe pas de jeu public d'interactions culinaires sénégalais. Nous travaillons donc sur le jeu public Food.com et nous **transposons une méthode**, pas des goûts.

Nous comparons six modèles : aléatoire, popularité, item-kNN, ALS implicite, contenu TF-IDF et hybride. Le protocole est temporel. Nous mesurons la précision, le biais de popularité et l'équité des deux côtés, utilisateurs et fournisseurs de recettes. Nous corrigeons ensuite le biais par re-classement et nous chiffrons ce que coûte cette correction.

Les questions de recherche et les hypothèses partent du document de cadrage du projet fourni au groupe. Nous les avons reformulées pour qu'elles soient testables (fichier `report/questions_hypotheses.md`).

| | Question (résumé) | Réponse en |
|---|---|---|
| Q1 | Les modèles personnalisés font-ils mieux que la popularité, et l'hybride mieux que le meilleur collaboratif ? | § 5 |
| Q2 | Quel biais de popularité chaque modèle introduit-il ? | § 6.1 |
| Q3 | Les petits contributeurs et l'étiquette `african` sont-ils exposés en proportion de leur part du catalogue ? Que coûte un re-classement ? | § 6.1, 6.3 |
| Q4 | Les utilisateurs peu actifs sont-ils moins bien servis ? | § 6.2 |
| Q5 | Pour un utilisateur qui ne cuisine ni porc ni alcool, combien de recommandations en contiennent, et que coûte un filtre ? | § 6.4 |
| Q6 | Comment faire découvrir une recette nouvelle, sans interaction ? | § 6.5 |

Hypothèses à tester :

- **H1** : la popularité est difficile à battre, mais c'est le modèle le plus biaisé.
- **H2** : le contenu est faible en liste générale, mais il fait mieux que le hasard sur les nouveautés.
- **H3** : le re-classement augmente la traîne pour une perte de NDCG@10 d'au plus 5 %.
- **H4** : il existe un écart de qualité entre utilisateurs actifs et peu actifs.

# 2. Données et statistiques

**Source.** Nous utilisons le jeu *Food.com Recipes and Interactions* (Kaggle, Shuyang Li ; Majumder et al., 2019). Il contient 231 637 recettes de 27 926 contributeurs, et 1 132 367 avis de 226 570 utilisateurs, datés du 25/01/2000 au 20/12/2018. Nous n'utilisons que deux fichiers : `RAW_recipes.csv` (nom, contributeur, date, étiquettes, ingrédients) et `RAW_interactions.csv` (utilisateur, recette, date, note). La licence affichée par Kaggle est « Data files © Original Authors » : les données ne sont pas redistribuées.

**Préparation.** Elle se fait en quatre étapes :

1. retrait des doublons (aucun dans cette version) ;
2. k-core itératif : au moins 10 avis par utilisateur et au moins 5 par recette ;
3. tirage aléatoire de 8 000 utilisateurs (graine 42) ;
4. réindexation des utilisateurs et des recettes.

**Écart au cadrage (décision D2).** Le cadrage proposait un k-core 10/20. Avec ce seuil, il ne restait que 5 437 utilisateurs et 3 905 recettes, qui avaient toutes au moins 20 avis : le tirage de 8 000 utilisateurs n'avait pas lieu, et la longue traîne, au cœur du sujet, disparaissait. Nous avons fixé trois critères **avant de regarder le moindre modèle** :

- un catalogue d'au moins environ 10 000 recettes ;
- 8 000 utilisateurs disponibles ;
- un calcul faisable sur un portable.

Seuls les seuils 3 et 5 remplissent les deux premiers. Avec le seuil 3, 22,8 % des recettes de l'échantillon auraient moins de 3 avis, contre 0,6 % avec le seuil 5. Nous avons retenu 5.

| Statistique (échantillon) | Valeur |
|---|---|
| Utilisateurs / recettes / avis | 8 000 / 37 939 / 416 778 |
| Densité / parcimonie | 0,00137 / 0,99863 |
| Notes ≥ 4 (jeu brut) | 93,7 % (88,6 %) |
| Notes 0, avis sans étoiles (jeu brut) | 2,0 % (5,4 %) |
| Part des avis des 10 % de recettes les plus cuisinées | 40,4 % (20 % des recettes → 54 %) |
| Gini de la popularité (jeu brut) | 0,453 (0,630) |
| Avis par utilisateur, quantiles 10 / 50 / 90 / 99 % | 11 / 21 / 98 / 571 |
| Recettes de petits contributeurs (au plus 2 recettes au catalogue) | 12,5 % (5 629 contributeurs) |
| Recettes `african` | 504 (1,33 % du catalogue, 1,14 % des avis) |
| Recettes marquées porc / alcool / l'un des deux | 11,8 % / 9,4 % / 20,1 % |

![Figure 1 : répartition des notes et concentration de la popularité (échantillon)](../resultats/fig_exploration.png)

*Figure 1 : répartition des notes et courbe de concentration (`resultats/fig_exploration.png`).*

**Ce qu'il faut retenir.**

- **Les notes sont très positives.** Dire « pertinent = note ≥ 4 » revient donc presque à un signal implicite « a cuisiné la recette » : c'est un biais de sélection (séance 1).
- **Les notes 0 restent des interactions.** À l'entraînement, elles comptent comme « cuisiné » ; au test, elles ne sont jamais pertinentes.
- **L'étiquette suivie est `african` (décision D3).** C'est l'étiquette parente de Food.com. Parmi les 264 recettes `african` du catalogue qui portent une étiquette de pays, les marocaines (158) et sud-africaines (52) dominent ; 240 n'en portent aucune. C'est donc un **indicateur de diversité culinaire**, vu par une plateforme américaine, et non une mesure de cuisine sénégalaise.
- **Les plats ouest-africains sont quasi absents.** Dans les noms du jeu brut, on trouve 15 « senegal », 7 « jollof », 6 « yassa », 5 « mafe » et 0 « thieb ». Nous retenons ce constat comme exemple qualitatif, pas comme métrique.

**Repérage du porc et de l'alcool.** Il se fait par mots-clés d'ingrédients, en mots entiers. Des exclusions sont fixées avant l'audit : vinaigres de vin, `apple cider`, extraits et arômes, bacon de dinde… Sans ces exclusions, 24,1 % du catalogue serait marqué, contre 20,1 % avec.

Un audit de 50 recettes marquées, tirées au hasard, ne trouve **aucun faux positif** (IC de Wilson à 95 % : 0 à 7,1 %), mais 4 cas ambigus : salami, kielbasa, pepperoni et sauce à la vodka. Deux limites : l'audit mesure la précision, pas les oublis ; et son classement a été fait par l'assistant IA, puis doit être relu par le groupe (`report/audit_porc_alcool.csv`).

# 3. Protocole d'évaluation

1. **Découpage temporel par utilisateur** (séance 5). Pour chaque utilisateur, les 20 % d'avis les plus récents forment le test ; dans le reste, les 10 % les plus récents forment la validation. Les dates sont à la journée : si la coupure tombe au milieu d'une journée, tous les avis de ce jour passent du côté récent. On obtient 295 135 / 35 683 / 85 960 avis, soit 70,8 / 8,6 / 20,6 %. Ce choix a un coût : 311 utilisateurs ont plus de 30 % de test, et 15 n'ont plus aucun historique.
2. **Contrôle anti-fuite.** Un `assert` vérifie, pour chaque utilisateur, que la dernière date d'entraînement est strictement antérieure à la première date de validation, ou de test. Aucune fuite sur 7 966 et 7 985 utilisateurs. La popularité, les similarités, les profils et les facteurs sont toujours appris sur la seule partie passée.
3. **Pertinent** = recette du test notée au moins 4. Sont évalués les utilisateurs qui ont un historique et au moins une recette pertinente : 7 631 en validation, 7 930 en test.
4. **Pas de négatifs échantillonnés.** On classe tout le catalogue non vu (37 939 recettes), en retirant les recettes déjà cuisinées. C'est pourquoi les valeurs absolues de NDCG sont faibles.
5. **Réglages sur la validation uniquement.** Ensuite, chaque modèle est réentraîné sur entraînement + validation et mesuré **une seule fois** sur le test. Toutes les analyses suivantes réutilisent ces listes de test.
6. **Mesures.** P@10, R@10, NDCG@10 (mesure principale), MRR@10, MAP@10, couverture, popularité moyenne (ARP), part de longue traîne (APLT, hors des 20 % de recettes les plus cuisinées), nouveauté, diversité, Gini de l'exposition, ratio d'exposition de groupes, écart entre tiers d'activité et taux de violation.
7. **Significativité.** Pour comparer deux modèles, on prend la différence de NDCG@10 **appariée** par utilisateur et son IC à 95 % par bootstrap (1 000 tirages d'utilisateurs). Une différence est jugée significative si son IC exclut 0.
8. **Vérifications à la main** (des `assert` dans le notebook) :
   - exemple de Mamadou : NDCG@5 = 0,498 et 0,765 ;
   - exemple de cosinus avec réduction : 0,577 puis 0,043 ;
   - exemple d'exposition : 0,117 et ratio 0,587 ;
   - exemple d'Ibrahima : A, B, D devient A, C, B ;
   - Gini, mesures de liste, coût de l'ALS qui ne remonte jamais, et largeur du bootstrap.
9. **Reproductibilité.** Graine 42, versions affichées, réglages sauvegardés dans `resultats/parametres.json`. L'exécution complète prend environ 14 minutes.

# 4. Modèles et réglages

Tous les modèles sont écrits à la main avec numpy et scipy, sans bibliothèque de recommandation. Un moteur commun calcule les scores par paquets de 200 à 500 utilisateurs, retire les recettes vues et garde les K meilleures. Aucune matrice dense utilisateurs × recettes, ni recettes × recettes, n'est construite.

- **M0 Aléatoire.** Score tiré au hasard : c'est le plancher.
- **M1 Popularité.** score(i) = nombre d'utilisateurs ayant cuisiné i à l'entraînement.
- **M2 Item-kNN** (séance 2).
  - Similarité : cosinus binaire |U_i ∩ U_j| / (√|U_i| √|U_j|), réduit par n/(n+λ).
  - Score : somme des similarités avec les recettes de l'utilisateur parmi les k voisins.
  - Calcul par blocs de 500 recettes, en ne gardant que les 100 meilleurs voisins de chaque recette.
- **M3 ALS implicite** (Hu, Koren, Volinsky, 2008).
  - Confiance : c = 1 + α sur les cases observées.
  - Mise à jour : x_u = (YᵀY + Yᵀ(C_u − I)Y + λI)⁻¹ YᵀC_u p_u, puis la même chose pour les recettes, sur 8 itérations.
  - Implémentation : le terme Yᵀ(C_u − I)Y est calculé pour tous les utilisateurs d'un coup, par un produit « matrice creuse × matrice des y_i y_iᵀ aplatis ».
- **M4 Contenu TF-IDF** (TP 4).
  - Document d'une recette : étiquettes, ingrédients et mots du nom, soit 17 302 termes.
  - Poids : tf × log₁₀(N/df), lignes normées.
  - Profil : somme normée des recettes aimées.
  - **Le piège des étiquettes courantes** : `preparation` (idf 0,001, dans 37 879 recettes) ou `time-to-make` ne distinguent rien. Ce sont les termes rares qui dominent le profil.
- **M5 Hybride** (séance 4).
  - Scores min-max par utilisateur.
  - Score = α · CF + (1 − α) · contenu.
  - Commutation : contenu seul pour les recettes de popularité < τ.
  - Le CF utilisé est le meilleur entre kNN et ALS en validation.

| Modèle | Grille (fixée par le cadrage) | Retenu | NDCG@10 en validation |
|---|---|---|---|
| Popularité | – | – | 0,0124 |
| Item-kNN | k ∈ {20, 50, 100}, λ ∈ {0, 25} | k = 100, λ = 25 | 0,0120 (0,0041 sans réduction) |
| ALS | k = 32, λ ∈ {10, 50}, α ∈ {1, 10} | λ = 50, α = 10 | 0,0135 |
| Contenu | – | – | 0,0019 |
| Hybride | α ∈ {0 ; 0,3 ; 0,5 ; 0,7 ; 0,9 ; 1}, τ ∈ {0, 3} | ALS, α = 0,7, τ = 0 | 0,0136 |

**Lecture des réglages.**

- La réduction λ = 25 multiplie environ par 3 le NDCG du kNN : les similarités fondées sur un ou deux utilisateurs communs sont du bruit.
- Le meilleur k (100) est au bord de la grille : une grille plus large pourrait encore améliorer le kNN.
- La commutation τ = 3 dégrade la liste générale (0,0101 au mieux). Elle est faite pour les nouveautés (§ 6.5).

# 5. Résultats sur le test (Q1)

| Modèle | P@10 | R@10 | NDCG@10 | MRR@10 | MAP@10 | Couverture | APLT | Gini expo. | Nouveauté | Diversité |
|---|---|---|---|---|---|---|---|---|---|---|
| Aléatoire | 0,0003 | 0,0002 | 0,0004 | 0,0009 | 0,0001 | 0,879 | 0,800 | 0,377 | 10,12 | 0,976 |
| Popularité | 0,0123 | 0,0215 | 0,0186 | 0,0357 | 0,0078 | 0,001 | 0,000 | 1,000 | 4,24 | 0,949 |
| Item-kNN | 0,0117 | 0,0184 | 0,0177 | 0,0360 | 0,0079 | 0,248 | 0,151 | 0,961 | 6,00 | 0,955 |
| ALS | 0,0132 | 0,0221 | 0,0210 | 0,0436 | 0,0095 | 0,025 | 0,001 | 0,998 | 4,99 | 0,946 |
| Contenu | 0,0018 | 0,0029 | 0,0025 | 0,0045 | 0,0011 | 0,259 | 0,633 | 0,932 | 9,68 | 0,757 |
| **Hybride** | **0,0136** | **0,0230** | **0,0212** | 0,0422 | 0,0094 | 0,038 | 0,003 | 0,997 | 5,14 | 0,926 |

*Source : `resultats/tableau_test.csv` ; 7 930 utilisateurs.*

| Comparaison (NDCG@10) | Écart | IC à 95 % | Écart relatif | Significatif |
|---|---|---|---|---|
| ALS − popularité | +0,00250 | [+0,00108 ; +0,00390] | +13,5 % | oui |
| Hybride − popularité | +0,00263 | [+0,00121 ; +0,00407] | +14,2 % | oui |
| Item-kNN − popularité | −0,00086 | [−0,00226 ; +0,00047] | −4,6 % | non |
| Contenu − popularité | −0,01600 | [−0,01762 ; −0,01450] | −86,3 % | oui (en dessous) |
| Hybride − ALS | +0,00013 | [−0,00063 ; +0,00083] | +0,6 % | non |
| Contenu − ALS | −0,01850 | [−0,02016 ; −0,01697] | −87,9 % | oui (en dessous) |

**Réponse à Q1.**

- **L'ALS et l'hybride battent significativement la popularité**, d'environ 14 %.
- **Le kNN n'en est pas distinguable**, et le contenu est très en dessous.
- **L'hybride ne fait pas significativement mieux que l'ALS** : l'apport du contenu à la liste générale n'est pas démontré.

**H1 est confirmée.**

- *Volet précision* : le kNN et le contenu ne dépassent pas la popularité.
- *Volet biais* : la popularité a l'APLT la plus faible (0) et le Gini d'exposition le plus élevé (1,000) des modèles non aléatoires.

Ce résultat rejoint Ferrari Dacrema et al. (2019) : des références simples, bien réglées, restent difficiles à battre.

# 6. Biais et équité

## 6.1 Biais de popularité et exposition des groupes (Q2, Q3)

| Modèle | ARP | APLT | Couverture | Ratio expo. petits contributeurs | Ratio expo. `african` | Violation porc/alcool |
|---|---|---|---|---|---|---|
| Aléatoire | 8,7 | 0,800 | 0,879 | 0,99 | 1,05 | 21,1 % |
| Popularité | 426,6 | 0,000 | 0,001 | 0,67 | 0,00 | 10,0 % |
| Item-kNN | 242,6 | 0,151 | 0,248 | 0,72 | 0,47 | 9,8 % |
| ALS | 291,9 | 0,001 | 0,025 | 1,10 | 0,14 | 3,3 % |
| Contenu | 14,2 | 0,633 | 0,259 | 0,94 | 0,16 | 1,0 % |
| Hybride | 273,7 | 0,003 | 0,038 | 0,96 | 0,24 | 1,4 % |

**Lecture du tableau.**

- **Les modèles les plus précis sont les plus concentrés.** La popularité, l'ALS et l'hybride proposent presque uniquement des recettes de la tête : APLT d'au plus 0,003 et couverture d'au plus 3,8 %.
- **Le kNN est le meilleur compromis** : 15 % de traîne et un quart du catalogue couvert, pour une précision proche de la popularité.
- **Petits contributeurs.** Leur exposition est quasi proportionnelle pour l'ALS et l'hybride (ratio 1,10 et 0,96). Elle ne l'est pas pour la popularité (0,67) ni pour le kNN (0,72).
- **Recettes `african`.** Elles sont **sous-exposées par tous les modèles non aléatoires** : ratio de 0 à 0,47, alors que 1 serait proportionnel. Elles sont aussi rares dans les historiques.

## 6.2 Utilisateurs peu et très actifs (Q4)

| Modèle | NDCG@10 tiers peu actif | NDCG@10 tiers très actif | Écart | IC à 95 % |
|---|---|---|---|---|
| Popularité | 0,015 | 0,023 | +54 % | [+29 % ; +86 %] |
| Item-kNN | 0,012 | 0,025 | +109 % | [+65 % ; +168 %] |
| ALS | 0,016 | 0,028 | +70 % | [+40 % ; +111 %] |
| Contenu | 0,003 | 0,003 | +7 % | [−33 % ; +87 %] |
| Hybride | 0,017 | 0,027 | +58 % | [+31 % ; +95 %] |

**H4 est confirmée** pour le kNN, l'ALS et l'hybride : les utilisateurs très actifs sont nettement mieux servis. Le kNN est le plus inégal, car il dépend directement de la taille de l'historique. Pour le contenu, l'écart n'est pas significatif.

## 6.3 Correction par re-classement et son prix (Q3, H3)

**Méthode** (séance 5, Abdollahpouri et al.). On prend les 100 meilleures candidates de l'hybride, avec des scores ramenés entre 0 et 1, puis on remplit la liste place par place :

> score final = (1 − λ) × score + λ × goût(catégorie) × (1 − part de la catégorie déjà dans la liste)

Le goût de l'utilisateur pour une catégorie est lissé par Laplace.

**Choix de λ.** La règle était fixée avant le test : le plus grand λ de {0 ; 0,2 ; 0,4 ; 0,6 ; 0,8} qui perd au plus 5 % de NDCG@10 en validation.

- **Traîne** : λ = 0,4 (perte de 3,2 % en validation, contre 6,4 % à λ = 0,6).
- **Petits contributeurs** : λ = 0,8 (perte de 3,1 %).

| Liste (test) | NDCG@10 | Prix [IC à 95 %] | APLT | Couverture | Ratio petits contrib. | Ratio `african` | Écart actifs/peu actifs |
|---|---|---|---|---|---|---|---|
| Hybride sans correction | 0,0212 | – | 0,003 | 3,9 % | 0,96 | 0,24 | +58 % |
| + re-classement traîne (λ = 0,4) | 0,0206 | −2,8 % [−4,1 ; −1,6] | 0,087 | 10,0 % | 0,96 | 0,25 | +56 % |
| + re-classement petits contributeurs (λ = 0,8) | 0,0212 | +0,0 % [−2,3 ; +2,6] | 0,004 | 4,0 % | 1,70 | 0,22 | +61 % |

*Source : `resultats/tableau_equite.csv`.*

![Figure 2 : compromis NDCG@10 / exposition selon λ (test)](../resultats/fig_pareto.png)

*Figure 2 : courbe de Pareto selon λ (`resultats/fig_pareto.png`).*

**H3 est confirmée pour les deux catégories.**

- **Vers la traîne**, la part de traîne est multipliée par environ 28 et la couverture par 2,6, pour une perte de 2,8 %, significative mais modérée.
- **Vers les petits contributeurs**, leur exposition passe de 0,96 à 1,70 sans perte mesurable.

**Limite importante.** Aucune des deux corrections ne remonte les recettes `african`, et l'écart entre utilisateurs actifs et peu actifs ne change pas. Corriger un biais ne corrige pas les autres : il faudrait un re-classement dédié, avec une catégorie `african`.

## 6.4 Filtre dur des contraintes alimentaires (Q5)

Le groupe concerné compte 168 utilisateurs du test : leur historique d'entraînement contient au moins 15 recettes, dont aucune n'est marquée porc ou alcool.

- **Sans filtre**, 1,4 % des recettes proposées par l'hybride en contiennent (10 % pour la popularité, 21 % pour le hasard), et 13,7 % de ces utilisateurs reçoivent au moins une violation.
- **Avec le filtre** (recettes marquées retirées avant le classement), les violations tombent à 0, et le NDCG@10 ne change **pour aucun utilisateur** (0,0285 avant et après). Les recettes retirées n'étaient jamais pertinentes pour eux.

Sur un groupe aussi petit, l'intervalle de confiance est dégénéré : ce prix nul ne garantit pas un prix nul sur d'autres utilisateurs. Surtout, ce groupe est **constaté** à partir des ingrédients, jamais déduit d'une croyance. En production, la contrainte doit être **déclarée** par l'utilisateur (§ 8).

## 6.5 Démarrage à froid : l'étagère Nouveautés (Q6)

On considère comme nouvelles les 10 % de recettes publiées le plus tard : 3 794 recettes, publiées à partir du 25/02/2009. Elles perdent leurs interactions d'entraînement. L'étagère ne classe que ces recettes, pour 1 461 utilisateurs qui ont au moins une nouveauté pertinente dans le test.

| Modèle | Précision@5 | Rappel@5 |
|---|---|---|
| Aléatoire | 0,0012 | 0,0010 |
| Item-kNN | 0,0018 | 0,0009 |
| Contenu | 0,0068 | 0,0118 |
| Hybride avec commutation (τ = 3) | 0,0068 | 0,0118 |

**Lecture.**

- **Le contenu fait significativement mieux que le hasard** : +0,0056 de précision@5, IC [+0,0034 ; +0,0081]. Avec le § 5, **H2 est confirmée**.
- **Le kNN est sans information** : aucune nouveauté n'a de voisin, donc ses scores sont tous nuls.
- **L'hybride avec commutation donne exactement le contenu.** La pondération seule noierait les nouveautés, car leur score collaboratif vaut 0 (séance 4). Pour une application qui publie chaque semaine des recettes locales, cette étagère de contenu est la bonne porte d'entrée.

# 7. Démonstration

**Méthode.** Trois utilisateurs réels du test ont été choisis selon leur activité d'entraînement : 10e centile (9 recettes), médiane (16 recettes) et 95e centile (148 recettes). Pour chacun, le notebook (section 11) affiche trois recettes par modèle, avec une explication lisible :

| Modèle | Exemple d'explication produite |
|---|---|
| Popularité | « recette parmi les plus cuisinées (590 utilisateurs) » |
| Item-kNN | « parce que vous avez cuisiné « banana banana bread » » (la recette de l'historique la plus similaire) |
| Contenu | « parce que vous aimez : banana, bananas, quick-breads » (termes du profil qui pèsent le plus dans la recette) |
| Hybride re-classé | la recette est marquée « traîne » ou « tête » |

**Ce que montre la démonstration.**

- **La popularité propose les mêmes recettes à tous.** Les mijotés (`crock pot`) les plus cuisinés reviennent pour chacun des trois utilisateurs.
- **Le kNN et le contenu personnalisent visiblement.** Par exemple, ils proposent des recettes de banane pour l'utilisateur du 10e centile, et des champignons ou du basilic pour l'utilisateur médian.
- **Aucune des 36 recettes montrées n'est pertinente au test.** Il faut le dire honnêtement : c'est l'illustration concrète des faibles valeurs absolues de NDCG.

**Un cas où le re-classement change la liste.** Le re-classement vers la traîne modifie la liste de 38,7 % des utilisateurs. Pour l'utilisateur modifié le plus proche de l'activité médiane (16 recettes), il fait entrer « homemade baked tortilla chips », une recette de la traîne, au rang 5. Les recettes suivantes descendent d'un rang, et la dernière du top 10 sort de la liste. La liste reste presque la même pour l'utilisateur, mais une recette moins connue obtient de la visibilité.

# 8. Limites, test A/B et loi n° 2008-12

**Limites.**

- **Des données américaines (2000-2018).** Nous transposons une méthode, pas des goûts. Au Sénégal changeraient :
  - les étiquettes locales (thiéboudienne, yassa, mafé) ;
  - les langues (français, wolof, pulaar) ;
  - la saisonnalité (Tabaski, Korité) ;
  - les prix et la disponibilité des ingrédients ;
  - une connexion mobile variable : il faudrait calculer les similarités la nuit.
- **Des notes très positives**, donc un biais de sélection.
- **Des dates à la journée.**
- **Un échantillon de 8 000 utilisateurs** après un k-core 10/5 : les recettes à moins de 5 avis sont exclues.
- **Un repérage porc/alcool par mots-clés** : les oublis ne sont pas mesurés, et il n'existe aucune donnée de régime déclaré.
- **Une évaluation hors ligne.** Elle ne voit ni ce que le système n'a jamais montré (biais d'exposition), ni la satisfaction réelle.
- **Un enjeu de santé.** Des recommandations de recettes touchent aux allergies et aux régimes.
- **Aucun modèle ne gagne partout.** L'ALS ou l'hybride conviennent au fil « Pour vous », le kNN ou le re-classement à une rubrique « Découvrir », le contenu aux nouveautés.

**Test A/B proposé.**

- **Groupes** : A = hybride sans correction ; B = hybride re-classé vers la traîne.
- **Mesure principale, fixée à l'avance** : part des recettes cuisinées ou enregistrées après affichage.
- **Mesures de garde** : désabonnements, clics sur la traîne.
- **Taille d'échantillon** : n = 2(z₁₋α/₂ + z₁₋β)² p̄(1 − p̄)/δ². Pour un taux de 4,2 %, une hausse de 0,6 point, α = 5 % et une puissance de 80 %, il faut **18 740 utilisateurs par groupe**.
- **Test de deux proportions** : avec 420/10 000 contre 480/10 000, on obtient z = 2,05 et p = 0,041 (exemple de la séance 5).
- **Organisation** : la durée et le critère d'arrêt sont fixés avant de commencer, en fonction du nombre d'utilisateurs actifs de l'application.

**Loi n° 2008-12 du 25 janvier 2008 sur la protection des données à caractère personnel.**

- **Pour ce projet** : nous utilisons le jeu public tel quel, sans réidentification, et le groupe ne collecte aucune donnée.
- **Pour une vraie application** : finalité claire, minimisation des données, consentement, information des utilisateurs et déclaration auprès de la CDP.
- **Données sensibles** : la religion, la santé ou l'origine ne doivent jamais être déduites des recettes cuisinées. Nos utilisateurs « sans porc ni alcool » sont un constat sur des ingrédients, utilisé pour évaluer. En production, on n'utilise que des **contraintes déclarées** (« sans porc », « sans alcool », allergies).

# 9. Perspectives et déclaration d'usage de l'IA

**Perspectives.**

- élargir la grille du kNN, dont le meilleur k est au bord ;
- ajouter une catégorie `african` au re-classement, ou un quota d'exposition ;
- combiner le re-classement et le filtre ;
- tester BPR ou EASE comme modèles complémentaires ;
- construire des étiquettes locales sénégalaises et un jeu d'interactions collecté avec consentement ;
- mener le test A/B décrit ci-dessus.

**Déclaration d'usage de l'IA.** Le code du notebook, le README, cette note et le plan de soutenance ont été rédigés par l'assistant **Claude Code** (Anthropic), à la demande du groupe et sous sa supervision, micro-tâche par micro-tâche. Le journal des commits décrit chaque étape. Les choix de protocole qui s'écartent du cadrage sont tracés dans `report/decisions.md` (D1 à D3), et les questions et hypothèses dans `report/questions_hypotheses.md`.

Deux éléments relèvent particulièrement de l'IA et doivent être relus par le groupe :

- la classification manuelle de l'audit porc/alcool ;
- la reformulation des questions et des hypothèses.

Tous les chiffres de cette note proviennent de l'exécution du notebook sur les données réelles. Aucun n'a été saisi à la main. Chaque membre du groupe doit pouvoir expliquer l'ensemble du code.

# Références

- Majumder B. P., Li S., Ni J., McAuley J. (2019). *Generating Personalized Recipes from Historical User Preferences*. EMNLP 2019.
- Hu Y., Koren Y., Volinsky C. (2008). *Collaborative Filtering for Implicit Feedback Datasets*. ICDM 2008.
- Abdollahpouri H., Burke R., Mobasher B. (2019). *Managing Popularity Bias in Recommender Systems with Personalized Re-ranking*. FLAIRS 2019.
- Ekstrand M. D., Das A., Burke R., Diaz F. (2022). *Fairness in Information Access Systems*. Foundations and Trends in Information Retrieval.
- Ferrari Dacrema M., Cremonesi P., Jannach D. (2019). *Are We Really Making Much Progress? A Worrying Analysis of Recent Neural Recommendation Approaches*. RecSys 2019.
- Järvelin K., Kekäläinen J. (2002). *Cumulated Gain-Based Evaluation of IR Techniques*. ACM TOIS.
- Kohavi R., Tang D., Xu Y. (2020). *Trustworthy Online Controlled Experiments*. Cambridge University Press.
- République du Sénégal. Loi n° 2008-12 du 25 janvier 2008 portant sur la protection des données à caractère personnel.
