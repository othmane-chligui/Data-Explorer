
# Data Explorer

**Data Explorer** est une application web développée avec Django, permettant aux utilisateurs de télécharger des fichiers CSV et d'effectuer des analyses sur les données qu'ils contiennent. L'application offre plusieurs fonctionnalités puissantes pour explorer, manipuler et visualiser des données statistiques, tout en utilisant une interface moderne construite avec **Tailwind CSS**.


## Interface Utilisateur

L'application offre une interface simple et intuitive, avec les principales fonctionnalités accessibles via un menu de navigation. Le design est soigné grâce à **Tailwind CSS**, qui assure une expérience utilisateur moderne et réactive.

### Exemple d'interface

#### Page d'Accueil

<img src="./images/home_page.PNG">

#### Téléchargement et Affichage des Données

<img src="./images/download_file.PNG">
<img src="./images/data_display.PNG">

#### Visualisation des Données

<img src="./images/visualization.PNG">

#### Calcul des Probabilités Conditionnelles

<img src="./images/proba_condi.PNG">
## Fonctionnalités Principales

- **Page d'accueil** : L'application offre une page d'accueil simple où l'utilisateur peut télécharger un fichier CSV pour commencer l'exploration des données.
- **Téléchargement de fichiers** : L'utilisateur peut télécharger des fichiers CSV et voir les premières lignes du fichier dans un tableau.
- **Affichage des données** : Visualisez les données sous forme de tableau avec les options pour afficher les colonnes et les premières lignes du fichier.
- **Historique des fichiers téléchargés** : L'application garde une trace de tous les fichiers téléchargés et permet à l'utilisateur de voir un historique complet de ces fichiers.
- **Suppression des fichiers** : Supprimez un fichier spécifique ou supprimez tous les fichiers téléchargés via une interface simple.
- **Découpage et indexation des données** : Permet à l'utilisateur de découper et d'indexer les données pour une analyse plus fine, y compris le calcul de statistiques comme la moyenne, la médiane, la variance, etc.
- **Visualisation des données** : Créez des graphiques interactifs (ligne, barres, nuage de points, histogrammes, etc.) pour explorer les relations entre différentes colonnes de données.
- **Probabilités conditionnelles** : Calculez et visualisez des probabilités conditionnelles à partir des données, permettant aux utilisateurs d'analyser les relations statistiques entre des événements spécifiques.
- **Lois de probabilité** : Utilisez différentes distributions de probabilité (binomiale, normale, exponentielle, etc.) pour effectuer des calculs statistiques complexes.


## Technologies

- **Django** : Framework Python pour la gestion du backend.
- **Tailwind CSS** : Framework CSS pour la conception de l'interface utilisateur réactive et moderne.
- **Plotly** : Librairie pour la création de graphiques interactifs.
- **Pandas** et **Numpy** : Librairies Python pour la manipulation des données et le calcul statistique.
- **Scipy** : Utilisé pour les calculs de probabilités et les lois statistiques.
## Structure des URL

L'application inclut plusieurs vues et URL qui permettent à l'utilisateur d'accéder à différentes fonctionnalités :

- **`/`** : Page d'accueil où l'utilisateur peut télécharger un fichier.
- **`/upload/`** : Télécharger un fichier CSV pour l'analyse.
- **`/history/`** : Voir l'historique des fichiers téléchargés.
- **`/view/<int:file_id>/`** : Voir les données d'un fichier téléchargé spécifique.
- **`/data_display/`** : Afficher les données sous forme de tableau.
- **`/slicing/`** : Découper et indexer les données, avec options statistiques.
- **`/visualization/`** : Créer des graphiques interactifs basés sur les données.
- **`/conditional_probability/`** : Calculer des probabilités conditionnelles entre événements.
- **`/delete_file/<int:file_id>/`** : Supprimer un fichier spécifique.
- **`/delete_all_files/`** : Supprimer tous les fichiers téléchargés.
- **`/delete_selected_files/`** : Supprimer des fichiers sélectionnés en masse.
- **`/loi_probability/`** : Calculer des probabilités en utilisant différentes lois statistiques (binomiale, normale, poisson, etc.).
## Installation

### Prérequis

Avant d'installer l'application, vous devez avoir Python et pip installés sur votre machine.

- **Python** (3.x recommandé)
- **Pip** (pour installer les packages Python)

### Étapes d'Installation

1. Clonez ce dépôt sur votre machine locale :
   ```bash
   git clone https://github.com/mrbenboyy/data_explorer.git

2. Accédez au répertoire du projet :
   ```bash
    cd data_explorer

3. Créez un environnement virtuel et activez-le :
   ```bash
    python -m venv venv
    source venv/bin/activate  # Sur Windows, utilisez venv\Scripts\activate

4. Installez les dépendances nécessaires avec pip :
   ```bash
    pip install -r requirements.txt

5. Configurez les fichiers statiques et Tailwind CSS :

    Si vous n'avez pas encore installé django-tailwind, vous pouvez ajouter cette dépendance dans le fichier requirements.txt. Par exemple :
    ```txt
    django-tailwind==3.0.0
    ```

    Ensuite, exécutez les migrations de la base de données :
    ```bash
    python manage.py migrate

6. Démarrez le serveur de développement Django :
    ```bash
    python manage.py runserver

7. Accédez à l'application dans votre navigateur à l'adresse http://127.0.0.1:8000/.


## Authors

- [@abdelhakim benbouanane](https://www.github.com/mrbenboyy)
- [@othmane chligui](https://github.com/othmane-chligui)
- [@walid rezzouk](https://github.com/walid-engine)


## License

[MIT](https://choosealicense.com/licenses/mit/)

