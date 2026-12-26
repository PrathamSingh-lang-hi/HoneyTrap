
from intelligence.ip_lookup import lookup_ip
from flask import Flask, jsonify, render_template
from config import Config
from database.db import initialize_database, get_connection
from detection.engine import fetch_recent_events, analyze_events
import ipaddress

app = Flask(
    __name__,
    template_folder="dashboard/templates",
    static_folder="dashboard/static"
)

app.config.from_object(Config)
initialize_database()

def demo_mode():
    return app.config.get("DEMO_MODE", False)


def disabled_in_demo():
    return jsonify({
        "error": "This feature is disabled in public demo mode."
    }), 403


# Home route
@app.route("/")
def home():
    return render_template("home.html")


# Dashboard route
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# Health check
@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "mode": "demo" if demo_mode() else "local"
    })


# Recent security events
@app.route("/events")
def get_events():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, timestamp, source_ip, event_type,
                   description, risk_score
            FROM events
            ORDER BY id DESC
            LIMIT 50
            """
        ).fetchall()

    return jsonify([dict(row) for row in rows])


# Threat alerts
@app.route("/alerts")
def get_alerts():
    events = fetch_recent_events()
    alerts = analyze_events(events)

    return jsonify({
        "total_alerts": len(alerts),
        "alerts": alerts
    })


# Security statistics
@app.route("/stats")
def get_stats():
    with get_connection() as connection:

        total = connection.execute(
            "SELECT COUNT(*) FROM events"
        ).fetchone()[0]

        high_risk = connection.execute(
            "SELECT COUNT(*) FROM events WHERE risk_score >= 70"
        ).fetchone()[0]

        ssh = connection.execute(
            "SELECT COUNT(*) FROM events WHERE event_type = 'SSH_AUTH_ATTEMPT'"
        ).fetchone()[0]

        http = connection.execute(
            "SELECT COUNT(*) FROM events WHERE event_type = 'SUSPICIOUS_PATH'"
        ).fetchone()[0]

    events = fetch_recent_events()
    alerts = analyze_events(events)

    return jsonify({
        "total_events": total,
        "high_risk_events": high_risk,
        "ssh_attempts": ssh,
        "http_requests": http,
        "active_alerts": len(alerts),
        "critical_alerts": sum(
            1 for alert in alerts
            if alert["severity"] == "CRITICAL"
        ),
        "high_alerts": sum(
            1 for alert in alerts
            if alert["severity"] == "HIGH"
        )
    })


# Manual IP intelligence lookup
@app.route("/ip/<ip_address>")
def ip_intelligence(ip_address):

    if demo_mode():
        return disabled_in_demo()

    result = lookup_ip(ip_address)

    if result["status"] == "invalid":
        return jsonify(result), 400

    return jsonify(result)


# Automatic suspicious IP intelligence
@app.route("/ip-intelligence")
def automatic_ip_intelligence():

    if demo_mode():
        return disabled_in_demo()

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT DISTINCT source_ip
            FROM events
            ORDER BY source_ip
        """).fetchall()

    results = []

    for row in rows:
        source_ip = row["source_ip"]

        try:
            ip = ipaddress.ip_address(source_ip)

            if not ip.is_global:
                continue

            intelligence = lookup_ip(str(ip))
            results.append(intelligence)

        except ValueError:
            continue

    return jsonify({
        "total_ips": len(results),
        "intelligence": results
    })


# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Resource not found"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "error": "Internal server error"
    }), 500


if __name__ == "__main__":
    initialize_database()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
