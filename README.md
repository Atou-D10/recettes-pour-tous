# Recettes pour tous : un recommandeur de recettes équitable (Food.com)

Projet de prototype du cours **MIAD-EC133 Systèmes de recommandation** (Dr Evrard NGUEMEYOU), sujet libre.

> **Statut : en cours de développement.** Les résultats chiffrés seront ajoutés ici une fois le notebook exécuté sur les vraies données.

## Objectif

Une application mobile de recettes basée à Dakar et Ziguinchor veut :

1. un fil « Pour vous » **précis** ;
2. qui expose aussi les **petits contributeurs** et la **longue traîne**, au lieu des seules recettes déjà très cuisinées ;
3. qui ne propose **jamais de porc ni d'alcool** à quelqu'un qui n'en cuisine pas ;
4. qui sert bien les **nouveaux utilisateurs** et les **nouvelles recettes** (démarrage à froid).

Faute de données sénégalaises publiques, on travaille sur le jeu public **Food.com Recipes and Interactions** (environ 231 000 recettes et 1,1 million d'avis, 2000-2018). On compare six approches : aléatoire, popularité, item-kNN, ALS implicite, contenu TF-IDF et hybride. Le protocole est temporel : on apprend sur le passé et on teste sur le futur. On mesure la précision (P@10, R@10, NDCG@10), la couverture, le biais de popularité et l'équité, puis on corrige le biais par re-classement et on chiffre ce que la correction coûte en précision.

## Structure du dépôt

```
data/          les 2 CSV Food.com (non versionnés) + README.md de téléchargement
notebooks/     projet_reco_recettes.ipynb : l'unique notebook (sections 0 à 12)
resultats/     tableaux CSV, parametres.json et figures produits par le notebook
report/        cahier des charges, note finale, plan de soutenance
requirements.txt   versions figées des bibliothèques (Python 3.12)
```

Tout le code est dans le notebook. Les modèles (kNN, ALS, TF-IDF) et le bootstrap sont écrits à la main avec numpy et scipy, sans bibliothèque de recommandation.

## Prérequis

- **Python 3.12**. Vérifier avec `python --version`. Python 3.11 ne convient pas, car certaines versions figées (numpy 2.5.5, scipy 1.18.1) exigent 3.12.
- **Git**.
- Environ **2 Go** d'espace libre (données + environnement).
- Un **compte Kaggle** gratuit pour télécharger les données.

## Installation sous Windows (PowerShell)

> Sous PowerShell 5.1, enchaîner les commandes avec `;` et non `&&`. Les instructions pour Mac et Linux seront ajoutées dans la version finale du README.

**1. Cloner le dépôt**

```powershell
git clone https://github.com/Atou-D10/recettes-pour-tous.git
cd recettes-pour-tous
```

**2. Créer l'environnement virtuel hors du dépôt**

Si le dépôt est dans OneDrive, la synchronisation des milliers de fichiers d'un venv ralentit ou casse l'installation. On place donc le venv dans `$HOME\venvs\recettes`, hors du dossier synchronisé :

```powershell
python -m venv $HOME\venvs\recettes
```

**3. L'activer et vérifier qu'il est actif**

```powershell
& $HOME\venvs\recettes\Scripts\Activate.ps1
(Get-Command python).Source
```

L'invite commence par `(recettes)` et le chemin affiché se termine par `venvs\recettes\Scripts\python.exe`.
Si PowerShell refuse d'exécuter le script d'activation, autoriser les scripts pour cette fenêtre seulement, puis relancer l'activation :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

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

## Données

Suivre [data/README.md](data/README.md) : télécharger le jeu sur Kaggle et copier `RAW_recipes.csv` et `RAW_interactions.csv` dans `data/`. Le dossier `data/` n'est pas versionné. La licence affichée par Kaggle est « Data files © Original Authors ».

## Lancer le notebook

Depuis la **racine du dépôt**, venv activé :

```powershell
jupyter notebook notebooks/projet_reco_recettes.ipynb
```

Choisir le noyau « Python (recettes) » s'il est proposé, puis exécuter les cellules de haut en bas (menu *Run > Run All Cells*). La section 0 affiche les versions des bibliothèques et indique si les deux CSV sont trouvés.

## Équipe

Adama DIOP, Marie Soukèye RWIYAMIRIRA, Khémesse DIOUF, Atou DIAGNE.

## Référence des données

Bodhisattwa Prasad Majumder, Shuyang Li, Jianmo Ni, Julian McAuley (2019). *Generating Personalized Recipes from Historical User Preferences*. EMNLP 2019.
