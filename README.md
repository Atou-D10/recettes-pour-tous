# Recettes pour tous : un recommandeur de recettes équitable (Food.com)

Projet de prototype du cours **MIAD-EC133 Systèmes de recommandation** (Dr Evrard NGUEMEYOU), sujet libre.
Équipe : Adama DIOP, Marie Soukèye RWIYAMIRIRA, Khémesse DIOUF, Atou DIAGNE.

## Résumé

Une application mobile de recettes basée à Dakar et Ziguinchor veut quatre choses :
1. un fil « Pour vous » **précis** ;
2. qui expose les **petits contributeurs** et la **longue traîne** ;
3. qui ne propose **jamais de porc ni d'alcool** à qui n'en cuisine pas ;
4. qui sert bien les **nouvelles recettes**.

Il n'existe pas de données sénégalaises publiques. On travaille donc sur le jeu public **Food.com Recipes and Interactions**, en transposant une méthode et non des goûts. On compare six approches, toutes écrites à la main avec numpy et scipy, selon un protocole temporel (apprendre sur le passé, tester sur le futur). On corrige ensuite le biais par re-classement et on chiffre ce que la correction coûte en précision.

### Résultats principaux

Les chiffres viennent de l'exécution complète du notebook sur les vraies données : 8 000 utilisateurs, 37 939 recettes, 416 778 avis, dont 7 930 utilisateurs évalués sur le test.

| Modèle (test) | NDCG@10 | P@10 | R@10 | Couverture | Longue traîne (APLT) |
|---|---|---|---|---|---|
| Aléatoire | 0,0004 | 0,0003 | 0,0002 | 0,879 | 0,800 |
| Popularité | 0,0186 | 0,0123 | 0,0215 | 0,001 | 0,000 |
| Item-kNN | 0,0177 | 0,0117 | 0,0184 | 0,248 | 0,151 |
| ALS implicite | 0,0210 | 0,0132 | 0,0221 | 0,025 | 0,001 |
| Contenu TF-IDF | 0,0025 | 0,0018 | 0,0029 | 0,259 | 0,633 |
| **Hybride** (ALS + contenu) | **0,0212** | **0,0136** | **0,0230** | 0,038 | 0,003 |

- **Précision (Q1).** L'ALS et l'hybride battent la popularité d'environ 14 %, avec un intervalle de confiance bootstrap à 95 % qui exclut 0. Le kNN n'est pas distinguable de la popularité, ni l'hybride de l'ALS.
- **Biais (Q2, Q4).** Les modèles les plus précis recommandent presque uniquement des recettes populaires. Les recettes étiquetées `african` sont sous-exposées par tous les modèles non aléatoires. Les utilisateurs très actifs sont mieux servis : NDCG supérieur de 58 % pour l'hybride, IC de +31 % à +95 %.
- **Correction (Q3).** Le λ du re-classement est choisi sur la validation.
  - Vers la traîne (λ = 0,4) : APLT de 0,003 à 0,087 et couverture de 3,8 % à 10,0 %, pour un prix de **−2,8 %** de NDCG@10 (IC de −4,1 % à −1,6 %).
  - Vers les petits contributeurs (λ = 0,8) : ratio d'exposition de 0,96 à 1,70, sans perte mesurable (+0,0 %, IC de −2,3 % à +2,6 %).
- **Filtre porc/alcool (Q5).** Sur 168 utilisateurs concernés, les violations passent de 1,4 % à 0, sans changer le NDCG.
- **Nouvelles recettes (Q6).** Sur l'étagère Nouveautés, le modèle de contenu atteint une précision@5 de 0,0068, contre 0,0012 au hasard. Le kNN ne sait rien en dire.

Détails : [report/note_projet.pdf](report/note_projet.pdf) (note de 9 pages) et [resultats/](resultats/).

## Prérequis

- **Python 3.12**, à vérifier avec `python --version`. Python 3.11 ne convient pas, car certaines versions figées (numpy 2.5.5, scipy 1.18.1) exigent 3.12.
- **Git**, à vérifier avec `git --version`.
- Environ **2 Go** d'espace libre : 650 Mo de données et l'environnement Python.
- Un **compte Kaggle** gratuit pour télécharger les données.

## Installation

### Windows (PowerShell)

