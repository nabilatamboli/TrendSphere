from flask import render_template, session, redirect, url_for, flash, request

from ..extensions import db
from ..models import User, Article, Interaction, InteractionType
from ..news.recommender import get_personalized_feed
from . import dashboard_bp


@dashboard_bp.route("/")
def index():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.login"))

    user = User.query.get(user_id)

    view = request.args.get("view", "for_you")
    selected_category = request.args.get("category")

    if view == "latest":
        articles = (
            Article.query.order_by(Article.published_at.desc().nullslast())
            .limit(30)
            .all()
        )
    elif view == "category" and selected_category:
        articles = (
            Article.query.filter_by(category=selected_category)
            .order_by(Article.published_at.desc().nullslast())
            .limit(30)
            .all()
        )
    else:
        view = "for_you"
        articles = get_personalized_feed(user)

    likes = Interaction.query.filter_by(user_id=user.id, type=InteractionType.LIKE).all()
    like_count = len(likes)
    liked_categories = sorted({i.article.category for i in likes if i.article and i.article.category})
    liked_article_ids = {i.article_id for i in likes}

    all_categories = [
        c[0]
        for c in db.session.query(Article.category)
        .filter(Article.category.isnot(None))
        .distinct()
        .order_by(Article.category.asc())
    ]

    return render_template(
        "dashboard/index.html",
        user=user,
        articles=articles,
        like_count=like_count,
        liked_categories=liked_categories,
        liked_article_ids=liked_article_ids,
        view=view,
        selected_category=selected_category,
        all_categories=all_categories,
    )


@dashboard_bp.route("/like/<int:article_id>", methods=["POST"])
def like_article(article_id: int):
    """Record a 'LIKE' interaction for the current user and article."""

    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.login"))

    user = User.query.get_or_404(user_id)
    article = Article.query.get_or_404(article_id)

    existing = Interaction.query.filter_by(
        user_id=user.id,
        article_id=article.id,
        type=InteractionType.LIKE,
    ).first()

    if existing:
        db.session.delete(existing)
        db.session.commit()
        flash("Removed from your likes.", "info")
    else:
        db.session.add(
            Interaction(user_id=user.id, article_id=article.id, type=InteractionType.LIKE)
        )
        db.session.commit()
        flash("Saved to your likes.", "success")

    next_url = request.form.get("next") or url_for("dashboard.index")
    return redirect(next_url)


@dashboard_bp.route("/likes")
def likes():
    """Display all articles the current user has liked."""

    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.login"))

    user = User.query.get_or_404(user_id)
    interactions = (
        Interaction.query.filter_by(user_id=user.id, type=InteractionType.LIKE)
        .order_by(Interaction.created_at.desc())
        .all()
    )
    articles = [i.article for i in interactions if i.article]
    like_count = len(articles)
    liked_article_ids = {i.article_id for i in interactions}

    return render_template(
        "dashboard/likes.html",
        user=user,
        articles=articles,
        like_count=like_count,
        liked_article_ids=liked_article_ids,
    )
