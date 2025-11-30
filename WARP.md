# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project overview

Flask-based personalized news aggregator with user authentication, SQLite/SQLAlchemy persistence, NewsAPI + GNews ingestion, a simple TF-IDF + Logistic Regression classifier, and a content-based recommender.

## Core commands

All commands assume the repo root as the working directory.

### Environment and dependencies

```bash
python -m venv .venv
# On Unix
source .venv/bin/activate
# On Windows (PowerShell)
.venv\\Scripts\\Activate.ps1

# Install dependencies and initialize the database
python -m scripts.setup
```

### ML pipeline and data seeding

```bash
# Train the toy TF-IDF + Logistic Regression model
python -m scripts.train_model

# Seed the database with articles from NewsAPI and GNews
# Requires NEWSAPI_KEY and GNEWS_KEY set (e.g. via .env)
python -m scripts.seed_db
```

### Running the application

```bash
# Local dev server (debug mode)
python run.py
```

The app serves HTTP on `http://127.0.0.1:5000/` by default.

### Tests

```bash
# Run the full test suite
pytest

# Run a single test file
pytest tests/test_basic.py

# Run a single test function
pytest tests/test_basic.py::test_user_password_hashing
```

### Docker

There is a single-stage Dockerfile suitable for local builds:

```bash
# Build image
docker build -t personalized-news-aggregator .

# Run container (expects configuration via env / --env-file)
docker run --rm -p 5000:5000 --env-file .env personalized-news-aggregator
```

## Configuration model

Configuration is centralized in `app.config.Config` and driven primarily by environment variables (see `.env.example`). Key aspects:

- **Instance directory**: `instance/` (created automatically) holds the SQLite database (`news.db`), Flask-Session data (`instance/flask_session/`), and ML artifacts under `instance/models/`.
- **Database**: `SQLALCHEMY_DATABASE_URI` defaults to a SQLite file in `instance/news.db`; override to use Postgres/MySQL.
- **Sessions**: Server-side sessions via Flask-Session with `SESSION_TYPE` (default `filesystem`) and `SESSION_FILE_DIR` pointing into `instance/`.
- **ML artifact paths**: `ML_MODEL_PATH` and `TFIDF_VECTORIZER_PATH` control where the TF-IDF + Logistic Regression pipeline is stored.
- **News providers**: `NEWSAPI_KEY` and `GNEWS_KEY` configure the external APIs used by the seeding script.
- **Recommender tuning**: `RECOMMENDER_MAX_ARTICLES` and `CATEGORY_BOOST` control feed size and category boosting strength.
- **Optional sentence-transformers**: `USE_SENTENCE_TRANSFORMERS=1` enables an optional sentence-transformers encoder (if the dependency is installed).

## High-level architecture

### Application factory and entrypoint

- `run.py` is the primary entrypoint: it imports `create_app` and `ensure_db`, instantiates the Flask app, ensures all database tables exist, and runs the dev server.
- `app.__init__.py` exposes `create_app(config_class: type[Config] | None = None)`, which:
  - Creates the Flask instance (`instance_relative_config=True`) so that `instance/` is used for per-environment state.
  - Loads configuration from `app.config.Config` (or an override class).
  - Initializes core extensions from `app.extensions` (SQLAlchemy and Bcrypt) and Flask-Session.
  - Registers three blueprints: `auth`, `dashboard`, and `news` (with `/news` URL prefix).
  - Exposes a lightweight `/health` route for basic liveness checks.

### Persistence and domain model

- `app.extensions` defines shared extension instances:
  - `db`: SQLAlchemy ORM handle.
  - `bcrypt`: password hashing utility.
- `app.models` defines the core domain entities:
  - `User`: authentication identity with unique `username` and `email`, a bcrypt-hashed password, and helper methods `set_password` and `check_password`.
  - `Article`: normalized news article representation (source, title, description, URL, image, timestamps, category, language) plus `text_for_ml()` to provide text for feature extraction.
  - `InteractionType`: simple namespace for interaction type constants (`VIEW`, `CLICK`, `LIKE`).
  - `Interaction`: join model between `User` and `Article`, recording interaction `type` and `created_at`; includes a composite index for `(user_id, article_id)`.
  - `ensure_db()`: convenience helper that uses the Flask app context to `db.create_all()` and ensure all tables are created.

### HTTP layer and blueprints

The web UI is composed from three blueprints, each with its own routes and templates (under `app/templates/`):

