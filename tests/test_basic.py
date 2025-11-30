from app import create_app
from app.models import User, ensure_db
from app.news.recommender import get_personalized_feed


def test_app_factory_creates_app():
    app = create_app()
    assert app is not None


def test_user_password_hashing(tmp_path, monkeypatch):
    app = create_app()
    with app.app_context():
        ensure_db()
        user = User(username="alice", email="alice@example.com")
        user.set_password("secret")
        assert user.check_password("secret")
        assert not user.check_password("wrong")


def test_recommender_cold_start_returns_list():
    app = create_app()
    with app.app_context():
        ensure_db()
        articles = get_personalized_feed(None, limit=5)
        assert isinstance(articles, list)
