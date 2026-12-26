
from datetime import datetime, timedelta, timezone
from collections import defaultdict

from database.db import get_connection


# Detection configuration
TIME_WINDOW_MINUTES = 5
SSH_THRESHOLD = 5
HTTP_THRESHOLD = 10
HIGH_RISK_THRESHOLD = 70


def fetch_recent_events():
    """Fetch events recorded within the detection window."""

    cutoff = (
        datetime.now(timezone.utc)
        - timedelta(minutes=TIME_WINDOW_MINUTES)
    ).isoformat()

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, timestamp, source_ip, event_type,
                   description, risk_score
            FROM events
            WHERE timestamp >= ?
            ORDER BY timestamp DESC
            """,
            (cutoff,)
        ).fetchall()

    return [dict(row) for row in rows]


def analyze_events(events):
    """Analyze events and identify suspicious IP addresses."""

    ip_activity = defaultdict(list)

    for event in events:
        ip_activity[event["source_ip"]].append(event)

    alerts = []

    for ip, activity in ip_activity.items():

        ssh_attempts = sum(
            1 for event in activity
            if event["event_type"] == "SSH_AUTH_ATTEMPT"
        )

        suspicious_requests = sum(
            1 for event in activity
            if event["event_type"] == "SUSPICIOUS_PATH"
        )

        high_risk_events = sum(
            1 for event in activity
            if event["risk_score"] >= HIGH_RISK_THRESHOLD
        )

        total_events = len(activity)

        reasons = []

        if ssh_attempts >= SSH_THRESHOLD:
            reasons.append("Possible SSH brute-force activity")

        if suspicious_requests >= HTTP_THRESHOLD:
            reasons.append("Possible HTTP directory scanning")

        if high_risk_events >= 3:
            reasons.append("Repeated high-risk requests")

        if reasons:

            alerts.append({
                "source_ip": ip,
                "severity": (
                    "CRITICAL" if len(reasons) >= 2
                    else "HIGH"
                ),
                "total_events": total_events,
                "ssh_attempts": ssh_attempts,
                "suspicious_requests": suspicious_requests,
                "reasons": reasons
            })

    return alerts


def display_report(events, alerts):

    print("\n" + "=" * 55)
    print("           HONEYTRAP DETECTION ENGINE")
    print("=" * 55)

    print(f"\nEvents analyzed: {len(events)}")
    print(f"Detection window: {TIME_WINDOW_MINUTES} minutes")
    print(f"Alerts generated: {len(alerts)}")

    if not alerts:
        print("\n[+] No threshold-based threats detected.")

    for alert in alerts:

        print("\n" + "-" * 45)
        print(f"[{alert['severity']}] THREAT DETECTED")
        print(f"Source IP: {alert['source_ip']}")
        print(f"Total events: {alert['total_events']}")
        print(f"SSH attempts: {alert['ssh_attempts']}")
        print(
            f"Suspicious HTTP requests: "
            f"{alert['suspicious_requests']}"
        )

        for reason in alert["reasons"]:
            print(f"Reason: {reason}")

    print("\n" + "=" * 55)


def run_detection():

    events = fetch_recent_events()
    alerts = analyze_events(events)

    display_report(events, alerts)

    return alerts


if __name__ == "__main__":
    run_detection()
