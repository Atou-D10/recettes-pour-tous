# Données : Food.com Recipes and Interactions

Ce dossier reçoit les données brutes. **Il n'est pas versionné** (voir `.gitignore`) : chaque personne télécharge les fichiers elle-même.

## 1. Télécharger

1. Créer un compte Kaggle gratuit et se connecter.
2. Ouvrir la page du jeu « Food.com Recipes and Interactions » (Shuyang Li) :
   <https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions>
3. Cliquer sur **Download** : on obtient une archive zip d'environ 900 Mo (892 Mo d'après l'API Kaggle, version 2 du 8 novembre 2019).
4. Extraire l'archive **hors du dépôt** (par exemple dans `Téléchargements`).

La page UCSD de Julian McAuley (<https://cseweb.ucsd.edu/~jmcauley/datasets.html#foodcom>) décrit le même jeu et renvoie vers Kaggle pour le téléchargement.

## 2. Copier les 2 fichiers utiles

L'archive contient plusieurs fichiers (`PP_*`, `interactions_train/validation/test.csv`, etc.). Le projet n'utilise que les deux fichiers bruts :

| Fichier                | Contenu                                                                    |
|------------------------|----------------------------------------------------------------------------|
| `RAW_recipes.csv`      | une ligne par recette : `id`, `name`, `contributor_id`, `submitted`, `tags`, `ingredients`, ... |
| `RAW_interactions.csv` | un avis par ligne : `user_id`, `recipe_id`, `date`, `rating`, `review`     |

Les copier tels quels (sans les renommer) dans ce dossier `data/`.

## 3. Vérifier

Depuis la racine du dépôt :

```powershell
# Windows (PowerShell)
Get-ChildItem data\RAW_*.csv | Select-Object Name, Length
```

```bash
# Mac / Linux / Git Bash
ls -l data/RAW_*.csv
```

Les deux fichiers doivent apparaître. Sur la copie utilisée par le groupe, les tailles sont de 294 520 189 octets (`RAW_recipes.csv`) et 349 436 524 octets (`RAW_interactions.csv`). Une autre version du jeu peut avoir d'autres tailles : le notebook (section 1) affiche les effectifs réellement chargés. La section 0 du notebook indique aussi si chaque fichier est trouvé.

## 4. Licence et citation

- Licence indiquée par Kaggle : **« Data files © Original Authors »**. Ce n'est pas une licence ouverte : les données restent la propriété de leurs auteurs. Nous les utilisons pour un travail universitaire, sans les redistribuer (d'où ce dossier non versionné).
- Les données proviennent d'avis publics de Food.com (anciennement GeniusKitchen). Les identifiants d'utilisateurs sont utilisés tels quels, sans tentative de réidentification.
- Citation demandée par la page UCSD (« Please cite the following if you use the data ») :

> Bodhisattwa Prasad Majumder, Shuyang Li, Jianmo Ni, Julian McAuley (2019). *Generating Personalized Recipes from Historical User Preferences*. EMNLP 2019. <https://www.aclweb.org/anthology/D19-1613/>
