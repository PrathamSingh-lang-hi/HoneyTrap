
from flask import Flask, request, jsonify
from database.models import log_event

app = Flask(__name__)

HOST = "127.0.0.1"
PORT = 8080

# Suspicious URL patterns
SUSPICIOUS_PATHS = [
    "/.env",
    "/wp-admin",
    "/wp-login.php",
    "/phpmyadmin",
    "/admin",
    "/.git",
    "/config.php",
    "/etc/passwd",
    "/server-status"
]


def analyze_request(path, method):
    """Assign a basic risk score to incoming requests."""

    normalized_path = path.lower()

    for suspicious_path in SUSPICIOUS_PATHS:
        if suspicious_path in normalized_path:
            return 70, "SUSPICIOUS_PATH"

    if method not in ["GET", "POST", "HEAD"]:
        return 40, "UNUSUAL_HTTP_METHOD"

    return 5, "NORMAL_HTTP_REQUEST"


@app.before_request
def capture_request():
    """Record every incoming HTTP request."""

    source_ip = request.remote_addr or "unknown"
    path = request.path
    method = request.method

    risk_score, event_type = analyze_request(path, method)

    user_agent = request.headers.get("User-Agent", "Unknown")
    user_agent = user_agent[:120]

    description = (
        f"Method: {method} | "
        f"Path: {path[:200]} | "
        f"User-Agent: {user_agent}"
    )

    log_event(
        source_ip=source_ip,
        event_type=event_type,
        description=description,
        risk_score=risk_score
    )

    print(
        f"[HTTP] {source_ip} | "
        f"{method} {path} | "
        f"Risk: {risk_score}"
    )


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "HoneyTrap HTTP Service",
        "status": "online",
        "message": "Welcome to the server."
    })


@app.route("/admin", methods=["GET", "POST"])
def fake_admin():
    return jsonify({
        "service": "Admin Portal",
        "status": "restricted",
        "message": "Authentication required."
    }), 401


@app.route("/login", methods=["GET", "POST"])
def fake_login():
    return jsonify({
        "service": "Login Portal",
        "message": "Invalid credentials."
    }), 401


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Resource not found"
    }), 404


if __name__ == "__main__":

    print("=" * 45)
    print("       HONEYTRAP HTTP HONEYPOT")
    print("=" * 45)
    print(f"Listening on http://{HOST}:{PORT}")
    print("External access: Disabled")
    print("Request logging: Enabled")
    print("Press CTRL+C to stop")
    print("=" * 45)

    app.run(
        host=HOST,
        port=PORT,
        debug=False,
        use_reloader=False
    )
