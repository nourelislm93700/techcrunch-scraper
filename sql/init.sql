-- Création des tables du projet techcrunch-scraper
-- Exécuté automatiquement par MySQL au premier démarrage



-- Les catégories TechCrunch (cryptocurrency, apps, ...)
CREATE TABLE IF NOT EXISTS categories (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Les articles récupérés par le scraper
CREATE TABLE IF NOT EXISTS articles (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    title        VARCHAR(500) NOT NULL,
    url          VARCHAR(500) NOT NULL UNIQUE,
    author       VARCHAR(255),
    published_at DATETIME,
    category_id  INT NOT NULL,
    scraped_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_articles_category
        FOREIGN KEY (category_id) REFERENCES categories(id),

    INDEX idx_articles_published_at (published_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;