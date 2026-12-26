
from database.db import get_connection
from datetime import datetime, timezone


def log_event(source_ip, event_type, description, risk_score):
    """
    Store a honeypot security event in the SQLite database.
    """

    timestamp = datetime.now(timezone.utc).isoformat()

    try:
        with get_connection() as connection:
            connection.execute(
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
                (
                    timestamp,
                    source_ip,
                    event_type,
                    description,
                    risk_score
                )
            )

        print(
            f"[EVENT LOGGED] {source_ip} | "
            f"{event_type} | Risk: {risk_score}"
        )

    except Exception as error:
        print(f"[DATABASE ERROR] Failed to log event: {error}")
