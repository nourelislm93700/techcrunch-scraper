"""Enregistrement des articles dans la base MySQL."""

from app.database import get_connection


def get_or_create_category(cursor, name: str) -> int:
    """Renvoie l'id de la catégorie, en la créant si elle n'existe pas encore."""
    # INSERT IGNORE : si la catégorie existe déjà (nom UNIQUE), MySQL ne fait rien
    cursor.execute("INSERT IGNORE INTO categories (name) VALUES (%s)", (name,))
    cursor.execute("SELECT id FROM categories WHERE name = %s", (name,))
    return cursor.fetchone()[0]


def save_articles(articles: list[dict], category_name: str) -> int:
    """Enregistre les articles d'une catégorie et renvoie le nombre de nouveaux.

    Un article dont l'URL est déjà en base est ignoré (URL UNIQUE),
    ce qui permet de relancer le scraper sans créer de doublons.
    """
    connection = get_connection()
    try:
        cursor = connection.cursor()
        category_id = get_or_create_category(cursor, category_name)

        inserted = 0
        for article in articles:
            cursor.execute(
                """
                INSERT IGNORE INTO articles (title, url, author, published_at, category_id)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    article["title"],
                    article["url"],
                    article["author"],
                    article["published_at"],
                    category_id,
                ),
            )
            inserted += cursor.rowcount  # 1 si inséré, 0 si déjà présent

        connection.commit()
        return inserted
    finally:
        connection.close()
