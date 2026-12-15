"""Tests d'intégration du scraper : fetcher + parser + storage ensemble."""

import pytest

from app.scraper import main as scraper_main
from app.scraper import storage

pytestmark = pytest.mark.integration


def test_le_scraper_suit_les_pages_jusqu_a_la_limite(monkeypatch, category_html):
    # Chaque page enregistrée contient 3 articles et un lien « page suivante »
    visited = []

    def fake_fetch(url):
        visited.append(url)
        return category_html

    monkeypatch.setattr(scraper_main, "fetch_page", fake_fetch)

    articles = scraper_main.scrape_category("cryptocurrency", limit=5)

    assert len(articles) == 5
    assert visited == [
        "https://techcrunch.com/category/cryptocurrency/",
        "https://techcrunch.com/category/cryptocurrency/page/2/",
    ]


def test_le_scraper_s_arrete_quand_il_n_y_a_plus_de_page(monkeypatch, category_html):
    last_page = category_html.replace("wp-block-query-pagination-next", "")
    visited = []

    def fake_fetch(url):
        visited.append(url)
        return last_page

    monkeypatch.setattr(scraper_main, "fetch_page", fake_fetch)

    articles = scraper_main.scrape_category("apps", limit=20)

    assert len(articles) == 3
    assert len(visited) == 1


class FakeCursor:
    """Imite un curseur MySQL : une URL déjà vue n'est pas insérée deux fois."""

    def __init__(self, known_urls):
        self.known_urls = known_urls
        self.rowcount = 0

    def execute(self, query, params):
        if "INSERT IGNORE INTO articles" in query:
            url = params[1]
            self.rowcount = 0 if url in self.known_urls else 1
            self.known_urls.add(url)

    def fetchone(self):
        return (7,)  # id de la catégorie


class FakeConnection:
    def __init__(self, known_urls):
        self.known_urls = known_urls
        self.committed = False
        self.closed = False

    def cursor(self):
        return FakeCursor(self.known_urls)

    def commit(self):
        self.committed = True

    def close(self):
        self.closed = True


def test_enregistrement_sans_doublons(monkeypatch, category_html):
    from app.scraper.parser import parse_articles

    known_urls = set()
    connections = []

    def fake_connection():
        connection = FakeConnection(known_urls)
        connections.append(connection)
        return connection

    monkeypatch.setattr(storage, "get_connection", fake_connection)
    articles = parse_articles(category_html)

    assert storage.save_articles(articles, "cryptocurrency") == 3
    assert storage.save_articles(articles, "cryptocurrency") == 0  # relance : aucun doublon
    assert all(c.committed and c.closed for c in connections)
