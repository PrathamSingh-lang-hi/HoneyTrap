# HoneyTrap 🍯

**A Python-based Honeypot and Security Operations Center (SOC) platform for detecting, monitoring, and investigating suspicious network activity.**

HoneyTrap is a cybersecurity project that combines HTTP and SSH honeypots with a centralized Flask dashboard, rule-based threat detection, SQLite event storage, and IP intelligence enrichment.

It provides a controlled environment for capturing suspicious activity and visualizing potential threats through a SOC-style interface.

**Project Status:** Working Prototype | Public Demo Available

## 🌐 Live Demo

**Public Dashboard:** https://honeytrap-demo.onrender.com/

**SOC Dashboard:** https://honeytrap-demo.onrender.com/dashboard

The public demonstration uses synthetic security events. It does not expose the local honeypot listeners or real local security database.

## 🚀 Features

### 1. HTTP Honeypot
- Captures suspicious HTTP requests.
- Detects requests to sensitive paths and directories.
- Records suspicious activity with risk scores.

### 2. SSH Honeypot
- Captures unauthorized SSH authentication attempts.
- Records attempted login activity.
- Rejects authentication without providing an interactive shell.

### 3. Threat Detection Engine
- Detects repeated SSH authentication attempts.
- Identifies suspicious HTTP directory scanning.
- Detects recurring high-risk activity.
- Assigns alert severity based on detection rules.

### 4. SOC Dashboard
- Real-time dashboard refresh.
- Security event statistics.
- Threat alert monitoring.
- Attack activity distribution.
- Alert severity visualization.
- Security event history.

### 5. IP Intelligence
- Public IP address investigation.
- Geolocation and network information.
- ISP, organization, ASN, and domain information.
- SQLite-based intelligence caching.
- Integration with the ipwho.is API.

### 6. Public Demo Mode
- Separate synthetic demo database.
- Automatic demo database initialization and seeding.
- IP intelligence endpoints disabled in public demo mode.
- Local database remains separate from demonstration data.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Database | SQLite |
| Honeypots | Python, Paramiko |
| Frontend | HTML, CSS, JavaScript |
| Threat Detection | Python, Rule-based Analysis |
| IP Intelligence | ipwho.is API |
| Production Server | Gunicorn |
| Deployment | Render |
| Development Environment | Kali Linux |

## 📂 Project Structure

```text
HoneyTrap/
├── app.py
├── config.py
├── requirements.txt
│
├── database/
│   ├── db.py
│   └── models.py
│
├── detection/
│   └── engine.py
│
├── honeypot/
│   ├── http/
│   │   └── server.py
│   └── ssh/
│       └── server.py
│
├── intelligence/
│   └── ip_lookup.py
│
├── dashboard/
│   ├── templates/
│   │   ├── home.html
│   │   └── dashboard.html
│   └── static/
│       ├── css/
│       └── js/
│
├── scripts/
│   └── seed_demo.py
│
├── tests/
│
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/PrathamSingh-lang-hi/HoneyTrap.git
cd HoneyTrap
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Generate a secure secret key:

```bash
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

Never commit credentials, `.env` files, or database files.

## ▶️ Running HoneyTrap Locally

### Start the Flask Dashboard

```bash
python app.py
```

Open:

- Homepage: http://127.0.0.1:5000/
- SOC Dashboard: http://127.0.0.1:5000/dashboard

### Start the HTTP Honeypot

In another terminal:

```bash
source venv/bin/activate
python -m honeypot.http.server
```

### Start the SSH Honeypot

In another terminal:

```bash
source venv/bin/activate
python -m honeypot.ssh.server
```

The local honeypot listeners are configured for loopback access.

## 🧪 Public Demo Configuration

The public demo uses a separate SQLite database containing synthetic security events.

To initialize the demo database:

```bash
DEMO_MODE=true python scripts/seed_demo.py
```

To run the dashboard in demo mode:

```bash
DEMO_MODE=true gunicorn --bind 127.0.0.1:8000 app:app
```

Open:

http://127.0.0.1:8000/dashboard

## 🔐 Security Considerations

- HoneyTrap is a cybersecurity learning and demonstration project.
- Honeypot services should not be exposed directly to the internet without appropriate isolation and security controls.
- Public demo mode uses synthetic event data.
- IP intelligence endpoints are disabled in public demo mode.
- Local databases and credentials are excluded from version control.
- External IP intelligence lookups depend on the availability of ipwho.is.
- The project is not intended to replace a production-grade SIEM or intrusion detection platform.

## 🗺️ Roadmap

- [x] HTTP honeypot implementation.
- [x] SSH honeypot implementation.
- [x] SQLite event logging.
- [x] Rule-based threat detection.
- [x] SOC dashboard and analytics.
- [x] Public IP intelligence integration.
- [x] Separate public demo database.
- [x] Public Render deployment.
- [ ] Automated unit and integration testing.
- [ ] Rate limiting and additional endpoint protection.
- [ ] Enhanced detection rules and threat correlation.
- [ ] Advanced analytics and reporting.
- [ ] Architecture documentation.

## 👨‍💻 Author

**Pratham Singh**

- GitHub: https://github.com/PrathamSingh-lang-hi
- Repository: https://github.com/PrathamSingh-lang-hi/HoneyTrap

---

Built as a cybersecurity learning, experimentation, and portfolio project.
