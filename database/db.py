
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "honeytrap.db"

def get_connection():
    """Create and return a database connection."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    """Create the events and IP intelligence tables."""

    with get_connection() as connection:

        # Store honeypot events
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

        # Cache IP intelligence results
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
    print("Events and IP intelligence tables are ready.")
