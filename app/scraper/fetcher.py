"""Téléchargement des pages de TechCrunch."""

import logging
import time

import requests

from app import config

logger = logging.getLogger(__name__)

# Une session réutilise la même connexion pour toutes les requêtes (plus rapide)
session = requests.Session()
session.headers.update({"User-Agent": config.USER_AGENT})


def build_category_url(category: str, page: int = 1) -> str:
    """Construit l'URL d'une page de catégorie.

    Exemple : build_category_url("apps", 2)
    -> https://techcrunch.com/category/apps/page/2/
    """
    url = f"{config.BASE_URL}/category/{category}/"
    if page > 1:
        url += f"page/{page}/"
    return url


def fetch_page(url: str, retries: int = 3) -> str | None:
    """Télécharge une page et renvoie son HTML, ou None en cas d'échec.

    En cas d'erreur réseau ou serveur, on réessaie jusqu'à `retries` fois.
    Après chaque requête, on fait une pause pour ne pas surcharger le site.
    """
    for attempt in range(1, retries + 1):
        try:
            response = session.get(url, timeout=10)

            if response.status_code == 404:
                logger.warning("Page introuvable : %s", url)
                return None

            response.raise_for_status()
            return response.text

        except requests.RequestException as error:
            logger.warning(
                "Tentative %d/%d échouée pour %s : %s", attempt, retries, url, error
            )
        finally:
            time.sleep(config.REQUEST_DELAY)

    logger.error("Abandon après %d tentatives : %s", retries, url)
    return None
