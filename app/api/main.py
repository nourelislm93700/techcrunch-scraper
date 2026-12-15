"""Création de l'application FastAPI.

Lancement depuis la racine du projet :
    uvicorn app.api.main:app --reload
Interface web : http://localhost:8000
Documentation interactive : http://localhost:8000/docs
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="TechCrunch Scraper API",
    description="Consultation des articles TechCrunch récupérés par le scraper.",
    version="1.2.0",
)

app.include_router(router)

# Fichiers de l'interface web (CSS...) servis sur /static
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def home():
    """Page d'accueil : l'interface web pour parcourir les articles."""
    return FileResponse(STATIC_DIR / "index.html")
