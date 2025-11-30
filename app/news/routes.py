from flask import render_template, request
from sqlalchemy import or_

from ..models import Article
from . import news_bp


@news_bp.route("/")
def list_articles():
    query = Article.query.order_by(Article.published_at.desc().nullslast())

    category = request.args.get("category")
    if category:
        query = query.filter_by(category=category)

    q = request.args.get("q")
    if q:
        like_pattern = f"%{q}%"
        query = query.filter(
            or_(
                Article.title.ilike(like_pattern),
                Article.description.ilike(like_pattern),
                Article.source.ilike(like_pattern),
            )
        )

    articles = query.limit(50).all()
    return render_template("news/feed.html", articles=articles, selected_category=category)
