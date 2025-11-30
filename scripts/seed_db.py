"""Seed the database with latest articles from NewsAPI and GNews.

Usage:
    python -m scripts.seed_db

Requires valid NEWSAPI_KEY and GNEWS_KEY configuration values.
"""

from __future__ import annotations

from app import create_app
from app.extensions import db
from app.models import Article
from app.news.api_clients import fetch_gnews_top_headlines, fetch_newsapi_top_headlines


def main() -> None:
    app = create_app()
    with app.app_context():
        articles_data = []
        articles_data.extend(fetch_newsapi_top_headlines())
        # Optional: comment out GNews if you don't have a valid key
        # articles_data.extend(fetch_gnews_top_headlines())
        for item in articles_data:
            if not item.get("url"):
                continue
            if Article.query.filter_by(url=item["url"]).first():
                continue

            article = Article(
                external_id=item.get("external_id"),
                source=item.get("source"),
                title=item.get("title") or "(no title)",
                description=item.get("description"),
                url=item.get("url"),
                image_url=item.get("image_url"),
                published_at=item.get("published_at"),
                category=item.get("category"),
                language=item.get("language"),
            )
            db.session.add(article)

        db.session.commit()


if __name__ == "__main__":
    main()
