"""Outils partagés par tous les tests.

Aucun test n'utilise internet ni une vraie base MySQL :
- les pages TechCrunch viennent d'un fichier HTML enregistré ;
- la base de données est remplacée par de faux objets (« fakes »).
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def category_html() -> str:
    """Extrait d'une vraie page de catégorie TechCrunch (3 articles + lien « page suivante »)."""
    return (FIXTURES / "category_page.html").read_text(encoding="utf-8")


@pytest.fixture
def no_sleep(monkeypatch):
    """Supprime les pauses entre requêtes pour que les tests soient instantanés."""
    monkeypatch.setattr("app.scraper.fetcher.time.sleep", lambda seconds: None)


@pytest.fixture
def api_client():
    """Client HTTP de test : appelle l'API FastAPI sans lancer de serveur."""
    from app.api.main import app

    return TestClient(app)


@pytest.fixture
def fake_db(monkeypatch):
    """Remplace les requêtes SQL de l'API par une fausse base.

    Chaque requête reçue est enregistrée dans `calls`, pour vérifier
    le SQL et les paramètres envoyés.
    """
    calls = []
    article = {
        "id": 1,
        "title": "Bitcoin hits a new record",
        "url": "https://techcrunch.com/2026/12/01/bitcoin/",
        "author": "Jane Doe",
        "published_at": "2026-12-01T10:00:00",
        "scraped_at": "2026-12-15T12:00:00",
        "category": "cryptocurrency",
    }

    def fake_fetch_all(query, params=()):
        calls.append((" ".join(query.split()), params))
        if "COUNT(*) AS total" in query:
            return [{"total": 42}]
        if "WHERE a.id = %s" in query:
            return [article] if params == (1,) else []
        return [article]

    monkeypatch.setattr("app.api.routes.fetch_all", fake_fetch_all)
    return calls