> Sous PowerShell 5.1, enchaîner les commandes avec `;` et non `&&`.

**1. Cloner le dépôt**

```powershell
git clone https://github.com/Atou-D10/recettes-pour-tous.git
cd recettes-pour-tous
```

**2. Créer l'environnement virtuel hors du dépôt**

Si le dépôt est dans OneDrive, la synchronisation des milliers de fichiers d'un venv ralentit ou casse l'installation. On place donc le venv dans `$HOME\venvs\recettes`, hors du dossier synchronisé. Ne créez pas de `.venv` dans le dépôt.

```powershell
python -m venv $HOME\venvs\recettes
```

**3. L'activer et vérifier qu'il est actif**

```powershell
& $HOME\venvs\recettes\Scripts\Activate.ps1
(Get-Command python).Source
```

L'invite commence par `(recettes)` et le chemin affiché se termine par `venvs\recettes\Scripts\python.exe`. Si PowerShell refuse le script d'activation, voir [Dépannage](#dépannage).

**4. Installer les dépendances**

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**5. Enregistrer le noyau Jupyter**

```powershell
python -m ipykernel install --user --name recettes --display-name "Python (recettes)"
```

**6. Vérifier l'installation**

```powershell
python -c "import numpy, scipy, pandas, matplotlib; print('OK', numpy.__version__, scipy.__version__, pandas.__version__, matplotlib.__version__)"
jupyter kernelspec list
```

La première commande affiche `OK 2.5.5 1.18.1 3.1.2 3.11.2` et la seconde liste le noyau `recettes`.

**7. Désactiver ou réactiver le venv**

```powershell
deactivate                                   # quitter le venv
& $HOME\venvs\recettes\Scripts\Activate.ps1  # le réactiver à chaque nouvelle fenêtre PowerShell
```

### Mac et Linux (bash ou zsh)

```bash
git clone https://github.com/Atou-D10/recettes-pour-tous.git
cd recettes-pour-tous
python3.12 -m venv ~/venvs/recettes          # venv hors du dépôt
source ~/venvs/recettes/bin/activate
which python                                 # doit finir par venvs/recettes/bin/python
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m ipykernel install --user --name recettes --display-name "Python (recettes)"
python -c "import numpy, scipy, pandas, matplotlib; print('OK', numpy.__version__, scipy.__version__, pandas.__version__, matplotlib.__version__)"
jupyter kernelspec list
deactivate                                   # pour quitter ; source ... pour réactiver
```

Sous Git Bash (Windows), l'activation est `source ~/venvs/recettes/Scripts/activate`.

### Dépannage

| Problème | Solution |
|---|---|
| PowerShell refuse `Activate.ps1` (« l'exécution de scripts est désactivée ») | Autoriser les scripts pour cette fenêtre seulement, puis relancer l'activation : `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` |
| Installation très lente ou interrompue, fichiers verrouillés | Le venv est probablement dans OneDrive. Le supprimer, puis le recréer dans `$HOME\venvs\recettes` (étape 2). Vérifier aussi qu'aucun dossier `.venv` n'existe dans le dépôt. |
| `pip install` échoue sur numpy ou scipy (« No matching distribution ») | La version de Python n'est pas 3.12. Vérifier avec `python --version`, installer Python 3.12, puis recréer le venv. |
| `jupyter` introuvable (« n'est pas reconnu ») | Le venv n'est pas activé : relancer `& $HOME\venvs\recettes\Scripts\Activate.ps1` ; l'invite doit commencer par `(recettes)`. |
| Le noyau « Python (recettes) » n'apparaît pas | Refaire l'étape 5 avec le venv activé, puis redémarrer Jupyter. |
| `FileNotFoundError: Fichier(s) absent(s) : data/RAW_recipes.csv…` dès la section 1 | Les CSV sont absents ou mal placés. Ils doivent être directement dans `data/`, pas dans un sous-dossier issu de l'archive, et porter leurs noms exacts. Le notebook n'a pas de mode « données synthétiques » : il s'arrête volontairement. |
| Le notebook ne trouve pas les fichiers alors qu'ils sont présents | Lancer Jupyter depuis la racine du dépôt, ou au moins depuis l'intérieur du dépôt : la section 0 cherche la racine en remontant les dossiers. |
| `MemoryError` ou ordinateur très lent | Réduire `CFG["max_users"]` dans la section 0 (par exemple à 3 000), puis tout relancer. Les chiffres ne seront plus ceux du README. |

## Données

1. Se connecter à Kaggle et ouvrir la page du jeu [Food.com Recipes and Interactions](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions) (`shuyangli94/food-com-recipes-and-user-interactions`). Il est aussi décrit sur la page de Julian McAuley (UCSD).
2. Télécharger l'archive et en extraire **seulement** `RAW_recipes.csv` et `RAW_interactions.csv`.
3. Les copier dans le dossier `data/` du dépôt. Les détails sont dans [data/README.md](data/README.md).

Vérification (Windows, puis Mac/Linux) :

```powershell
Get-ChildItem data\RAW_*.csv | Select-Object Name, Length
```

```bash
ls -l data/RAW_*.csv
```

Tailles attendues pour la version utilisée : 294 520 189 octets (`RAW_recipes.csv`) et 349 436 524 octets (`RAW_interactions.csv`). Une autre copie du jeu peut avoir d'autres tailles ; le notebook affiche les effectifs réels.

- Le dossier `data/` **n'est pas versionné** : seul `data/README.md` l'est.
- **Licence.** La page Kaggle indique « Data files © Original Authors ». Les données sont utilisées ici à des fins d'enseignement uniquement et ne sont pas redistribuées. Vérifiez la licence sur la page Kaggle avant tout autre usage.
- **Citation obligatoire** : Majumder B. P., Li S., Ni J., McAuley J. (2019), *Generating Personalized Recipes from Historical User Preferences*, EMNLP 2019.

## Utilisation

Depuis la **racine du dépôt**, venv activé :

```powershell
jupyter notebook notebooks/projet_reco_recettes.ipynb
```

Choisir le noyau « Python (recettes) » (menu *Kernel > Change kernel*), puis *Run > Run All Cells*. Les chemins sont trouvés automatiquement à partir de la racine du dépôt.

Exécution sans interface, qui réécrit le notebook avec ses sorties :

```powershell
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=recettes notebooks/projet_reco_recettes.ipynb
```

**Durée.** Environ 14 minutes pour l'exécution complète (858 s mesurées sur la machine Windows du groupe). Pour un essai rapide, mettre `CFG["max_users"] = 500` dans la section 0 ; les chiffres obtenus ne sont alors pas les résultats officiels.

| Section | Ce qu'elle fait |
|---|---|
| 0 Configuration | `CFG` (graine 42, seuils, K = 10), chemins, versions, questions et hypothèses |
| 1 Chargement et préparation | Lecture des CSV, doublons, k-core 10/5, échantillon de 8 000 utilisateurs, effectifs avant et après |
| 2 Exploration | Notes, concentration (Gini), petits contributeurs, étiquette `african`, repérage porc/alcool et son audit |
| 3 Découpage temporel | 20 % test, 10 % validation par utilisateur ; contrôle anti-fuite par `assert` |
| 4 Métriques | P, R, NDCG, MRR, MAP@K ; couverture, ARP, APLT, nouveauté, diversité, Gini ; exposition, écarts, bootstrap |
| 5 Modèles | Aléatoire, popularité, item-kNN, ALS implicite, contenu TF-IDF, hybride |
| 6 Réglages | Grilles sur la validation seulement ; paramètres retenus |
| 7 Test | Tableau des six modèles, différences avec IC, biais et équité (Q1, Q2, Q4) |
| 8 Biais et équité | Re-classement, choix de λ sur la validation, prix sur le test, courbe de Pareto (Q3) |
| 9 Filtre de contraintes | Filtre dur porc/alcool, violations et NDCG avant et après (Q5) |
| 10 Démarrage à froid | Étagère Nouveautés sur les 10 % de recettes les plus récentes (Q6) |
| 11 Démonstration | Trois utilisateurs réels, explications lisibles, un cas où le re-classement change la liste |
| 12 Test A/B | Taille d'échantillon, test z de deux proportions, limites, loi n° 2008-12 |

**Régénérer la note en PDF** (Microsoft Edge ou Google Chrome doit être installé) :

```powershell
python report/convertir_pdf.py
```

## Sorties (`resultats/`)

| Fichier | Contenu et lecture |
|---|---|
| `tableau_test.csv` | Une ligne par modèle sur le test : P@10, R@10, NDCG@10, MRR@10, MAP@10, couverture, ARP (popularité moyenne, plus bas = moins concentré), APLT (part de longue traîne), nouveauté, Gini de l'exposition (proche de 1 = exposition concentrée), diversité |
| `tableau_equite.csv` | Hybride sans correction et avec les deux re-classements : NDCG@10, prix en % avec IC à 95 %, APLT, couverture, ratios d'exposition (1 = exposition proportionnelle au poids dans le catalogue), écart entre utilisateurs actifs et peu actifs |
| `parametres.json` | `configuration` (le `CFG`), `effectifs` (avis et utilisateurs par partie), `reglages_retenus` (kNN, ALS, hybride, λ du re-classement), `grilles` explorées sur la validation, `versions` des bibliothèques |
| `fig_exploration.png` | Répartition des notes et concentration des avis sur les recettes |
| `fig_pareto.png` | Précision (NDCG@10) contre exposition de la longue traîne selon λ |

Les fichiers CSV utilisent le point décimal et sont encodés en UTF-8.

## Arborescence

```
recettes-pour-tous/
├── data/
│   ├── README.md                   comment obtenir les 2 CSV (seul fichier versionné du dossier)
│   ├── RAW_recipes.csv             recettes Food.com (non versionné)
│   └── RAW_interactions.csv        avis Food.com (non versionné)
├── notebooks/
│   └── projet_reco_recettes.ipynb  le notebook unique (sections 0 à 12), tout le code
├── resultats/                      tableaux, paramètres et figures produits par le notebook
├── report/
│   ├── cahier_des_charges.md       document de cadrage du projet fourni au groupe
│   ├── questions_hypotheses.md     nos questions Q1-Q6 et hypothèses H1-H4
│   ├── decisions.md                écarts au cadrage et décisions (D1 à D3)
│   ├── audit_porc_alcool.csv       audit de 50 recettes repérées porc/alcool
│   ├── note_projet.md / .pdf       note de projet (9 pages)
│   ├── convertir_pdf.py            conversion de la note en PDF
│   └── soutenance.md               plan minuté de la soutenance et réponses préparées
├── requirements.txt                versions figées (Python 3.12)
├── .gitignore
└── README.md
```

## Méthode

- **Préparation.**
  - Doublons : on garde le dernier avis.
  - k-core itératif : au moins 10 avis par utilisateur et 5 par recette (le cadrage proposait 20 par recette ; voir D2).
  - Échantillon aléatoire de 8 000 utilisateurs.
  - Une recette est **pertinente** si sa note est ≥ 4.
- **Protocole temporel.**
  - Pour chaque utilisateur, ses 20 % d'avis les plus récents forment le test et 10 % de ce qui reste la validation.
  - Les avis d'une même journée restent du même côté.
  - Le notebook vérifie que la dernière date d'entraînement précède la première date de test.
  - Réglages sur la validation ; test utilisé **une seule fois**.
  - Tout le catalogue est classé, sans négatifs échantillonnés.
- **Six modèles.**
  - Aléatoire et popularité.
  - Item-kNN : cosinus binaire avec réduction s·n/(n+λ), calcul par blocs.
  - ALS implicite (Hu, Koren, Volinsky 2008) : moindres carrés alternés régularisés.
  - Contenu TF-IDF : étiquettes, ingrédients et mots du nom.
  - Hybride pondéré après normalisation min-max par utilisateur, avec commutation possible vers le contenu pour les recettes peu cuisinées.
- **Mesures.**
  - P@10, R@10, NDCG@10 (mesure principale), MRR, MAP.
  - Couverture, ARP, APLT, nouveauté, diversité, Gini de l'exposition.
  - Ratios d'exposition des groupes, écart entre tiers d'activité, taux de violation des contraintes.
  - IC bootstrap à 95 % (1 000 tirages d'utilisateurs, apparié entre modèles).
- **Re-classement** (Abdollahpouri et al. 2019).
  - On part des 100 meilleures candidates.
  - Score = (1−λ)·score du modèle + λ·goût de l'utilisateur pour le groupe·(1 − part du groupe déjà dans la liste).
  - Règle fixée avant le test : le plus grand λ de {0 ; 0,2 ; 0,4 ; 0,6 ; 0,8} qui perd au plus 5 % de NDCG@10 en validation.
- **Filtre dur.** Il retire les recettes repérées porc ou alcool pour les utilisateurs qui n'en ont jamais cuisiné.
- **Démarrage à froid.** Les 10 % de recettes les plus récentes perdent leurs interactions d'entraînement, puis on mesure une étagère « Nouveautés » (précision@5, rappel@5).

Les écarts au cadrage sont expliqués dans [report/decisions.md](report/decisions.md) :
- D1 : Python 3.12 seulement ;
- D2 : k-core 10/5 au lieu de 10/20 ;
- D3 : étiquette suivie `african`.

## Limites

- **Données américaines.** Food.com ne reflète ni les goûts ni les plats sénégalais : aucune thiéboudienne sur 231 637 recettes. L'étiquette `african` (surtout marocaine et sud-africaine) n'est qu'un indicateur de diversité.
- **Notes très positives.** 93,7 % de notes ≥ 4 après préparation : la pertinence se distingue mal de l'interaction.
- **Dates à la journée.** L'ordre des avis d'une même journée est inconnu.
- **Échantillon** de 8 000 utilisateurs, et k-core qui retire les recettes les plus rares.
- **Mots-clés porc/alcool.** Audit de 50 recettes : 0 faux positif (IC de Wilson de 0 à 7,1 %), 4 cas ambigus. Les faux négatifs ne sont pas mesurés. Le repérage constate un fait sur les ingrédients et ne déduit jamais la religion d'une personne.
- **Évaluation hors ligne.** Elle ne mesure ni le comportement réel ni l'effet de boucle : il faudrait un test A/B (section 12, 18 740 utilisateurs par groupe pour l'effet visé).

## Protection des données (loi n° 2008-12)

Le projet n'utilise que des données publiques avec identifiants anonymisés, et ne collecte aucune donnée.

En production au Sénégal, la loi n° 2008-12 du 25 janvier 2008 sur la protection des données à caractère personnel imposerait :
- une finalité déterminée et l'information des utilisateurs ;
- leur consentement et une collecte minimale ;
- une durée de conservation limitée ;
- les droits d'accès, de rectification et d'opposition ;
- une déclaration auprès de la Commission de protection des données personnelles (CDP).

Une préférence alimentaire liée à la religion peut révéler une donnée sensible. Elle doit donc être **déclarée** par l'utilisateur, jamais déduite.

## Déclaration d'usage de l'IA

Le code du notebook, le README, la note et le plan de soutenance ont été rédigés avec **Claude Code** (Anthropic), sous la direction et la relecture du groupe, d'après le document de cadrage du projet fourni au groupe. Chaque étape a fait l'objet d'un commit qui décrit fidèlement le travail. Tous les chiffres viennent de l'exécution du notebook sur les vraies données.

Les choix de méthode ont été validés par le groupe : seuils, étiquette suivie, questions et hypothèses. L'audit porc/alcool a été pré-classé par l'IA et doit être relu par le groupe.

## Références

- Majumder B. P., Li S., Ni J., McAuley J. (2019). *Generating Personalized Recipes from Historical User Preferences*. EMNLP 2019.
- Hu Y., Koren Y., Volinsky C. (2008). *Collaborative Filtering for Implicit Feedback Datasets*. ICDM 2008.
- Abdollahpouri H., Burke R., Mobasher B. (2019). *Managing Popularity Bias in Recommender Systems with Personalized Re-ranking*. FLAIRS 2019.
- Ekstrand M. D., Das A., Burke R., Diaz F. (2022). *Fairness in Information Access Systems*. Foundations and Trends in Information Retrieval.
- Ferrari Dacrema M., Cremonesi P., Jannach D. (2019). *Are We Really Making Much Progress? A Worrying Analysis of Recent Neural Recommendation Approaches*. RecSys 2019.
- Järvelin K., Kekäläinen J. (2002). *Cumulated Gain-Based Evaluation of IR Techniques*. ACM TOIS.
- Kohavi R., Tang D., Xu Y. (2020). *Trustworthy Online Controlled Experiments*. Cambridge University Press.
- Loi n° 2008-12 du 25 janvier 2008 sur la protection des données à caractère personnel (Sénégal).
