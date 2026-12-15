"""Configuration du projet, lue depuis les variables d'environnement.

Avec Docker, les variables sont transmises par docker-compose.yml.
Sans Docker, elles sont lues dans le fichier .env grâce à python-dotenv.
"""

import os

from dotenv import load_dotenv

load_dotenv()

# --- Base de données MySQL ---
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "techcrunch")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "techcrunch")

# --- Scraper ---
BASE_URL = "https://techcrunch.com"
CATEGORIES = [
    name.strip()
    for name in os.getenv("CATEGORIES", "cryptocurrency,apps").split(",")
    if name.strip()
]
ARTICLES_PER_CATEGORY = int(os.getenv("ARTICLES_PER_CATEGORY", "20"))
REQUEST_DELAY = float(os.getenv("REQUEST_DELAY", "1"))
USER_AGENT = "Mozilla/5.0 (compatible; techcrunch-scraper/1.0)"
