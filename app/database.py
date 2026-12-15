"""Connexion à la base MySQL, partagée par le scraper et l'API."""

import mysql.connector

from app import config


def get_connection():
    """Ouvre et renvoie une nouvelle connexion à la base MySQL."""
    return mysql.connector.connect(
        host=config.MYSQL_HOST,
        port=config.MYSQL_PORT,
        user=config.MYSQL_USER,
        password=config.MYSQL_PASSWORD,
        database=config.MYSQL_DATABASE,
        charset="utf8mb4",
    )
