# HoneyTrap

**A Python-based honeypot and Security Operations Center (SOC) dashboard for capturing, analysing, and investigating suspicious HTTP and SSH activity.**

HoneyTrap combines lightweight HTTP and SSH honeypot services with a Flask dashboard, SQLite event storage, rule-based threat detection, and public-IP intelligence enrichment.

> **Project status:** Working prototype. Designed for controlled testing and demonstration. Additional security hardening is required before internet-facing deployment.

## Features

- **HTTP Honeypot:** Captures suspicious HTTP requests and records security events.
- **SSH Honeypot:** Records authentication attempts and rejects authentication without providing an interactive shell.
- **Event Logging:** Stores timestamps, source IPs, event types, descriptions, and risk scores in SQLite.
- **Threat Detection:** Detects repeated SSH authentication attempts, HTTP path scanning, and recurring high-risk events.
- **SOC Dashboard:** Displays security statistics, alerts, analytics, and event history.
- **IP Intelligence:** Enriches public IP addresses with geolocation and network information using ipwho.is.
- **IP Caching:** Stores intelligence results in SQLite to reduce repeated API requests.

## Technology Stack

- Python
- Flask
- SQLite
- Paramiko
- HTML, CSS, JavaScript
- ipwho.is API

## Project Structure

\`\`\`text
HoneyTrap/
├── app.py
├── config.py
├── requirements.txt
├── database/
├── detection/
├── honeypot/
│   ├── http/
│   └── ssh/
├── intelligence/
└── dashboard/
    ├── templates/
    └── static/
        ├── css/
        └── js/
\`\`\`

## Installation

Clone the repository:

\`\`\`bash
git clone https://github.com/PrathamSingh-lang-hi/HoneyTrap.git
cd HoneyTrap
\`\`\`

Create a virtual environment:

\`\`\`bash
python -m venv venv
source venv/bin/activate
\`\`\`

Install dependencies:

\`\`\`bash
pip install -r requirements.txt
\`\`\`

Configure a secret key:

\`\`\`bash
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
\`\`\`

Optional admin environment variables:

\`\`\`bash
export ADMIN_USERNAME="your-admin-name"
export ADMIN_PASSWORD="your-strong-password"
\`\`\`

Never commit credentials or your `.env` file.

## Running HoneyTrap

Start the Flask application:

\`\`\`bash
python app.py
\`\`\`

Open:

- Home: http://127.0.0.1:5000/
- Dashboard: http://127.0.0.1:5000/dashboard

Start the HTTP honeypot in another terminal:

\`\`\`bash
python -m honeypot.http.server
\`\`\`

Start the SSH honeypot in another terminal:

\`\`\`bash
python -m honeypot.ssh.server
\`\`\`

## Security Notes

- This project is currently a working prototype.
- Honeypot listeners should not be exposed publicly without proper isolation and firewall configuration.
- Do not publish real visitor IP addresses, credentials, databases, or security logs.
- Public demonstrations should use synthetic event data.
- Protect IP lookup endpoints with suitable access controls and rate limits before public deployment.
- IP intelligence lookups use an external service.

## Roadmap

- [ ] Automated unit and integration tests.
- [ ] Improved production configuration.
- [ ] Rate limiting and endpoint protection.
- [ ] Public read-only demonstration dashboard.
- [ ] Dashboard screenshots and architecture diagram.
- [ ] Deployment documentation.

## Author

**Pratham Singh**

GitHub: https://github.com/PrathamSingh-lang-hi

Project: https://github.com/PrathamSingh-lang-hi/HoneyTrap

---

Built as a cybersecurity learning and portfolio project.
