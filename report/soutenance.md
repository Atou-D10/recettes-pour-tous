# Soutenance : plan minuté (12 minutes + 8 minutes de questions)

**Répartition.** Elle suit le plan de travail du cadrage, dans l'ordre de la fiche, et peut être échangée. Chacun parle environ 3 minutes et doit pouvoir expliquer **tout** le code.

| Membre | Partie | Durée | Diapositives |
|---|---|---|---|
| Adama DIOP | Problème, données, protocole | 3 min | 1 à 4 |
| Marie Soukèye RWIYAMIRIRA | Modèles, réglages, résultats (Q1) | 3 min | 5 à 7 |
| Khémesse DIOUF | Démonstration, démarrage à froid (Q6) | 3 min | 8 à 9 |
| Atou DIAGNE | Biais et équité, correction, filtre, limites, A/B | 3 min | 10 à 13 |

Tous les chiffres viennent du notebook (`resultats/tableau_test.csv`, `resultats/tableau_equite.csv`, `resultats/parametres.json`). Avant la séance, relancer le notebook de zéro (environ 14 min) et vérifier qu'ils sont inchangés.

---

## Partie 1. Adama DIOP (0:00 → 3:00)

**Diapo 1. Titre et problème** (0:00 → 0:45)
- Une application de recettes à Dakar et Ziguinchor attend quatre choses :
  - un fil « Pour vous » précis ;
  - l'exposition des petits contributeurs et de la longue traîne ;
  - jamais de porc ni d'alcool pour qui n'en cuisine pas ;
  - une réponse aux nouvelles recettes.
- *Phrase clé* : « On transpose une méthode, pas des goûts. Il n'existe aucun jeu public sénégalais. »

**Diapo 2. Données** (0:45 → 1:45)
- Food.com : 231 637 recettes et 1,1 million d'avis (2000-2018).
- Échantillon : k-core 10/5 puis 8 000 utilisateurs, soit 37 939 recettes et 416 778 avis (densité 0,0014).
- **Écart au cadrage** : avec le k-core 10/20 proposé, il restait 3 905 recettes et 5 437 utilisateurs, et la longue traîne disparaissait. Les critères ont été fixés avant tout modèle.
- Figure : `fig_exploration.png`. 93,7 % de notes ≥ 4 ; 10 % des recettes reçoivent 40 % des avis.

**Diapo 3. Groupes suivis**
- Petits contributeurs : 12,5 % des recettes.
- `african` : 504 recettes (1,33 %), surtout marocaines et sud-africaines. C'est un indicateur de diversité, **pas** de cuisine sénégalaise. On ne trouve aucune thiéboudienne dans 231 637 recettes.
- Porc ou alcool : 20,1 % du catalogue, repérés par mots-clés. Audit de 50 recettes : 0 faux positif (IC 0 à 7,1 %).

**Diapo 4. Protocole** (1:45 → 3:00)
- Découpage temporel par utilisateur : 70,8 % entraînement, 8,6 % validation, 20,6 % test.
- Anti-fuite vérifié par `assert` pour chaque utilisateur.
- Réglages sur la validation ; test utilisé **une seule fois**.
- Tout le catalogue est classé, sans négatifs échantillonnés.
- Comparaisons par bootstrap apparié (1 000 tirages).

## Partie 2. Marie Soukèye RWIYAMIRIRA (3:00 → 6:00)

**Diapo 5. Six modèles** (3:00 → 4:15)
- Aléatoire et popularité comme références.
- Item-kNN : cosinus avec réduction s · n/(n + λ). Calcul par blocs de 500 recettes, en gardant 100 voisins.
- ALS implicite écrit à la main : c = 1 + α ; on montre que le coût baisse à chaque itération.
- Contenu TF-IDF : 17 302 termes, avec le piège des étiquettes à idf proche de 0.
- Hybride : α · CF + (1 − α) · contenu, avec commutation pour les recettes peu cuisinées.