- **Authentication (`app.auth`)**
  - `auth_bp` blueprint defined in `app/auth/__init__.py` with templates in `templates/auth/`.
  - `app/auth/routes.py` implements:
    - `/register`: handles user sign-up, validation, uniqueness checks on username/email, and password hashing.
    - `/login`: allows login via email or username, validates credentials via `User.check_password`, and stores the authenticated user ID in the server-side session (`session["user_id"]`).
    - `/logout`: clears `session["user_id"]` and redirects to the login page.

- **Dashboard (`app.dashboard`)**
  - `dashboard_bp` is defined in `app/dashboard/__init__.py` with templates in `templates/dashboard/`.
  - `app/dashboard/routes.py` defines the root route `/`:
    - Redirects anonymous users to `auth.login` if no `user_id` is in the session.
    - Loads the `User` by `user_id` and obtains a personalized article feed from `app.news.recommender.get_personalized_feed`.
    - Renders `dashboard/index.html` with the current user and their recommended articles.

- **News browsing (`app.news`)**
  - `news_bp` is defined in `app/news/__init__.py` with templates in `templates/news/` and routes mounted under `/news`.
  - `app/news/routes.py` provides a list view of articles:
    - Fetches articles ordered by `published_at` (newest first, nulls last).
    - Supports optional category filtering via the `category` query parameter.
    - Limits the feed to a reasonable number of items (e.g., 50) for performance.

### News ingestion and ML components

The `app.news` package encapsulates all news ingestion and recommendation logic:

- **External API clients (`app.news.api_clients`)**
  - `fetch_newsapi_top_headlines(...)`: calls the NewsAPI `top-headlines` endpoint using the configured `NEWSAPI_KEY`, returning a normalized list of article dictionaries.
  - `fetch_gnews_top_headlines(...)`: calls the GNews `top-headlines` endpoint using `GNEWS_KEY` and returns article dictionaries with consistent fields (IDs, titles, URLs, images, timestamps, categories, languages).
  - Both clients use a shared `_parse_datetime` helper that tolerates minor format variations in provider timestamps.

- **ML pipeline (`app.news.ml_pipeline`)**
  - `get_model_paths()`: computes and creates (if necessary) the filesystem locations for the TF-IDF + Logistic Regression model and its vectorizer, using the configured ML paths.
  - `train_tfidf_logreg(texts, labels)`: builds a `sklearn` pipeline of `TfidfVectorizer(max_features=5000, ngram_range=(1, 2))` and `LogisticRegression(max_iter=1000)`, trains it on the provided texts/labels, and persists the pipeline via `joblib`.
  - `load_tfidf_logreg()`: loads the persisted pipeline if present, otherwise returns `None`.
  - `get_sentence_transformer_embedder()`: optionally exposes a sentence-transformers encoder when `USE_SENTENCE_TRANSFORMERS` is enabled, deferring import and raising an explicit error if the library is not installed.

- **Content-based recommender (`app.news.recommender`)**
  - `_get_user_liked_articles(user)`: derives the set of recent liked articles from the `Interaction` table for a given user.
  - `_build_tfidf_corpus(articles)`: constructs a TF-IDF vectorizer and matrix over the candidate article texts using `Article.text_for_ml()`.
  - `get_personalized_feed(user, limit=None)`: primary entrypoint for ranking articles:
    - For anonymous users or users with no interactions, falls back to the latest articles ordered by `published_at` (cold-start behavior).
    - For engaged users, selects a recent candidate pool, builds a TF-IDF representation, and computes cosine similarity between the user profile (mean embedding of liked articles) and each candidate.
    - Applies category-based boosting, controlled via `CATEGORY_BOOST`, for candidates whose categories match the users liked categories.
    - Returns the top-N ranked articles according to similarity and boosts.

### Utility scripts

The `scripts/` package contains small, focused scripts that orchestrate app and ML behavior via the public APIs:

- `scripts.setup`: installs Python dependencies via `pip install -r requirements.txt`, creates the Flask app, and ensures the database schema exists (`ensure_db()`).
- `scripts.train_model`: constructs a small, hard-coded labelled corpus and calls `train_tfidf_logreg` to train and persist the classifier.
- `scripts.seed_db`: creates a Flask app context, fetches top headlines from both NewsAPI and GNews, normalizes them via `api_clients`, and persists deduplicated `Article` rows into the database.

### Tests

- The primary test module is `tests/test_basic.py`:
  - Verifies that `create_app()` returns a Flask instance.
  - Checks `User` password hashing and verification behavior.
  - Ensures `get_personalized_feed(None, limit=5)` behaves correctly in a cold-start scenario and always returns a list.

Tests expect an ephemeral SQLite schema to be creatable via `ensure_db()` and rely on the same app factory used in production code.
