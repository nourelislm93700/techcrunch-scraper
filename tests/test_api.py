"""Tests d'intégration de l'API : requête HTTP -> route -> SQL -> réponse JSON."""

import pytest

pytestmark = pytest.mark.integration


def test_articles_filtres_tries_avec_total(api_client, fake_db):
    response = api_client.get("/articles?category=cryptocurrency&search=bitcoin&sort=asc&limit=5")

    assert response.status_code == 200
    assert response.headers["X-Total-Count"] == "42"
    assert response.json()[0]["title"] == "Bitcoin hits a new record"

    count_query, count_params = fake_db[0]
    page_query, page_params = fake_db[1]
    assert count_params == ("cryptocurrency", "%bitcoin%")
    assert "ORDER BY a.published_at ASC" in page_query
    assert page_params == ("cryptocurrency", "%bitcoin%", 5, 0)


def test_interface_web_et_fichiers_statiques(api_client):
    page = api_client.get("/")
    css = api_client.get("/static/style.css")
    js = api_client.get("/static/app.js")

    assert page.status_code == 200
    assert "Les articles" in page.text
    assert css.status_code == 200 and "text/css" in css.headers["content-type"]
    assert js.status_code == 200
