# Image Python commune au scraper et à l'API
FROM python:3.12-slim

# Pas de fichiers .pyc, et affichage immédiat des logs dans le terminal
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /code

# On installe les dépendances avant de copier le code :
# Docker garde cette étape en cache tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

# Commande par défaut : lancer l'API (le scraper la remplace dans docker-compose.yml)
CMD ["uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]