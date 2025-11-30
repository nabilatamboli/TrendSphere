from flask import Flask
from flask_session import Session
from .extensions import db, bcrypt
from .config import Config


def create_app(config_class: type[Config] | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)

    # Load configuration
    config_obj = config_class or Config
    app.config.from_object(config_obj)

    # Initialize extensions
    db.init_app(app)
    bcrypt.init_app(app)
    Session(app)

    # Register blueprints
    from .auth.routes import auth_bp
    from .dashboard.routes import dashboard_bp
    from .news.routes import news_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(news_bp, url_prefix="/news")

    @app.route("/health")
    def health() -> dict:
        return {"status": "ok"}

    return app
