"""Point d'entrée du scraper.

Lancement depuis la racine du projet :
    python -m app.scraper.main
"""

import logging

from app import config
from app.scraper.fetcher import build_category_url, fetch_page
from app.scraper.parser import has_next_page, parse_articles
from app.scraper.storage import save_articles

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def scrape_category(category: str, limit: int) -> list[dict]:
    """Récupère jusqu'à `limit` articles d'une catégorie, page après page."""
    articles = []
    page = 1

    while len(articles) < limit:
        html = fetch_page(build_category_url(category, page))
        if html is None:
            break

        articles_on_page = parse_articles(html)
        if not articles_on_page:
            break

        articles.extend(articles_on_page)

        if not has_next_page(html):
            break
        page += 1

    return articles[:limit]


def main() -> None:
    total_inserted = 0

    for category in config.CATEGORIES:
        logger.info("Catégorie « %s » : récupération des articles...", category)
        articles = scrape_category(category, config.ARTICLES_PER_CATEGORY)

        inserted = save_articles(articles, category)
        total_inserted += inserted
        logger.info(
            "Catégorie « %s » : %d articles trouvés, %d nouveaux enregistrés",
            category,
            len(articles),
            inserted,
        )

    logger.info("Terminé : %d nouveaux articles au total.", total_inserted)


if __name__ == "__main__":
    main()