**Diapo 6. Réglages (validation)** (4:15 → 4:45)
- kNN : k = 100, λ = 25. La réduction triple le NDCG (0,0120 contre 0,0041).
- ALS : λ = 50, α = 10 (0,0135).
- Hybride : ALS avec α = 0,7, τ = 0 (0,0136).

**Diapo 7. Résultats sur le test (Q1)** (4:45 → 6:00)
- NDCG@10 : hybride 0,0212 ; ALS 0,0210 ; popularité 0,0186 ; kNN 0,0177 ; contenu 0,0025.
- **ALS et hybride battent la popularité** d'environ 14 %, avec un IC qui exclut 0.
- Le kNN n'est pas distinguable de la popularité, et l'hybride pas de l'ALS.
- *Phrase clé* : « La popularité est une référence difficile à battre (H1 confirmée) : seuls l'ALS et l'hybride la dépassent significativement. »

## Partie 3. Khémesse DIOUF (6:00 → 9:00)

**Diapo 8. Démonstration en direct** (6:00 → 8:00)
- Ouvrir la section 11 du notebook, déjà exécutée : trois utilisateurs réels (9, 16 et 148 recettes).
- Popularité : les mêmes mijotés `crock pot` pour tous.
- kNN : « parce que vous avez cuisiné *banana banana bread* ».
- Contenu : « parce que vous aimez : banana, bananas, quick-breads ».
- Le re-classement change 38,7 % des listes. Pour l'utilisateur présenté, une recette de traîne entre au rang 5.
- *Honnêteté* : aucune des 36 recettes montrées n'est pertinente au test. C'est ce que signifie un NDCG de 0,02.
- *Plan B* si le notebook ne s'ouvre pas : captures d'écran des tableaux de la section 11.

**Diapo 9. Nouvelles recettes (Q6, H2)** (8:00 → 9:00)
- Les 3 794 recettes les plus récentes perdent leurs interactions.
- Étagère Nouveautés, précision@5 : contenu 0,0068 ; hasard 0,0012 ; kNN sans information, car tous ses scores sont nuls.
- L'hybride avec commutation retrouve exactement le contenu. **H2 est confirmée.**
- *Pour le Sénégal* : c'est la porte d'entrée pour les recettes locales publiées chaque semaine.

## Partie 4. Atou DIAGNE (9:00 → 12:00)

**Diapo 10. Biais et équité (Q2, Q3, Q4)** (9:00 → 10:00)
- Les modèles précis sont concentrés : APLT 0 pour la popularité, au plus 0,003 pour l'ALS et l'hybride. Le kNN propose 15 % de traîne.
- Recettes `african` : sous-exposées par tous les modèles non aléatoires (ratio de 0 à 0,47).
- Utilisateurs très actifs mieux servis (hybride +58 %, IC de +31 % à +95 %) : **H4 confirmée**.

**Diapo 11. Correction et son prix (Q3, H3)** (10:00 → 11:00)
- Figure : `fig_pareto.png`. λ est choisi en validation par une règle écrite à l'avance (perte d'au plus 5 %).
- Vers la traîne (λ = 0,4) : APLT de 0,003 à 0,087, couverture de 3,9 % à 10 %, pour un prix de **−2,8 %** (IC de −4,1 % à −1,6 %).
- Vers les petits contributeurs (λ = 0,8) : ratio de 0,96 à 1,70, sans perte mesurable. **H3 confirmée.**
- *Limite* : `african` n'est pas corrigé, car corriger un biais n'en corrige pas un autre.

**Diapo 12. Filtre porc et alcool (Q5)** (11:00 → 11:30)
- 168 utilisateurs : 1,4 % de violations sans filtre ; 0 avec le filtre ; le NDCG ne change pour personne.
- L'IC est dégénéré sur un si petit groupe : il faut le dire.
- En production : contrainte **déclarée**, jamais déduite (loi n° 2008-12).

