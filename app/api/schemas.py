"""Format des données renvoyées par l'API (modèles Pydantic).

FastAPI utilise ces modèles pour valider les réponses
et pour générer la documentation automatique sur /docs.
"""

from datetime import datetime

from pydantic import BaseModel


class Article(BaseModel):
    id: int
    title: str
    url: str
    author: str | None
    published_at: datetime | None
    category: str
    scraped_at: datetime


class Category(BaseModel):
    id: int
    name: str
    article_count: int
