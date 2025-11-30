# Personalized News Aggregator (Flask)

A Flask-based personalized news aggregator with authentication, news API fetchers (NewsAPI + GNews), a simple ML classification pipeline (TF-IDF + Logistic Regression), and a content-based recommender.

## Features
- User registration and login (username/email + bcrypt + Flask-Session)
- SQLite by default; override `SQLALCHEMY_DATABASE_URI` for Postgres/MySQL
- News fetching via NewsAPI and GNews (API keys required)
- TF-IDF + Logistic Regression classifier with optional sentence-transformers
- Content-based recommendation with category boosting
- Dockerfile and GitHub Actions CI

## Quickstart

```bash
# 1. (Recommended) create and activate a virtualenv
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate

# 2. Install dependencies and initialize DB
python -m scripts.setup

# 3. Train the toy ML model
python -m scripts.train_model

# 4. (Optional) Seed the database with real articles
# Make sure you have NEWSAPI_KEY and GNEWS_KEY configured (see .env.example)
python -m scripts.seed_db

# 5. Run the app
python run.py
```

The app will be available at `http://127.0.0.1:5000/`.

## Configuration

Copy `.env.example` to `.env` and adjust values as needed. Key settings:
- `SQLALCHEMY_DATABASE_URI` — set to a Postgres/MySQL URI for production
- `NEWSAPI_KEY`, `GNEWS_KEY` — API keys for the news providers
- `USE_SENTENCE_TRANSFORMERS=1` to enable sentence-transformers (if installed)

## Tests

Run tests with:

```bash
pytest
```
