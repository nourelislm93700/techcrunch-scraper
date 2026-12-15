"""Tests unitaires du parser : extraction des articles depuis le HTML."""

from datetime import datetime

import pytest

from app.scraper.parser import has_next_page, parse_articles, parse_date

pytestmark = pytest.mark.unit


def test_trouve_tous_les_articles_de_la_page(category_html):
    assert len(parse_articles(category_html)) == 3


def test_extrait_titre_url_auteur_et_date(category_html):
    first = parse_articles(category_html)[0]

    assert first["title"].startswith("A crypto wunderkind raised $35M")
    assert first["url"].startswith("https://techcrunch.com/2026/12/08/")
    assert first["author"] == "Julie Bort"
    # 08:41 à San Francisco (UTC-8) = 16:41 en UTC
    assert first["published_at"] == datetime(2026, 12, 8, 16, 41)


def test_plusieurs_auteurs_sont_regroupes():
    html = """
    <li class="wp-block-post">
      <a class="loop-card__title-link" href="https://techcrunch.com/x/">Titre</a>
      <a class="loop-card__author">Alice</a>
      <a class="loop-card__author">Bob</a>
    </li>
    """
    assert parse_articles(html)[0]["author"] == "Alice, Bob"


def test_bloc_sans_lien_est_ignore():
    html = '<li class="wp-block-post"><div>Publicité</div></li>'
    assert parse_articles(html) == []


def test_detection_de_la_page_suivante_et_date_invalide(category_html):
    assert has_next_page(category_html) is True
    assert has_next_page("<html><body></body></html>") is False
    assert parse_date("pas une date") is None
