from app import create_app
from app.models import ensure_db


app = create_app()


if __name__ == "__main__":
    # Ensure DB tables exist before serving
    with app.app_context():
        ensure_db()
    app.run(debug=True)