**Diapo 13. Limites et test A/B** (11:30 → 12:00)
- Données américaines, évaluation hors ligne, dates à la journée, mots-clés.
- Test A/B : hybride contre hybride re-classé. Il faut 18 740 utilisateurs par groupe ; mesure principale fixée à l'avance.

---

## Questions probables et réponses préparées

| Question | Réponse (chiffres du notebook) |
|---|---|
| Pourquoi le NDCG plutôt que la précision ? | Il tient compte du rang : pour Mamadou, la précision est la même (0,400) mais le NDCG vaut 0,498 contre 0,765. |
| Pourquoi des valeurs si faibles (0,02) ? | On classe 37 939 recettes sans négatifs échantillonnés et on prédit le futur. Avec 100 négatifs, les valeurs seraient bien plus hautes, mais le classement des modèles peut s'inverser (séance 5). |
| Pourquoi un découpage temporel ? | Pour éviter que le futur fuie dans l'entraînement. L'anti-fuite est vérifiée par utilisateur, et les avis d'une même journée restent du même côté. |
| Pourquoi un k-core 10/5 et pas 10/20 ? | Avec 10/20, il restait 3 905 recettes, toutes déjà populaires : la traîne disparaissait. Les critères ont été fixés avant tout modèle (décision D2). |
| Comment avez-vous choisi λ ? | En validation, avec une règle écrite avant le test : le plus grand λ qui perd au plus 5 % de NDCG. Le test n'a servi qu'une fois. |
| Le gain de l'hybride est-il significatif ? | Contre la popularité, oui (+14 %, IC excluant 0). Contre l'ALS, non (+0,6 %, IC de −0,0006 à +0,0008). |
| Pourquoi l'ALS plutôt que le kNN dans l'hybride ? | Il était meilleur en validation (0,0135 contre 0,0120), et le code choisit automatiquement. |
| Que vaut le contenu ? | Il est faible sur la liste générale (0,0025), mais c'est le seul modèle utile pour les nouveautés (précision@5 multipliée par environ 6 par rapport au hasard). |
| Comment expliquez-vous l'ALS ? | Moindres carrés alternés : à recettes fixées, chaque x_u est la solution exacte d'un problème régularisé, donc le coût ne peut pas remonter. Le notebook le vérifie. |
| Que changerait un vrai test A/B ? | Il mesurerait le comportement réel et l'effet de boucle, que l'évaluation hors ligne ne voit pas. Taille : 18 740 utilisateurs par groupe. |
| Quelles données sont personnelles ici ? | Aucune n'est collectée par le groupe. En production : consentement, minimisation, déclaration à la CDP, contraintes déclarées (loi n° 2008-12). |
| Déduisez-vous la religion des utilisateurs ? | Non. « Sans porc ni alcool » est un constat sur des ingrédients, utilisé pour évaluer. En production, la contrainte serait déclarée. |
| Pourquoi des données américaines ? | Il n'existe pas de jeu public sénégalais. On transpose la méthode, et on montre qu'il faudrait des étiquettes locales (0 thiéboudienne dans Food.com). |
| Pourquoi pas un modèle plus récent ? | Ferrari Dacrema et al. (2019) : des méthodes simples bien réglées restent des références difficiles à battre. Notre popularité le confirme. |
| Quelle part du travail vient de l'IA ? | Le code et les textes ont été rédigés par Claude Code sous notre supervision (déclaré dans la note). Nous avons validé chaque étape, et l'audit porc/alcool est à relire par nous. |

## Avant la séance

- [ ] Relancer le notebook de zéro (environ 14 min) et vérifier que les chiffres de cette page n'ont pas changé.
- [ ] Préparer les 13 diapositives avec les deux figures de `resultats/`.
- [ ] Répéter avec un chronomètre : 12 minutes au total, environ 3 minutes par membre.
- [ ] Chaque membre relit les sections du notebook des autres.
