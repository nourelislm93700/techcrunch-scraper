"""Les points d'accès (endpoints) de l'API."""

from typing import Literal

from fastapi import APIRouter, HTTPException, Query, Response

from app.api.schemas import Article, Category
from app.database import get_connection

router = APIRouter()

# Requête de base : chaque article avec le nom de sa catégorie
ARTICLE_SELECT = """
    SELECT a.id, a.title, a.url, a.author, a.published_at, a.scraped_at,
           c.name AS category
    FROM articles a
    JOIN categories c ON c.id = a.category_id
"""


def fetch_all(query: str, params: tuple = ()) -> list[dict]:
    """Exécute une requête SELECT et renvoie les lignes sous forme de dictionnaires."""
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        connection.close()


@router.get(
    "/articles",
    response_model=list[Article],
    tags=["Articles"],
    responses={
        200: {
            "headers": {
                "X-Total-Count": {
                    "description": "Nombre total d'articles correspondant aux filtres",
                    "schema": {"type": "integer"},
                }
            }
        }
    },
)
def list_articles(
    response: Response,
    category: str | None = Query(None, description="Filtrer par catégorie, ex : cryptocurrency"),
    search: str | None = Query(None, description="Mot à chercher dans les titres, ex : bitcoin"),
    sort: Literal["desc", "asc"] = Query("desc", description="Ordre des dates : desc (récent d'abord) ou asc"),
    limit: int = Query(20, ge=1, le=100, description="Nombre d'articles à renvoyer"),
    offset: int = Query(0, ge=0, description="Nombre d'articles à sauter (pagination)"),
):
    """Liste les articles, avec filtres, recherche, tri et pagination.

    Le nombre total de résultats est renvoyé dans l'en-tête `X-Total-Count`.
    """
    conditions = []
    params = []

    if category:
        conditions.append("c.name = %s")
        params.append(category)
    if search:
        conditions.append("a.title LIKE %s")
        params.append(f"%{search}%")

    where = " WHERE " + " AND ".join(conditions) if conditions else ""

    # Nombre total de résultats, pour que l'utilisateur sache combien de pages existent
    total = fetch_all(
        "SELECT COUNT(*) AS total FROM articles a JOIN categories c ON c.id = a.category_id" + where,
        tuple(params),
    )[0]["total"]
    response.headers["X-Total-Count"] = str(total)

    # `sort` ne peut valoir que "asc" ou "desc" (vérifié par FastAPI) : on peut l'insérer sans risque
    query = ARTICLE_SELECT + where + f" ORDER BY a.published_at {sort.upper()} LIMIT %s OFFSET %s"
    return fetch_all(query, tuple(params + [limit, offset]))


@router.get("/articles/{article_id}", response_model=Article, tags=["Articles"])
def get_article(article_id: int):
    """Renvoie le détail d'un article à partir de son id."""
    rows = fetch_all(ARTICLE_SELECT + " WHERE a.id = %s", (article_id,))
    if not rows:
        raise HTTPException(status_code=404, detail="Article introuvable")
    return rows[0]


@router.get("/categories", response_model=list[Category], tags=["Catégories"])
def list_categories():
    """Liste les catégories avec le nombre d'articles de chacune."""
    return fetch_all(
        """
        SELECT c.id, c.name, COUNT(a.id) AS article_count
        FROM categories c
        LEFT JOIN articles a ON a.category_id = c.id
        GROUP BY c.id, c.name
        ORDER BY c.name
        """
    )
