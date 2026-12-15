"""Création de l'application FastAPI.

Lancement depuis la racine du projet :
    uvicorn app.api.main:app --reload
Documentation interactive : http://localhost:8000/docs
"""

from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(
    title="TechCrunch Scraper API",
    description="Consultation des articles TechCrunch récupérés par le scraper.",
    version="1.0.0",
)

app.include_router(router)


@app.get("/", tags=["Accueil"])
def root():
    """Page d'accueil : indique où trouver la documentation."""
    return {"message": "API TechCrunch Scraper", "documentation": "/docs"}
