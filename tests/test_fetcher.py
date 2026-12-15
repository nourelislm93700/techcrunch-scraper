"""Tests unitaires du fetcher : construction des URL et gestion des erreurs réseau."""

import pytest
import requests

from app.scraper import fetcher

pytestmark = pytest.mark.unit


class FakeResponse:
    def __init__(self, status_code, text=""):
        self.status_code = status_code
        self.text = text

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"Erreur {self.status_code}")


def test_construction_des_url_de_categorie():
    assert fetcher.build_category_url("apps") == "https://techcrunch.com/category/apps/"
    assert fetcher.build_category_url("apps", 2) == "https://techcrunch.com/category/apps/page/2/"


def test_page_introuvable_renvoie_none_sans_reessayer(monkeypatch, no_sleep):
    calls = []

    def fake_get(url, timeout):
        calls.append(url)
        return FakeResponse(404)

    monkeypatch.setattr(fetcher.session, "get", fake_get)

    assert fetcher.fetch_page("https://techcrunch.com/inconnue/") is None
    assert len(calls) == 1


def test_erreur_reseau_reessaie_trois_fois_puis_abandonne(monkeypatch, no_sleep):
    calls = []

    def fake_get(url, timeout):
        calls.append(url)
        raise requests.ConnectionError("pas de réseau")

    monkeypatch.setattr(fetcher.session, "get", fake_get)

    assert fetcher.fetch_page("https://techcrunch.com/") is None
    assert len(calls) == 3
