from __future__ import annotations

from typing import Iterable

import numpy as np
from flask import current_app
from sklearn.feature_extraction.text import TfidfVectorizer

from ..extensions import db
from ..models import Article, Interaction, InteractionType, User


def _get_user_liked_articles(user: User) -> list[Article]:
    if not user:
        return []
    interactions = (
        Interaction.query.filter_by(user_id=user.id, type=InteractionType.LIKE)
        .order_by(Interaction.created_at.desc())
        .limit(100)
        .all()
    )
    return [i.article for i in interactions]


def _build_tfidf_corpus(articles: Iterable[Article]):
    texts = [a.text_for_ml() for a in articles]
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(texts)
    return vectorizer, matrix


def get_personalized_feed(user: User | None, limit: int | None = None) -> list[Article]:
    """Return personalized feed for a user using content-based similarity.

    If the user has no likes yet, this falls back to latest articles.
    """

    limit = limit or int(current_app.config.get("RECOMMENDER_MAX_ARTICLES", 50))

    # Cold start: fallback to latest
    if user is None:
        return (
            Article.query.order_by(Article.published_at.desc().nullslast())
            .limit(limit)
            .all()
        )

    liked_articles = _get_user_liked_articles(user)
    if not liked_articles:
        return (
            Article.query.order_by(Article.published_at.desc().nullslast())
            .limit(limit)
            .all()
        )

    # Candidate set: latest N articles
    candidates = (
        Article.query.order_by(Article.published_at.desc().nullslast())
        .limit(limit * 4)
        .all()
    )

    if not candidates:
        return []

    # Build TF-IDF corpus over candidates
    vectorizer, matrix = _build_tfidf_corpus(candidates)

    # Build a pseudo-profile from liked articles
    liked_texts = [a.text_for_ml() for a in liked_articles]
    liked_vec = vectorizer.transform(liked_texts).mean(axis=0)

    # Compute cosine similarity
    sims = (matrix @ liked_vec.T).A.ravel()

    # Category boosting
    boost = float(current_app.config.get("CATEGORY_BOOST", 1.5))
    liked_categories = {a.category for a in liked_articles if a.category}
    if liked_categories:
        for idx, article in enumerate(candidates):
            if article.category in liked_categories:
                sims[idx] *= boost

    # Rank candidates
    order = np.argsort(-sims)
    ranked = [candidates[i] for i in order[:limit]]

    return ranked
