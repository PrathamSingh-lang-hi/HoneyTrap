
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")

    DATABASE_PATH = os.environ.get(
        "DATABASE_PATH",
        str(BASE_DIR / "database" / "honeytrap.db")
    )

    # Public demonstration mode
    DEMO_MODE = os.environ.get("DEMO_MODE", "false").lower() == "true"

    DEBUG = False
    TESTING = False

    ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")

    MAX_CONTENT_LENGTH = 1024 * 1024
