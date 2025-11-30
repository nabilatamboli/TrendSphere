"""Train a simple TF-IDF + Logistic Regression news classifier.

Usage:
    python -m scripts.train_model

This uses a small hard-coded toy dataset for demonstration.
"""

from __future__ import annotations

from app import create_app
from app.news.ml_pipeline import train_tfidf_logreg


def main() -> None:
    app = create_app()
    with app.app_context():
        texts = [
            "Stocks rally as tech leads market gains",
            "Local team wins championship after stunning comeback",
            "New smartphone release features advanced AI camera",
            "Government passes new climate change legislation",
        ]
        labels = ["business", "sports", "technology", "politics"]
        train_tfidf_logreg(texts, labels)


if __name__ == "__main__":
    main()
