"""Tests de validation : l'API refuse proprement les entrées invalides."""

import pytest

pytestmark = pytest.mark.validation


def test_parametres_invalides_refuses_avec_422(api_client, fake_db):
    invalid_urls = [
        "/articles?limit=0",        # limit doit être >= 1
        "/articles?limit=101",      # limit doit être <= 100
        "/articles?offset=-1",      # offset doit être >= 0
        "/articles?sort=random",    # sort doit valoir asc ou desc
        "/articles?limit=abc",      # limit doit être un nombre
    ]
    for url in invalid_urls:
        assert api_client.get(url).status_code == 422, url

    assert fake_db == []  # aucune requête SQL n'a été envoyée


def test_article_inexistant_ou_id_invalide(api_client, fake_db):
    missing = api_client.get("/articles/999")
    not_a_number = api_client.get("/articles/abc")

    assert missing.status_code == 404
    assert missing.json() == {"detail": "Article introuvable"}
    assert not_a_number.status_code == 422
