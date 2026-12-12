# Questions de recherche et hypothèses retenues

Point de départ : les questions Q1 à Q6 et les hypothèses H1 à H4 du document de cadrage du projet fourni au groupe (`cahier_des_charges.md`). Elles ont été reformulées pour être **testables** : chaque question précise sa mesure, et chaque hypothèse dit ce qui la confirmerait ou l'infirmerait. Une hypothèse est un énoncé à tester, jamais un résultat. Dans tout le projet (notebook, note, README), « Qn » et « Hn » désignent ces versions.

Conventions communes : liste de K = 10 recettes, recettes déjà cuisinées exclues, tout le catalogue non vu est classé (pas de négatifs échantillonnés) ; « pertinent » = recette du test notée au moins 4 ; une différence est jugée significative si son intervalle de confiance bootstrap à 95 % (1 000 tirages d'utilisateurs avec remise) exclut 0.

## Questions

| | Question | Mesure | Où |
|---|---|---|---|
| **Q1** | Les modèles personnalisés (item-kNN, ALS, contenu, hybride) font-ils mieux que la popularité, et l'hybride fait-il mieux que le meilleur modèle collaboratif ? | Différence de NDCG@10 par utilisateur sur le test, avec IC bootstrap ; P@10, R@10, MRR@10 et MAP@10 en complément | 7b |
| **Q2** | Quel biais de popularité chaque modèle introduit-il dans ses listes ? | Popularité moyenne (ARP), part de longue traîne (APLT), couverture, Gini de l'exposition, nouveauté | 7c |
| **Q3** | Les recettes de petits contributeurs et celles de l'étiquette `african` (indicateur de diversité culinaire) reçoivent-elles une exposition proportionnelle à leur part du catalogue ? Que coûte en précision un re-classement qui les favorise ? | Ratio d'exposition (1 = proportionnel) ; prix = NDCG@10 corrigé / NDCG@10 initial − 1, avec IC bootstrap ; λ choisi par la règle fixée avant le test | 7c, 8 |
| **Q4** | Les utilisateurs peu actifs sont-ils moins bien servis que les très actifs ? | Écart = NDCG@10 du tiers le plus actif / NDCG@10 du tiers le moins actif − 1, avec IC bootstrap | 7c |
| **Q5** | Chez les utilisateurs dont l'historique d'entraînement (au moins 15 recettes) ne contient ni porc ni alcool repérés, quelle part des recommandations en contient, et que coûte un filtre dur ? | Taux de violation avant et après le filtre ; NDCG@10 avant et après, avec IC (groupe restreint : intervalle large attendu) | 9 |
| **Q6** | Comment faire découvrir une recette nouvelle, sans aucune interaction d'entraînement ? | Étagère « Nouveautés » (10 % des recettes les plus récentes) : précision@5 et rappel@5 du hasard, du kNN, du contenu et de l'hybride avec commutation | 10 |

Précisions de contexte :

- **Q3** : sur Food.com, `african` regroupe surtout des recettes marocaines et sud-africaines publiées par une plateforme américaine. C'est une mesure de diversité culinaire, pas de cuisine sénégalaise (décision D3).
- **Q5** : on constate des ingrédients, on ne déduit jamais la religion d'une personne. Dans une application réelle, la contrainte serait déclarée par l'utilisateur (« sans porc », « sans alcool »), conformément à la loi n° 2008-12.
- **Q6** : c'est le cas d'une application qui publie chaque semaine des recettes locales nouvelles (thiéboudienne, yassa, mafé) que personne n'a encore cuisinées.

## Hypothèses

| | Hypothèse (à tester) | Confirmée si | Infirmée si |
|---|---|---|---|
| **H1** | La popularité est une référence difficile à battre en précision, mais c'est le modèle non aléatoire le plus biaisé. | (a) au moins un modèle personnalisé ne la dépasse pas significativement en NDCG@10, **et** (b) elle a l'APLT la plus faible et le Gini d'exposition le plus élevé des modèles non aléatoires | tous les modèles personnalisés la dépassent significativement, ou un autre modèle est plus biaisé qu'elle |
| **H2** | Le contenu seul est faible sur la liste générale, mais il fait mieux que le hasard sur les nouveautés. | NDCG@10 du contenu < NDCG@10 du meilleur collaboratif (IC excluant 0) **et** P@5 du contenu > P@5 du hasard sur l'étagère Nouveautés | l'une des deux inégalités n'est pas observée |
| **H3** | Un re-classement augmente la longue traîne et l'exposition des petits contributeurs pour une perte modérée de NDCG@10. | Avec le λ retenu sur la validation : APLT et ratio d'exposition en hausse sur le test, et perte de NDCG@10 d'au plus 5 % (seuil de la règle de choix de λ) | pas de hausse, ou perte supérieure à 5 % sur le test |
| **H4** | Les modèles personnalisés ne servent pas aussi bien les utilisateurs peu actifs que les très actifs. | L'écart de NDCG@10 entre tiers extrêmes est non nul (IC excluant 0) pour les modèles personnalisés | IC contenant 0 |

Remarque sur H4 : la direction de l'écart n'est pas supposée. Un utilisateur très actif a plus d'historique, mais son test est aussi plus dur à prédire : on teste seulement l'existence d'un écart.

## Ce qui change par rapport au cadrage

- **Mesures et critères** : chaque question a une mesure et chaque hypothèse un critère de confirmation et d'infirmation, écrits avant les résultats.
- **H1** est découpée en deux volets, précision et biais, testables séparément.
- **H3** reprend le seuil de 5 % de la règle de choix de λ.
- **H4** devient bilatérale : seule l'existence d'un écart est testée, sans en supposer le sens.
- **Contexte** : Q3, Q5 et Q6 sont reliées au contexte sénégalais (diversité culinaire, contraintes déclarées, nouvelles recettes locales).
