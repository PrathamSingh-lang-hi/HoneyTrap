import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")

    DATABASE_PATH = BASE_DIR / "database" / "honeytrap.db"

    DEBUG = False
    TESTING = False

    ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")

    MAX_CONTENT_LENGTH = 1024 * 1024
