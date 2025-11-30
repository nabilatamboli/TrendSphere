# Personalized News Aggregator – Project Report

## Overview
This project is a Flask-based personalized news aggregator that combines user authentication, external news APIs, a lightweight ML classification pipeline, and a content-based recommender. It targets Python 3.11+ and uses SQLite by default with support for Postgres/MySQL via `SQLALCHEMY_DATABASE_URI`.

## Architecture
- `app/__init__.py`: Flask application factory, extension initialization, and blueprint registration.
- `app/config.py`: Central configuration including database URIs, session settings, ML model paths, and API keys.
- `app/extensions.py`: SQLAlchemy and bcrypt extension instances.
- `app/models.py`: ORM models for `User`, `Article`, and `Interaction` plus `ensure_db()` helper.
- `app/auth`: Authentication blueprint (`register`, `login`, `logout`).
- `app/dashboard`: Dashboard blueprint showing personalized recommendations.
- `app/news`: News browsing routes, API clients, ML pipeline, and recommender.
- `app/templates`: Jinja templates for auth, dashboard, and news views.

## Data and Persistence
- Default DB: SQLite file `instance/news.db`.
- Production DBs: override `SQLALCHEMY_DATABASE_URI` with Postgres/MySQL URIs.
- Models store user credentials (bcrypt-hashed passwords), articles (normalized fields from APIs), and user–article interactions.

## Machine Learning
- `app/news/ml_pipeline.py` implements TF-IDF + Logistic Regression using scikit-learn.
- Model and vectorizer artifacts are saved under `instance/models/` via joblib.
- Optional sentence-transformers encoder can be enabled through `USE_SENTENCE_TRANSFORMERS`.

## Recommendation Engine
- Implemented in `app/news/recommender.py`.
- Uses TF-IDF features over article text and computes cosine similarity between candidate articles and a user profile built from liked articles.
- Applies category boosting based on categories of user-liked articles.
- Falls back to a recency-based feed for cold-start users.

## External Integrations
- `app/news/api_clients.py` contains utilities for NewsAPI and GNews.
- API keys are read from environment/config and set as placeholders in `.env.example`.

## Automation Scripts
- `scripts/setup.py`: installs dependencies and creates the database.
- `scripts/train_model.py`: trains a toy classifier on a small sample dataset.
- `scripts/seed_db.py`: fetches and stores top headlines from both news providers.

## Deployment and CI
- `Dockerfile` builds a Python 3.11 image and runs `python run.py`.
- `.github/workflows/ci.yml` installs dependencies and runs `pytest` on each push/PR.

## Limitations and Future Work
- Current ML training uses a small toy dataset; in production it should be replaced with a larger, labeled corpus.
- Error handling and retries around external APIs can be expanded.
- A richer interaction model (ratings, bookmarks, feedback) could further improve personalization.
