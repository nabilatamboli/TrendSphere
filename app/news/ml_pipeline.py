from __future__ import annotations

from pathlib import Path
from typing import Iterable

import joblib
from flask import current_app
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


def get_model_paths() -> tuple[Path, Path]:
    model_path = Path(current_app.config["ML_MODEL_PATH"])
    vectorizer_path = Path(current_app.config["TFIDF_VECTORIZER_PATH"])
    model_path.parent.mkdir(parents=True, exist_ok=True)
    vectorizer_path.parent.mkdir(parents=True, exist_ok=True)
    return model_path, vectorizer_path


def train_tfidf_logreg(texts: Iterable[str], labels: Iterable[str]) -> Pipeline:
    pipeline: Pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
            ("clf", LogisticRegression(max_iter=1000)),
        ]
    )
    pipeline.fit(list(texts), list(labels))

    model_path, _ = get_model_paths()
    joblib.dump(pipeline, model_path)
    return pipeline


def load_tfidf_logreg() -> Pipeline | None:
    model_path, _ = get_model_paths()
    if not model_path.exists():
        return None
    return joblib.load(model_path)


def get_sentence_transformer_embedder():
    """Optional sentence-transformers encoder.

    If USE_SENTENCE_TRANSFORMERS is enabled, this will lazily import and return
    a callable that maps a list of texts to embeddings.
    """

    if not current_app.config.get("USE_SENTENCE_TRANSFORMERS"):
        return None

    try:
        from sentence_transformers import SentenceTransformer
    except Exception as exc:  # pragma: no cover - optional dependency
        raise RuntimeError("sentence-transformers is not installed") from exc

    model = SentenceTransformer("all-MiniLM-L6-v2")
    return model.encode
