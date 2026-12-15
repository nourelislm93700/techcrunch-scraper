"""Extraction des articles depuis le HTML d'une page de catégorie TechCrunch.

Sur la page, chaque article est un bloc <li class="wp-block-post"> qui contient :
- le titre et le lien : <a class="loop-card__title-link">
- le ou les auteurs   : <a class="loop-card__author">
- la date             : <time datetime="2026-12-08T08:41:00-08:00">
"""

from datetime import datetime, timezone

from bs4 import BeautifulSoup


def parse_articles(html: str) -> list[dict]:
    """Renvoie la liste des articles trouvés dans la page."""
    soup = BeautifulSoup(html, "html.parser")
    articles = []

    for card in soup.select("li.wp-block-post"):
        link = card.select_one("a.loop-card__title-link")
        if link is None:
            continue  # bloc sans lien d'article (publicité, etc.)

        authors = [a.get_text(strip=True) for a in card.select("a.loop-card__author")]
        time_tag = card.select_one("time[datetime]")

        articles.append(
            {
                "title": link.get_text(strip=True),
                "url": link["href"],
                "author": ", ".join(authors) or None,
                "published_at": parse_date(time_tag["datetime"]) if time_tag else None,
            }
        )

    return articles


def has_next_page(html: str) -> bool:
    """Indique si la page contient un lien vers la page suivante."""
    soup = BeautifulSoup(html, "html.parser")
    return soup.select_one("a.wp-block-query-pagination-next") is not None


def parse_date(value: str) -> datetime | None:
    """Convertit une date ISO (avec fuseau horaire) en date UTC sans fuseau.

    MySQL (type DATETIME) ne stocke pas le fuseau horaire :
    on enregistre donc toutes les dates en UTC.
    """
    try:
        date = datetime.fromisoformat(value)
    except ValueError:
        return None
    return date.astimezone(timezone.utc).replace(tzinfo=None)
