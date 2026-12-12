# Recettes pour tous : un recommandeur de recettes équitable pour une application sénégalaise

MIAD-EC133 Systèmes de recommandation · Projet de prototype (sujet libre) · Groupe de 4 · Dr Evrard NGUEMEYOU

Ce document contient : (0) la fiche de proposition à envoyer, (1) le problème, (2) les données, (3) le protocole, (4) les modèles et leurs formules, (5) les mesures avec calculs à la main, (6) la correction du biais et son prix, (7) la démonstration, (8) les limites, le test A/B et la loi n° 2008-12, (9) le plan de travail à quatre, (10) la note et la soutenance. Le code complet est dans le notebook joint (projet_reco_recettes.ipynb).

# 0. Fiche de proposition (demi-page, à envoyer avant la veille de la séance 6)

**Titre.** Recettes pour tous : un recommandeur de recettes équitable pour une application de cuisine sénégalaise.

**Groupe.** \[Noms des 4 membres\]

**Problème.** Une application de recettes basée à Ziguinchor et Dakar (cas proche du TD 5) veut : (a) une page d'accueil « Pour vous » précise ; (b) exposer aussi les recettes des petits contributeurs et des cuisines peu représentées, au lieu de ne montrer que les recettes déjà très cuisinées ; (c) ne jamais proposer de porc ou d'alcool à un utilisateur qui n'en cuisine jamais ; (d) servir aussi bien les utilisateurs peu actifs que les habitués.

**Données.** Jeu public Food.com (Kaggle, « Food.com Recipes and Interactions », Shuyang Li ; Majumder, Li, Ni et McAuley, EMNLP 2019) : environ 231 000 recettes, 227 000 utilisateurs et 1,1 million d'avis datés de 2000 à 2018, avec étiquettes, ingrédients, nom de la recette et identifiant du contributeur. Licence à vérifier sur la page Kaggle et à citer. Aucune donnée personnelle collectée par le groupe.

**Approches (au moins trois, ici six).** Aléatoire et popularité (références), item-kNN (voisinage), ALS implicite (factorisation), contenu TF-IDF, hybride pondéré avec commutation.

**Évaluation.** Découpage temporel par utilisateur, validation pour les réglages, test utilisé une seule fois. Mesures : précision@10, rappel@10, NDCG@10, MRR@10, MAP@10, couverture, popularité moyenne, part de longue traîne, nouveauté, diversité ; équité : exposition des petits contributeurs, écart de NDCG entre utilisateurs peu et très actifs, taux de violation de contraintes alimentaires.

**Correction du biais.** Re-classement (séance 5) vers la longue traîne et vers les petits contributeurs, filtre dur de contraintes ; prix chiffré en NDCG@10 avec intervalle de confiance.

**Transposition au Sénégal.** Discussion : étiquettes locales (thiéboudienne, yassa, mafé), langues (français, wolof, pulaar), pics de la Tabaski et de la Korité, prix et disponibilité des ingrédients, connexion mobile variable (calcul des similarités la nuit), test A/B en conditions réelles.

**Pourquoi ce sujet.** Il couvre toute la grille : données réelles volumineuses et datées (découpage temporel honnête), trois familles d'approches, biais de popularité et équité des deux côtés (fournisseurs et utilisateurs) comme en séance 5, démarrage à froid comme en séance 4, et un cas local qui prolonge le TD 5.

# 1. Problème et questions de recherche

- **Q1.** Le filtrage collaboratif bat-il nettement la popularité, et l'hybride bat-il le meilleur modèle collaboratif ? (différences de NDCG@10 avec intervalle de confiance bootstrap).

