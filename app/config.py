import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "SQLALCHEMY_DATABASE_URI",
        f"sqlite:///{(INSTANCE_DIR / 'news.db').as_posix()}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Flask-Session (server-side sessions)
    SESSION_TYPE = os.getenv("SESSION_TYPE", "filesystem")
    SESSION_FILE_DIR = os.getenv("SESSION_FILE_DIR", str(INSTANCE_DIR / "flask_session"))
    SESSION_PERMANENT = False

    # ML / Recommender
    ML_MODEL_PATH = os.getenv("ML_MODEL_PATH", str(INSTANCE_DIR / "models" / "news_lr.joblib"))
    TFIDF_VECTORIZER_PATH = os.getenv(
        "TFIDF_VECTORIZER_PATH", str(INSTANCE_DIR / "models" / "tfidf_vectorizer.joblib")
    )
    USE_SENTENCE_TRANSFORMERS = os.getenv("USE_SENTENCE_TRANSFORMERS", "0") == "1"

    # News APIs (placeholders)
    NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "YOUR_NEWSAPI_KEY_HERE")
    GNEWS_KEY = os.getenv("GNEWS_KEY", "YOUR_GNEWS_KEY_HERE")

    # Recommendation settings
    RECOMMENDER_MAX_ARTICLES = int(os.getenv("RECOMMENDER_MAX_ARTICLES", "50"))
    CATEGORY_BOOST = float(os.getenv("CATEGORY_BOOST", "1.5"))
