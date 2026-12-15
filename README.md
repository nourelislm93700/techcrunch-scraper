# TechCrunch Scraper

Récupération d'articles du site [TechCrunch](https://techcrunch.com) dans ses 22 catégories (IA, apps, crypto, fintech...), stockage dans une base **MySQL** et consultation via une **API FastAPI**. Le projet entier est dockerisé.

## Sommaire

- [Documentation](#documentation)
- [Fonctionnalités](#fonctionnalités)
- [Technologies](#technologies)
- [Architecture du projet](#architecture-du-projet)
- [Lancer le projet avec Docker](#lancer-le-projet-avec-docker)
- [Interface web](#interface-web)
- [Utiliser l'API](#utiliser-lapi)
- [Consulter la base avec MySQL Workbench](#consulter-la-base-avec-mysql-workbench)
- [Lancer le projet sans Docker](#lancer-le-projet-sans-docker)
- [Tests](#tests)
- [Schéma de la base de données](#schéma-de-la-base-de-données)
- [Choix techniques](#choix-techniques)
- [Limites et améliorations possibles](#limites-et-améliorations-possibles)
- [Historique des versions](#historique-des-versions)

## Documentation

Trois présentations détaillent le projet, dans `docs/presentations/` :

| Document | Contenu |
|---|---|
| [1 - Documentation initiale](docs/presentations/1%20-%20Documentation%20initiale.pdf) | Le projet en version 1.0 : consigne, architecture, démonstration, choix techniques |
| [2 - Navigation du site](docs/presentations/2%20-%20Navigation%20du%20site.pdf) | Guide d'utilisation de l'interface web (version 2.0) |
| [3 - Fonctionnement technique](docs/presentations/3%20-%20Fonctionnement%20technique.pdf) | Architecture, rôle de chaque dossier, API, tests, Docker, sécurité |

## Fonctionnalités

- Scraping des pages de catégorie de TechCrunch (`techcrunch.com/category/<nom>/`), avec passage automatique aux pages suivantes
- Les 22 catégories du site sont récupérées, 20 articles par catégorie par défaut
- Extraction du titre, de l'URL, du ou des auteurs et de la date de publication de chaque article
- Stockage dans MySQL sans doublons : le scraper peut être relancé sans risque
- API REST pour consulter les articles : filtre par catégorie, recherche dans les titres, tri par date, pagination
- Interface web pour parcourir les articles sans écrire de requête
- Configuration (catégories, nombre d'articles, délai entre requêtes) modifiable dans le fichier `.env`, sans toucher au code

## Technologies

| Rôle | Outil |
|---|---|
| Langage | Python 3.12 |
| Téléchargement des pages | requests |
| Analyse du HTML | BeautifulSoup |
| Base de données | MySQL 8.4 (connecteur `mysql-connector-python`) |
| API | FastAPI + Uvicorn |
| Tests | pytest |
| Conteneurisation | Docker + Docker Compose |

## Architecture du projet

```
techcrunch-scraper/
├── README.md
├── .env.example              # modèle des variables d'environnement
├── .gitignore
├── docker-compose.yml        # services : db, scraper, api
├── Dockerfile                # image Python commune au scraper et à l'API
├── requirements.txt
├── pytest.ini                # configuration des tests
│
├── app/
│   ├── config.py             # lit les variables d'environnement
│   ├── database.py           # connexion MySQL partagée
│   │
│   ├── scraper/
│   │   ├── main.py           # point d'entrée : boucle sur les catégories
│   │   ├── fetcher.py        # télécharge les pages (délai, User-Agent, nouvelles tentatives)
│   │   ├── parser.py         # extrait les articles du HTML
│   │   └── storage.py        # enregistre les articles en base
│   │
│   └── api/
│       ├── main.py           # création de l'application FastAPI
│       ├── schemas.py        # format des réponses (modèles Pydantic)
│       ├── routes.py         # endpoints /articles et /categories
│       └── static/           # interface web
│           ├── index.html    # structure de la page
│           ├── style.css     # mise en forme
│           └── app.js        # appels à l'API et affichage
│
├── sql/
│   └── init.sql              # création des tables
│
├── docs/
│   ├── images/               # captures d'écran du README
│   └── presentations/        # les 3 présentations (PDF)
│
└── tests/                      # 15 tests (voir la section Tests)
    ├── conftest.py             # outils partagés : fausse base, client de test
    ├── fixtures/
    │   └── category_page.html  # extrait d'une vraie page TechCrunch
    ├── test_parser.py          # unitaires
    ├── test_fetcher.py         # unitaires
    ├── test_scraper_integration.py  # intégration
    ├── test_api.py             # intégration
    └── test_validation.py      # validation
```

Le parcours des données :

```
TechCrunch → fetcher.py → parser.py → storage.py → MySQL → routes.py → utilisateur
             télécharge   extrait     enregistre            expose
```

## Lancer le projet avec Docker

### Prérequis

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installé et démarré
- Git

### Étapes

1. **Cloner le dépôt**

   ```bash
   git clone https://github.com/nourelislm93700/techcrunch-scraper.git
   cd techcrunch-scraper
   ```

2. **Créer le fichier `.env`** à partir du modèle

   ```bash
   cp .env.example .env        # macOS / Linux
   copy .env.example .env      # Windows
   ```

   Les valeurs par défaut fonctionnent telles quelles. Tu peux modifier les catégories à récupérer, le nombre d'articles par catégorie ou les mots de passe.

3. **Lancer le projet**

   ```bash
   docker compose up --build
   ```

   Cette commande :
   - démarre MySQL et crée les tables à partir de `sql/init.sql` ;
   - lance le scraper, qui récupère les articles puis s'arrête ;
   - démarre l'API sur http://localhost:8000.

   Dans le terminal, on voit MySQL devenir prêt (`Healthy`), puis le scraper enregistrer les articles pendant que l'API démarre :

   ![Logs de docker compose up](docs/images/01-docker-compose-up.png)

   Dans Docker Desktop, `db` et `api` restent allumés, tandis que `scraper` s'arrête une fois son travail terminé :

   ![Conteneurs dans Docker Desktop](docs/images/02-docker-desktop.png)

4. **Relancer uniquement le scraper** (pour récupérer les nouveaux articles)

   ```bash
   docker compose run --rm scraper
   ```

5. **Arrêter le projet**

   ```bash
   docker compose down        # arrête les conteneurs, garde les données
   docker compose down -v     # arrête et supprime aussi les données MySQL
   ```

## Interface web

Une fois le projet lancé, ouvrir **http://localhost:8000** : une page permet de parcourir les articles sans écrire de requête.

![Interface web](docs/images/10-interface-web.png)

- **Catégories** : un bouton par catégorie, avec son nombre d'articles
- **Recherche** : les résultats se mettent à jour pendant la frappe
- **Tri** : plus récents ou plus anciens d'abord
- **Pagination** : 12 articles par page, avec boutons « Précédent » et « Suivant »
- **Statistiques** : nombre d'articles, de catégories et date de l'article le plus récent
- **Lien partageable** : les filtres sont gardés dans l'adresse (ex : `http://localhost:8000/?category=cryptocurrency&search=bitcoin`)

La page est faite de trois fichiers (HTML, CSS et JavaScript) dans `app/api/static/`, servis par FastAPI. Le JavaScript appelle l'API décrite ci-dessous. Aucun framework, aucune installation supplémentaire.

## Utiliser l'API

La documentation interactive est disponible sur **http://localhost:8000/docs** : chaque route peut y être testée avec le bouton « Try it out ».

![Documentation Swagger de l'API](docs/images/03-swagger-accueil.png)

| Méthode | Route | Description |
|---|---|---|
| GET | `/` | Interface web |
| GET | `/articles` | Liste des articles, du plus récent au plus ancien |
| GET | `/articles/{id}` | Détail d'un article (404 si introuvable) |
| GET | `/categories` | Liste des catégories avec leur nombre d'articles |

Paramètres de `/articles` :

| Paramètre | Description | Défaut |
|---|---|---|
| `category` | Filtrer par catégorie (ex : `cryptocurrency`) | aucun |
| `search` | Mot à chercher dans les titres (ex : `bitcoin`) | aucun |
| `sort` | Ordre des dates : `desc` (récents d'abord) ou `asc` | `desc` |
| `limit` | Nombre d'articles renvoyés (1 à 100) | 20 |
| `offset` | Nombre d'articles à sauter, pour la pagination | 0 |

Le nombre total d'articles correspondant aux filtres est renvoyé dans l'en-tête de réponse **`X-Total-Count`**. Il permet de calculer le nombre de pages.

### Exemple dans Swagger

Recherche des 3 derniers articles crypto :

![Paramètres de GET /articles](docs/images/04-swagger-parametres.png)

Réponse de l'API (code 200) :

![Réponse de GET /articles](docs/images/05-swagger-reponse.png)

Résultat de `GET /categories` : chaque catégorie avec son nombre d'articles :

![Réponse de GET /categories](docs/images/06-categories.png)

### Exemples en ligne de commande

```bash
# Les 5 derniers articles crypto
curl "http://localhost:8000/articles?category=cryptocurrency&limit=5"

# Recherche de « bitcoin », du plus ancien au plus récent
curl "http://localhost:8000/articles?search=bitcoin&sort=asc"

# Afficher aussi l'en-tête X-Total-Count
curl -i "http://localhost:8000/articles?category=apps&limit=1"

# Un article précis
curl "http://localhost:8000/articles/1"

# Les catégories
curl "http://localhost:8000/categories"
```

Exemple de réponse de `/articles/1` :

```json
{
  "id": 1,
  "title": "A crypto wunderkind raised $35M from a16z, Thrive to solve AI’s fundamental cybersecurity problem",
  "url": "https://techcrunch.com/2026/12/08/a-crypto-wunderkind-raised-35m-from-a16z-thrive-to-solve-ais-fundamental-cybersecurity-problem/",
  "author": "Julie Bort",
  "published_at": "2026-12-08T16:41:00",
  "category": "cryptocurrency",
  "scraped_at": "2026-12-15T12:30:05"
}
```

## Consulter la base avec MySQL Workbench

Pendant que le projet tourne, crée une nouvelle connexion dans MySQL Workbench :

| Champ | Valeur |
|---|---|
| Hostname | `127.0.0.1` |
| Port | `3307` (choisi pour ne pas entrer en conflit avec un MySQL déjà installé sur le port 3306) |
| Username | valeur de `MYSQL_USER` dans `.env` (`techcrunch` par défaut) |
| Password | valeur de `MYSQL_PASSWORD` dans `.env` |

Les 10 articles les plus récents, avec leur catégorie :

```sql
SELECT a.id, a.title, a.author, a.published_at, c.name AS categorie
FROM articles a
JOIN categories c ON c.id = a.category_id
ORDER BY a.published_at DESC
LIMIT 10;
```

![Articles les plus récents dans MySQL Workbench](docs/images/07-workbench-articles.png)

Le nombre d'articles par catégorie :

```sql
SELECT c.name AS categorie, COUNT(*) AS nb_articles
FROM articles a
JOIN categories c ON c.id = a.category_id
GROUP BY c.name
ORDER BY nb_articles DESC;
```

![Nombre d'articles par catégorie dans MySQL Workbench](docs/images/08-workbench-requete.png)

## Lancer le projet sans Docker

Il faut un serveur MySQL installé en local.

1. Exécuter `sql/init.sql` dans MySQL Workbench, en ajoutant au début :

   ```sql
   CREATE DATABASE IF NOT EXISTS techcrunch;
   USE techcrunch;
   ```

2. Créer le `.env` et y mettre `MYSQL_HOST=localhost`, ainsi que l'utilisateur et le mot de passe de ton MySQL local.

3. Installer les dépendances et lancer le projet depuis la racine :

   ```bash
   python -m venv venv
   venv\Scripts\activate            # Windows
   source venv/bin/activate         # macOS / Linux

   pip install -r requirements.txt

   python -m app.scraper.main                 # scraper
   uvicorn app.api.main:app --reload          # API sur http://localhost:8000
   ```

## Tests

15 tests, rangés en trois catégories. Ils n'utilisent **ni internet ni la base MySQL** : les pages TechCrunch viennent d'un fichier HTML enregistré (`tests/fixtures/`) et la base est remplacée par de faux objets. Ils passent donc même si le site ou la base sont indisponibles.

| Catégorie | Fichier | Nb | Ce qui est vérifié |
|---|---|---|---|
| Unitaires | `test_parser.py` | 5 | Extraction des articles : titre, URL, auteurs, date en UTC, blocs sans lien, page suivante |
| Unitaires | `test_fetcher.py` | 3 | Construction des URL, page 404, 3 essais en cas d'erreur réseau |
| Intégration | `test_scraper_integration.py` | 3 | Pagination jusqu'à la limite, arrêt sans page suivante, enregistrement sans doublons |
| Intégration | `test_api.py` | 2 | Filtres, tri et en-tête `X-Total-Count` ; interface web et fichiers statiques |
| Validation | `test_validation.py` | 2 | Paramètres invalides refusés (422), article inexistant (404) |

Lancement depuis la racine du projet, après `pip install -r requirements.txt` :

```bash
python -m pytest              # les 15 tests
python -m pytest -v           # avec le nom de chaque test
python -m pytest -m unit      # seulement une catégorie : unit, integration ou validation
```

## Schéma de la base de données

Diagramme généré par MySQL Workbench (Reverse Engineer) :

![Schéma de la base de données](docs/images/09-schema-bdd.png)

```
┌──────────────────┐            ┌────────────────────────────┐
│    categories    │            │          articles          │
├──────────────────┤            ├────────────────────────────┤
│ id   (PK)        │◄───────────┤ category_id (FK)           │
│ name (UNIQUE)    │    1 — n   │ id           (PK)          │
└──────────────────┘            │ title                      │
                                │ url          (UNIQUE)      │
                                │ author                     │
                                │ published_at               │
                                │ scraped_at                 │
                                └────────────────────────────┘
```

- La contrainte `UNIQUE` sur `url` empêche les doublons quand le scraper est relancé.
- Les dates de publication sont stockées en **UTC**.

## Choix techniques

- **requests + BeautifulSoup plutôt que Scrapy** : pour quelques pages par catégorie, ces deux bibliothèques suffisent et rendent le code plus simple à lire.
- **Scraper découpé en trois étapes** (télécharger, extraire, enregistrer) : chaque fichier a une seule responsabilité, et le parser peut être testé sans réseau ni base de données.
- **SQL écrit à la main plutôt qu'un ORM** : les requêtes restent visibles et faciles à comprendre. Elles sont toutes paramétrées (`%s`), ce qui protège contre les injections SQL.
- **Configuration dans le `.env`** : aucun mot de passe dans le code, et les réglages se changent sans modifier le Python.
- **Scraping respectueux** : User-Agent explicite, pause entre chaque requête, nombre d'articles limité par catégorie.
- **Une seule image Docker** pour le scraper et l'API : seule la commande de lancement change.

## Limites et améliorations possibles

- **Articles dans plusieurs catégories** : un article est rattaché à la première catégorie dans laquelle il a été trouvé. C'est pourquoi beaucoup de catégories comptent moins de 20 articles : les articles déjà enregistrés dans une autre catégorie sont ignorés. Une table d'association `article_categories` (relation n-n) permettrait de garder toutes les catégories d'un article.
- **Articles promotionnels** : TechCrunch range aussi ses annonces d'événements (auteur « TechCrunch Events ») dans les catégories. On pourrait les filtrer dans le parser.
- **Contenu des articles** : seules les informations des pages de catégorie sont récupérées. On pourrait visiter chaque article pour en extraire le résumé ou le texte complet.
- **Source plus robuste** : TechCrunch tourne sous WordPress et propose des flux RSS par catégorie. Ils seraient moins sensibles aux changements de design du site que le HTML.
- **Planification** : lancer le scraper automatiquement à intervalles réguliers (cron, Airflow).
- **API** : ajouter un filtre par période (entre deux dates) et une recherche par auteur.
- **Tests** : ajouter des tests sur une vraie base MySQL de test (conteneur dédié).

## Historique des versions

| Version | Contenu |
|---|---|
| **v2.0** | Interface web (HTML, CSS, JavaScript), recherche dans les titres, tri par date et nombre total de résultats (`X-Total-Count`) |
| **v1.1** | Récupération des 22 catégories de TechCrunch (au lieu de 5) |
| **v1.0** | Première version : scraper (5 catégories), base MySQL, API FastAPI, Docker et documentation |