- **Q2.** Quel est le biais de popularité de chaque modèle ? (popularité moyenne, part de longue traîne, coefficient de Gini de l'exposition).

- **Q3.** Les petits contributeurs et l'étiquette suivie (par défaut african) reçoivent-ils une exposition proportionnelle à leur part du catalogue ? Que coûte un re-classement ?

- **Q4.** Les utilisateurs peu actifs sont-ils moins bien servis ? (écart de NDCG entre le tiers le moins actif et le tiers le plus actif).

- **Q5.** Pour un utilisateur dont l'historique ne contient ni porc ni alcool, quelle part des recommandations viole cette contrainte, et que coûte un filtre ?

- **Q6.** Comment faire découvrir une recette nouvelle sans aucune interaction ? (étagère Nouveautés, commutation).

**Hypothèses à tester (à ne pas affirmer avant les résultats).** H1 : la popularité est difficile à battre en précision mais très biaisée. H2 : le contenu seul est faible en liste générale mais meilleur que le hasard sur les nouveautés. H3 : un re-classement augmente la longue traîne pour une perte modérée de NDCG. H4 : l'écart entre utilisateurs actifs et peu actifs existe pour les modèles personnalisés.

# 2. Données

**Fichiers.** RAW_recipes.csv (colonnes utiles : id, name, contributor_id, tags, ingredients) et RAW_interactions.csv (user_id, recipe_id, date, rating). Les colonnes tags et ingredients sont des listes écrites en texte, à lire avec ast.literal_eval.

**Points de vigilance à vérifier à l'exploration (ne pas les supposer).**

- Une note égale à 0 existe-t-elle (avis sans étoiles) ? Le notebook affiche la répartition des notes.

- Part des notes à 4 ou 5 : si elle est très élevée, « pertinent = note ≥ 4 » se rapproche d'un signal implicite (biais de sélection, séance 1). À commenter.

- Les dates sont à la journée : l'ordre exact des avis d'un même jour est inconnu (limite du découpage).

- Doublons (même utilisateur, même recette) : on garde le dernier.

- Le repérage des recettes « avec porc ou alcool » se fait par mots-clés d'ingrédients : faux positifs possibles (extrait de rhum, vin de riz). Auditer 50 recettes tirées au hasard et donner le taux de faux positifs.

**Préparation (cellules 1 et 1b du notebook).** Retrait des doublons, filtre itératif (k-core) : au moins 10 interactions par utilisateur, au moins 20 par recette ; échantillon aléatoire de 8 000 utilisateurs (graine fixée) pour tenir sur un ordinateur portable ; réindexation. Le groupe indique dans la note les effectifs obtenus.

**Statistiques à produire (tableau de la note, valeurs fournies par le code).**

- densité = \|Ω\| / (m × n) ; parcimonie = 1 − densité ;

- part des interactions reçue par les 10 % de recettes les plus cuisinées ;

- coefficient de Gini de la popularité : G = Σ (2r − n − 1) x_r / (n Σ x_r), x triés par ordre croissant, r = rang (0 = égalité parfaite, 1 = tout sur un seul article) ;

- quantiles du nombre d'interactions par utilisateur (10, 50, 90, 99 %) ;

- part des recettes de petits contributeurs (au plus 2 recettes dans le catalogue retenu) ; nombre de recettes portant l'étiquette suivie ; part des recettes repérées porc ou alcool.

# 3. Protocole d'évaluation (honnête)

1.  **Découpage temporel par utilisateur** : ses 20 % d'interactions les plus récentes forment le test ; dans l'entraînement, les 10 % les plus récentes forment la validation. Règle de la séance 5 : on apprend avec le passé, on teste sur le futur.

2.  **Pertinent** = recette de l'ensemble de test avec une note ≥ 4. Les utilisateurs sans recette pertinente en test ne sont pas évalués.

3.  **Réglages sur la validation uniquement** : k et réduction du kNN, k / λ / α de l'ALS, α et seuil de commutation de l'hybride, λ du re-classement. Le test est utilisé une seule fois.

4.  **Pas de négatifs échantillonnés** : on classe tout le catalogue non vu (séance 5 : un classement obtenu sur 100 négatifs peut s'inverser).

5.  **Anti-fuite** : popularité, similarités et profils calculés sur l'entraînement seul ; le notebook vérifie que la dernière date d'entraînement précède la première date de test de chaque utilisateur.

6.  **Reproductibilité** : graine 42, versions affichées, paramètres sauvegardés dans resultats/parametres.json.

# 4. Modèles et formules

Notations du cours : U_i = utilisateurs ayant cuisiné i ; I_u = recettes cuisinées par u ; X = matrice binaire utilisateurs × recettes de l'entraînement.

**M0 Aléatoire.** Score tiré au hasard : plancher de comparaison.

**M1 Popularité.** score(i) = \|U_i\|, identique pour tous, recettes déjà cuisinées exclues.

**M2 Item-kNN (voisinage).**

- Cosinus binaire : sim(i, j) = \|U_i ∩ U_j\| / ( √\|U_i\| · √\|U_j\| ).

- Réduction (séance 2) : s' = s · n / (n + λ), n = \|U_i ∩ U_j\|.

- Score : score(u, i) = Σ des s'(i, j) pour les j de I_u parmi les k plus proches voisins de i.

- Exemple à la main : \|U_i\| = 3, \|U_j\| = 4, n = 2 → cos = 2 / √12 = 0,577 ; avec λ = 25, s' = 0,577 × 2/27 = 0,043. Une similarité fondée sur deux utilisateurs communs est presque effacée.

- Grille de validation : k ∈ {20, 50, 100}, λ ∈ {0, 25}.

**M3 ALS implicite (Hu, Koren, Volinsky, TP 3).**

- Préférence p_ui = 1 si u a cuisiné i, 0 sinon ; confiance c_ui = 1 + α · r_ui (ici r_ui = 1 pour une interaction).

- Coût : Σ sur toutes les cases c_ui (p_ui − x_u · y_i)² + λ (Σ ‖x_u‖² + Σ ‖y_i‖²).

- À recettes fixées : x_u = (YᵀY + Yᵀ(C_u − I)Y + λI)⁻¹ Yᵀ C_u p_u ; le premier terme YᵀY est calculé une fois, le second ne porte que sur les recettes vues par u. Puis on fige les utilisateurs et on recalcule y_i de la même façon ; 8 itérations.

- Score : x_u · y_i. Grille : k = 32, λ ∈ {10, 50}, α ∈ {1, 10}.

**M4 Contenu TF-IDF (TP 4).**

- Document d'une recette = étiquettes + ingrédients + mots du nom (mots de plus de 2 lettres, mots vides retirés).

- poids(t, d) = tf(t, d) × log₁₀(N / df(t)), lignes normées à 1.

- Profil de u = somme des vecteurs des recettes qu'il a aimées (note ≥ 4), normée ; score(u, i) = profil · vecteur de i (cosinus).

- Piège à discuter : les étiquettes courantes ont un idf faible (comme Drama au TP 4) ; le contenu sur-spécialise.

**M5 Hybride.**

- Chaque score est ramené entre 0 et 1 par utilisateur (min-max sur les recettes non vues).

- Pondéré : score = α · CF + (1 − α) · contenu. Commutation : pour les recettes de popularité inférieure à τ, on prend le contenu seul (le score collaboratif d'une recette neuve vaut 0 : la pondération seule la noie, séance 4).

- Grille : α ∈ {0 ; 0,3 ; 0,5 ; 0,7 ; 0,9 ; 1}, τ ∈ {0, 3}. Le modèle collaboratif retenu pour l'hybride est le meilleur entre kNN et ALS sur la validation.

# 5. Mesures : formules et calculs à la main

**Rappels (K = 10).** précision@K = pertinents dans la liste / K ; rappel@K = pertinents dans la liste / pertinents du test ; DCG@K = Σ gain(r) / log₂(r + 1) ; NDCG@K = DCG@K / IDCG@K ; RR = 1 / rang du premier pertinent (0 si aucun), MRR = moyenne des RR ; AP@K = Σ (précision aux rangs pertinents) / min(nombre de pertinents, K), MAP = moyenne des AP.

**Exemple vérifié (TD 5, Mamadou).** Pertinentes : Mafé, Caldou, Lakh. Modèle A : pertinentes aux rangs 2 et 4 ; modèle B : rangs 1 et 2. Précision@5 : 0,400 pour les deux. DCG@5 : A = 0,631 + 0,431 = 1,062 ; B = 1,000 + 0,631 = 1,631. IDCG@5 = 1,000 + 0,631 + 0,500 = 2,131. NDCG@5 : A = 0,498 ; B = 0,765. Le notebook (cellule 4b) retrouve ces valeurs.

**Au-delà de la précision (séance 5).**

- couverture = recettes proposées au moins une fois / recettes du catalogue ;

- popularité moyenne (ARP) = moyenne du nombre d'interactions d'entraînement des recettes proposées ;

- part de longue traîne (APLT) = part moyenne des recettes proposées hors de la tête (20 % les plus cuisinées) ;

- nouveauté d'une recette = − log₂(p_i), p_i = (\|U_i\| + 1) / (nombre d'utilisateurs + 1) (lissage d'une unité pour éviter log 0) ;

- diversité d'une liste = 1 − cosinus moyen (contenu) entre les paires de la liste ;

- Gini de l'exposition : même formule que le Gini de la popularité, appliquée au nombre de fois où chaque recette est proposée.

**Équité côté fournisseurs.** Exposition du groupe g = Σ des remises 1 / log₂(rang + 1) des recettes de g dans toutes les listes / (somme des remises de toutes les places). Ratio d'exposition = exposition de g / part de g dans le catalogue ; 1 = proportionnel, moins de 1 = sous-exposé. *Exemple.* Catalogue de 10 recettes dont 2 de petits contributeurs (20 %). Deux utilisateurs reçoivent 3 recettes ; une seule recette de petit contributeur apparaît, au rang 3. Exposition = 0,500 / (2 × 2,131) = 0,117 ; ratio = 0,117 / 0,20 = 0,587 : le groupe reçoit 59 % de ce qu'une exposition proportionnelle lui donnerait.

**Équité côté utilisateurs.** On classe les utilisateurs évalués en trois tiers selon leur nombre d'interactions d'entraînement. Écart = NDCG du tiers le plus actif / NDCG du tiers le moins actif − 1 (au TP 5, 0,221 contre 0,158 donnait + 40 %).

**Contraintes alimentaires.** Taux de violation = part des recettes proposées contenant porc ou alcool, calculée sur les utilisateurs dont l'historique d'entraînement (au moins 15 recettes) n'en contient aucune. C'est un constat sur les données, pas une déduction sur la religion ou les croyances d'une personne.

**Significativité.** Pour deux modèles A et B, on calcule la différence de NDCG@10 utilisateur par utilisateur, puis un intervalle de confiance à 95 % par bootstrap (1 000 tirages avec remise des utilisateurs). Si l'intervalle exclut 0, la différence est jugée significative.

# 6. Corriger le biais et chiffrer son prix

**Re-classement (séance 5, Abdollahpouri et al.).** On prend les 100 meilleures candidates du modèle, scores ramenés entre 0 et 1, puis on remplit la liste place par place :

score final = (1 − λ) × score du modèle + λ × goût de l'utilisateur pour la catégorie × (1 − part de cette catégorie déjà dans la liste).

- Catégorie « traîne » : recette hors de la tête ; goût = (nombre de recettes de traîne déjà cuisinées + 1) / (nombre de recettes cuisinées + 2) (lissage de Laplace).

- Catégorie « petit contributeur » : même formule avec cette catégorie.

- Vérification à la main (exemple d'Ibrahima, séance 5) : λ = 0,5, goût 60 % connu / 40 % peu connu ; la liste A, B, D devient A, C, B.

**Règle de choix de λ fixée avant le test.** On retient le plus grand λ de la grille {0 ; 0,2 ; 0,4 ; 0,6 ; 0,8} qui perd au plus 5 % de NDCG@10 sur la validation. Le prix est ensuite mesuré une seule fois sur le test et présenté ainsi :

| Liste                                 | NDCG@10 | Longue traîne | Couverture | Expo. petits contributeurs | Écart actifs / peu actifs |
|---------------------------------------|---------|---------------|------------|----------------------------|---------------------------|
| Hybride sans correction               | (code)  | (code)        | (code)     | (code)                     | (code)                    |
| \+ re-classement traîne               | (code)  | (code)        | (code)     | (code)                     | (code)                    |
| \+ re-classement petits contributeurs | (code)  | (code)        | (code)     | (code)                     | (code)                    |

Prix = NDCG corrigé / NDCG initial − 1, avec son intervalle bootstrap. Courbe de Pareto (NDCG selon la part de longue traîne) pour les cinq valeurs de λ.

**Filtre dur de contraintes (cellule 9).** Pour les utilisateurs « sans porc ni alcool » constatés, les recettes repérées sont retirées avant le classement. On donne : taux de violation avant et après, et NDCG@10 sur ce groupe avant et après (sur peu d'utilisateurs, l'intervalle de confiance est large : le dire).

**Démarrage à froid (cellule 10, comme au TP 4).** Les 10 % de recettes apparues le plus tard perdent leurs interactions d'entraînement. Étagère Nouveautés : précision@5 et rappel@5 du hasard, du kNN, du contenu et de l'hybride avec commutation.

# 7. Démonstration (3 minutes)

Trois utilisateurs réels du test : un peu actif (10e percentile), un médian, un très actif (95e percentile). Pour chacun, trois recettes par modèle (popularité, kNN, contenu, hybride avec re-classement) et une explication lisible :

- kNN : « parce que vous avez cuisiné X » (la recette de son historique la plus liée à la recommandation) ;

- contenu : « parce que vous aimez : termes dominants du profil » ;

- popularité : « recette la plus cuisinée ». Le notebook affiche ces explications (cellule 11). Commenter un cas où le re-classement change la liste.

# 8. Analyse critique, test A/B et données personnelles

**Limites à discuter.**

- Données américaines de 2000 à 2018 : on transpose une méthode, pas des préférences sénégalaises ; ce qui changerait au Sénégal : étiquettes locales, langues, saisonnalité (Tabaski, Korité), prix, ingrédients.

- Notes très positives et biais de sélection ; dates à la journée ; échantillon de 8 000 utilisateurs.

- Évaluation hors ligne : elle ne voit pas ce que le système n'a jamais montré (biais d'exposition) ni la satisfaction réelle.

- Repérage porc/alcool par mots-clés ; pas de données de régime déclaré.

- Les recommandations de recettes ont un enjeu de santé (allergies, régimes) : une erreur n'est pas anodine.

- Aucun modèle ne gagne partout : l'accueil et la rubrique « découvrir » demandent des choix différents.

**Test A/B proposé.** Groupe A : hybride sans correction ; groupe B : hybride avec re-classement. Mesure principale fixée à l'avance : taux de recettes cuisinées ou enregistrées après affichage ; mesures de garde : désabonnements, taux de clic sur la traîne. Taille d'échantillon par groupe : n = 2 (z₁₋α/2 + z₁₋β)² · p̄(1 − p̄) / δ², avec p̄ = p + δ/2. Pour p = 4,2 %, δ = 0,6 point, α = 5 %, puissance 80 % : n ≈ 18 740 utilisateurs par groupe (le notebook, cellule 12, donne ce calcul). Test de deux proportions : avec 420 / 10 000 contre 480 / 10 000, z = 2,05 et p ≈ 0,041 (exemple de la séance 5). Durée et critère d'arrêt fixés avant de commencer.

**Loi n° 2008-12 (protection des données à caractère personnel).**

- Le jeu public est utilisé tel quel, sans réidentification ; aucune donnée collectée par le groupe.

- Dans une vraie application : finalité claire, minimisation, consentement, information des utilisateurs, déclaration auprès de la CDP.

- Ne pas déduire la religion, la santé ou l'origine d'une personne à partir de ses recettes : ce sont des données sensibles. En production, utiliser des contraintes déclarées par l'utilisateur (« sans porc », « sans alcool », allergies), pas des déductions.

# 9. Plan de travail à quatre

| Membre                      | Responsabilité principale                                       | Livrables                                                | Relecture croisée |
|-----------------------------|-----------------------------------------------------------------|----------------------------------------------------------|-------------------|
| 1\. Données et protocole    | Cellules 1 à 3, exploration, anti-fuite, statistiques           | Section « Données » de la note, figure longue traîne     | Membre 4          |
| 2\. Modèles collaboratifs   | Popularité, kNN, ALS, réglages sur validation                   | Section « Modèles collaboratifs », tableau de réglage    | Membre 3          |
| 3\. Contenu, hybride, froid | TF-IDF, hybride, commutation, étagère Nouveautés, démonstration | Section « Contenu et hybride », démo de 3 minutes        | Membre 2          |
| 4\. Évaluation, équité, A/B | Métriques, bootstrap, re-classement, filtre, A/B, loi 2008-12   | Sections « Résultats », « Biais et équité », « Limites » | Membre 1          |

Chaque membre doit pouvoir expliquer tout le code (règle du sujet) et prend la parole à la soutenance.

| Échéance                 | Ce que le groupe fait                                                                                                                  |
|--------------------------|----------------------------------------------------------------------------------------------------------------------------------------|
| Avant la séance 6        | Envoyer la fiche (section 0) ; télécharger les données ; exécuter les cellules 0 à 3 sur les vraies données ; référence par popularité |
| Séance 6 (atelier)       | Cellules 4 à 8 ; point d'étape de 10 minutes : découpage, premières mesures, questions                                                 |
| Entre les séances 6 et 7 | Cellules 9 à 12 ; rédaction de la note ; répétition de la soutenance (12 minutes chronométrées)                                        |
| Veille de la séance 7    | Remise du code et de la note PDF de 6 à 10 pages sur e-Academy ; relancer le notebook de zéro avant de rendre                          |
| Séance 7                 | Soutenance : 12 minutes (démonstration comprise) puis 8 minutes de questions                                                           |

# 10. La note (6 à 10 pages) et la soutenance

**Plan de la note.** 1 Problème et contexte (0,5 page) · 2 Données et statistiques (1 page) · 3 Protocole (1 page) · 4 Modèles et réglages (1,5 page) · 5 Résultats : tableau comparatif, significativité (1,5 page) · 6 Biais et équité : mesures, correction, prix (1,5 page) · 7 Démonstration (0,5 page) · 8 Limites, test A/B, loi 2008-12 (1 page) · 9 Perspectives et déclaration d'usage de l'IA (0,5 page) · Références. Chaque chiffre vient du code remis ; ne recopier aucun résultat à la main.

**Soutenance de 12 minutes.** 1 min problème ; 2 min données et protocole ; 2 min modèles ; 3 min résultats et équité (une diapositive de tableau, une de courbe de Pareto) ; 3 min démonstration ; 1 min limites et A/B. Chaque membre parle environ 3 minutes.

**Questions probables et pistes de réponse.**

- Pourquoi le NDCG et pas seulement la précision ? Il regarde le rang (0,906 contre 0,618 à précision égale, séance 5).

- Pourquoi un découpage temporel ? Éviter la fuite du futur (la popularité passe de 0,0785 à 0,1398 en découpage aléatoire au TP 5).

- Comment avez-vous choisi λ ? Sur la validation, avec une règle écrite avant le test.

- Le gain est-il significatif ? Voir l'intervalle de confiance bootstrap.

- Que changerait un vrai test A/B ? Il mesure le comportement réel et l'effet de boucle, que l'hors ligne ne voit pas.

- Quelles données sont personnelles ici ? Aucune collectée ; en production, voir la loi n° 2008-12.

- Pourquoi ces données américaines ? Pas de jeu public sénégalais d'interactions ; on transpose la méthode et on discute ce qui change.

- Pourquoi pas un modèle plus récent ? Ferrari Dacrema et al. (2019) : des méthodes simples bien réglées restent des références difficiles à battre.

# 11. Correspondance avec la grille de notation

| Critère (poids)                | Où c'est traité                                                                                                     |
|--------------------------------|---------------------------------------------------------------------------------------------------------------------|
| Préparation des données (20 %) | Sections 2 et 3 ; cellules 1 à 3 (k-core, découpage temporel, validation, contrôle anti-fuite)                      |
| Modèles et réglage (25 %)      | Section 4 ; cellules 5 et 6 (six modèles, réglages sur la validation, code reproductible)                           |
| Évaluation (25 %)              | Sections 5 et 6 ; cellules 4, 7, 8 (P@10, R@10, NDCG@10, couverture, biais et équité, tableau, correction chiffrée) |
| Analyse critique (15 %)        | Section 8 (limites, test A/B, données personnelles)                                                                 |
| Clarté (15 %)                  | Section 10 (note, soutenance, démonstration)                                                                        |

**Références à citer.** Majumder B. P., Li S., Ni J., McAuley J. (2019), Generating Personalized Recipes from Historical User Preferences, EMNLP · Hu, Koren, Volinsky (2008) · Abdollahpouri, Burke, Mobasher (2019) · Ekstrand, Das, Burke, Diaz (2022) · Ferrari Dacrema, Cremonesi, Jannach (2019) · Järvelin, Kekäläinen (2002) · Kohavi, Tang, Xu (2020) · Loi n° 2008-12 du 25 janvier 2008 (Sénégal).
