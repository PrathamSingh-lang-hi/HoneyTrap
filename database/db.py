
import os
import sqlite3
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Use configured database path, or default to the local database
if os.environ.get("DEMO_MODE", "false").lower() == "true":
    DEFAULT_DB_PATH = BASE_DIR / "database" / "honeytrap_demo.db"
else:
    DEFAULT_DB_PATH = BASE_DIR / "database" / "honeytrap.db"

DB_PATH = Path(
    os.environ.get("DATABASE_PATH", str(DEFAULT_DB_PATH))
)

# Ensure database directory exists
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_connection():
    """Create and return a database connection."""
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create the events and IP intelligence tables."""

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                source_ip TEXT NOT NULL,
                event_type TEXT NOT NULL,
                description TEXT,
                risk_score INTEGER DEFAULT 0
                    CHECK(risk_score BETWEEN 0 AND 100)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS ip_intelligence (
                ip TEXT PRIMARY KEY,
                country TEXT,
                region TEXT,
                city TEXT,
                isp TEXT,
                organization TEXT,
                asn TEXT,
                domain TEXT,
                network_type TEXT,
                latitude REAL,
                longitude REAL,
                timezone TEXT,
                last_checked TEXT NOT NULL
            )
        """)

        connection.commit()


if __name__ == "__main__":
    initialize_database()
    print("HoneyTrap database initialized successfully.")
    print(f"Database location: {DB_PATH}")
