
import sys
from pathlib import Path
from datetime import datetime, timedelta, timezone

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.db import initialize_database, get_connection


def seed_demo_data():
    """Populate the separate demo database with synthetic events."""

    initialize_database()

    now = datetime.now(timezone.utc)
    demo_events = []

    # Synthetic SSH authentication attempts
    for i in range(7):
        demo_events.append((
            (now - timedelta(minutes=i * 2)).isoformat(),
            "198.51.100.23",
            "SSH_AUTH_ATTEMPT",
            f"Demo SSH authentication attempt #{i + 1}",
            25
        ))

    # Synthetic suspicious HTTP requests
    paths = [
        "/admin",
        "/wp-admin",
        "/.env",
        "/phpmyadmin",
        "/config",
        "/backup",
        "/server-status",
        "/login",
        "/robots.txt",
        "/api/debug",
        "/database",
        "/.git/config"
    ]

    for i, path in enumerate(paths):
        demo_events.append((
            (now - timedelta(minutes=i * 2)).isoformat(),
            "203.0.113.45",
            "SUSPICIOUS_PATH",
            f"Demo HTTP request: GET {path}",
            70
        ))

    # Synthetic low-risk HTTP requests
    for i in range(3):
        demo_events.append((
            (now - timedelta(minutes=i * 5)).isoformat(),
            "192.0.2.10",
            "HTTP_REQUEST",
            "Demo normal HTTP request",
            10
        ))

    # Insert only if the demo database is empty
    with get_connection() as connection:
        existing = connection.execute(
            "SELECT COUNT(*) FROM events"
        ).fetchone()[0]

        if existing > 0:
            print("Demo database already contains data.")
            print(f"Existing events: {existing}")
            print("Skipping seed to prevent duplicates.")
            return

        connection.executemany(
            """
            INSERT INTO events (
                timestamp,
                source_ip,
                event_type,
                description,
                risk_score
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            demo_events
        )

        connection.commit()

    print("Demo database populated successfully.")
    print(f"Synthetic events inserted: {len(demo_events)}")


if __name__ == "__main__":
    seed_demo_data()
