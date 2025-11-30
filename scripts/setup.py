"""Project setup script: install dependencies (if in virtualenv) and create DB.

Usage:
    python -m scripts.setup
"""

from __future__ import annotations

import subprocess
import sys

from app import create_app
from app.models import ensure_db


def main() -> None:
    # Install dependencies using pip
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

    app = create_app()
    with app.app_context():
        ensure_db()


if __name__ == "__main__":
    main()
