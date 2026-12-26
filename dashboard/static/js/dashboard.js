
const REFRESH_INTERVAL = 5000;
const IP_INTELLIGENCE_INTERVAL = 60000;

window.latestEventId = 0;
window.dashboardRefreshing = false;

function setText(id, value) {
    const element = document.getElementById(id);

    if (element) {
        element.textContent = value ?? "N/A";
    }
}

function showLiveNotification(message) {
    let notification = document.getElementById("liveNotification");

    if (!notification) {
        notification = document.createElement("div");
        notification.id = "liveNotification";
        notification.className = "live-notification";
        document.body.appendChild(notification);
    }

    notification.textContent = message;
    notification.classList.add("show");

    setTimeout(() => {
        notification.classList.remove("show");
    }, 3000);
}

async function loadStats() {
    try {
        const response = await fetch("/stats");

        if (!response.ok) {
            throw new Error("Stats request failed");
        }

        const data = await response.json();

        const totalEvents = Number(data.total_events) || 0;
        const highRiskEvents = Number(data.high_risk_events) || 0;
        const sshAttempts = Number(data.ssh_attempts) || 0;
        const httpRequests = Number(data.http_requests) || 0;

        const otherEvents = Math.max(
            totalEvents - sshAttempts - httpRequests,
            0
        );

        setText("totalEvents", totalEvents);
        setText("highRisk", highRiskEvents);
        setText("sshAttempts", sshAttempts);
        setText("httpRequests", httpRequests);

        setText("criticalAlerts", data.critical_alerts ?? 0);
        setText("highAlerts", data.high_alerts ?? 0);

        // The backend does not currently classify normal alerts.
        setText("normalAlerts", 0);

        setText("sshChartValue", sshAttempts);
        setText("httpChartValue", httpRequests);
        setText("otherChartValue", otherEvents);

        const total = Math.max(totalEvents, 1);

        const sshBar = document.getElementById("sshBar");
        const httpBar = document.getElementById("httpBar");
        const otherBar = document.getElementById("otherBar");

        if (sshBar) {
            sshBar.style.width =
                ((sshAttempts / total) * 100) + "%";
        }

        if (httpBar) {
            httpBar.style.width =
                ((httpRequests / total) * 100) + "%";
        }

        if (otherBar) {
            otherBar.style.width =
                ((otherEvents / total) * 100) + "%";
        }

    } catch (error) {
        console.error("Stats error:", error);
    }
}

async function loadAlerts() {
    try {
        const response = await fetch("/alerts");

        if (!response.ok) {
            throw new Error("Alerts request failed");
        }

        const data = await response.json();

        const alerts = Array.isArray(data.alerts)
            ? data.alerts
            : [];

        const alertList = document.getElementById("alertList");

        setText(
            "alertCount",
            `${data.total_alerts ?? alerts.length} Alerts`
        );

        if (!alertList) return;

        alertList.replaceChildren();

        if (alerts.length === 0) {
            const message = document.createElement("p");
            message.textContent = "No active threats detected.";
            alertList.appendChild(message);
            return;
        }

        alerts.forEach(alert => {
            const card = document.createElement("div");
            card.className = "alert-card";

            const heading = document.createElement("h3");
            heading.textContent =
                `${alert.severity} - ${alert.source_ip}`;

            const details = document.createElement("p");
            details.textContent =
                `Total events: ${alert.total_events}`;

            const reasons = document.createElement("ul");

            (alert.reasons || []).forEach(reason => {
                const item = document.createElement("li");
                item.textContent = reason;
                reasons.appendChild(item);
            });

            card.append(heading, details, reasons);
            alertList.appendChild(card);
        });

    } catch (error) {
        console.error("Alerts error:", error);
    }
}

async function loadEvents() {
    try {
        const response = await fetch("/events");

        if (!response.ok) {
            throw new Error("Events request failed");
        }

        const events = await response.json();

        const eventTable = document.getElementById("eventTable");

        if (!eventTable) return;

        eventTable.replaceChildren();

        if (events.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 6;
            cell.textContent = "No security events recorded yet.";

            row.appendChild(cell);
            eventTable.appendChild(row);
            return;
        }

        events.forEach(event => {
            const row = document.createElement("tr");

            const values = [
                event.id,
                event.timestamp,
                event.source_ip,
                event.event_type,
                event.description,
                event.risk_score
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "N/A";
                row.appendChild(cell);
            });

            if (event.id > window.latestEventId) {
                row.classList.add("new-event");

                if (window.latestEventId !== 0) {
                    showLiveNotification(
                        `New security event detected: ${event.event_type}`
                    );
                }
            }

            eventTable.appendChild(row);
        });

        if (events.length > 0) {
            window.latestEventId = Math.max(
                window.latestEventId,
                ...events.map(event => Number(event.id) || 0)
            );
        }

    } catch (error) {
        console.error("Events error:", error);
    }
}

async function lookupIP(event) {
    if (event) {
        event.preventDefault();
    }

    const input = document.getElementById("ipSearchInput");
    const button = document.getElementById("ipSearchBtn");
    const status = document.getElementById("ipLookupStatus");

    if (!input) return;

    const ip = input.value.trim();

    if (!ip) {
        setText("ipLookupStatus", "Please enter an IP address.");
        return;
    }

    if (button) button.disabled = true;
    setText("ipLookupStatus", "Looking up IP address...");

    try {
        const response = await fetch(
            `/ip/${encodeURIComponent(ip)}`
        );

        const data = await response.json();

        if (response.status === 403) {
            setText(
                "ipLookupStatus",
                "IP intelligence is disabled in the public demo."
            );
            return;
        }

        if (!response.ok || data.status === "error" ||
            data.status === "invalid") {
            throw new Error(data.error || "IP lookup failed");
        }

        setText("ipResultAddress", data.ip);
        setText("ipResultStatus", data.status);
        setText("ipCountry", data.country);
        setText("ipRegion", data.region);
        setText("ipCity", data.city);
        setText("ipISP", data.isp);
        setText("ipOrganization", data.organization);
        setText("ipASN", data.asn);
        setText("ipNetworkType", data.network_type);
        setText("ipDomain", data.domain);

        const coordinates =
            data.latitude != null && data.longitude != null
                ? `${data.latitude}, ${data.longitude}`
                : "N/A";

        setText("ipCoordinates", coordinates);
        setText("ipTimezone", data.timezone);

        if (status) {
            status.textContent =
                data.status === "local"
                    ? "Local/private IP address"
                    : "Lookup completed successfully.";
        }

    } catch (error) {
        setText("ipLookupStatus", error.message);
        console.error("IP lookup error:", error);

    } finally {
        if (button) button.disabled = false;
    }
}

async function loadAutomaticIPIntelligence() {
    try {
        const demoMode = document.body.dataset.demoMode === "true";

        if (demoMode) {
            setText("autoIPCount", "Disabled");
            setText("autoIPSuccess", "—");
            setText("autoIPCached", "—");

            const table = document.getElementById("autoIPTable");

            if (table) {
                table.replaceChildren();

                const row = document.createElement("tr");
                const cell = document.createElement("td");

                cell.colSpan = 7;
                cell.textContent =
                    "IP intelligence is disabled in the public demo.";

                row.appendChild(cell);
                table.appendChild(row);
            }

            return;
        }

        const response = await fetch("/ip-intelligence");

        if (!response.ok) {
            throw new Error("Automatic IP intelligence request failed");
        }

        const data = await response.json();
        const intelligence = data.intelligence || [];

        const successful = intelligence.filter(
            item => item.status === "success"
        );

        const cached = successful.filter(
            item => item.cached === true
        );

        setText("autoIPCount", data.total_ips ?? intelligence.length);
        setText("autoIPSuccess", successful.length);
        setText("autoIPCached", cached.length);

        const table = document.getElementById("autoIPTable");

        if (!table) return;

        table.replaceChildren();

        if (intelligence.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 7;
            cell.textContent =
                "No public IP activity detected yet. Waiting for activity...";

            row.appendChild(cell);
            table.appendChild(row);
            return;
        }

        intelligence.forEach(item => {
            const row = document.createElement("tr");

            function addCell(value, className = "") {
                const cell = document.createElement("td");
                cell.textContent = value ?? "N/A";

                if (className) {
                    cell.className = className;
                }

                row.appendChild(cell);
            }

            if (item.status === "success") {
                addCell(item.ip);
                addCell(item.country);
                addCell(item.city);
                addCell(item.isp);
                addCell(item.organization);
                addCell(item.network_type);

                const checked = item.last_checked
                    ? new Date(item.last_checked).toLocaleString()
                    : "Just checked";

                addCell(checked);

                row.classList.add("ip-success");

            } else {
                addCell(item.ip);
                addCell(item.status || "Error", "ip-error");

                const errorCell = document.createElement("td");
                errorCell.colSpan = 5;
                errorCell.textContent =
                    item.error || item.message || "Lookup unavailable";

                row.appendChild(errorCell);
            }

            table.appendChild(row);
        });

    } catch (error) {
        console.error("Automatic IP intelligence error:", error);

        const table = document.getElementById("autoIPTable");

        if (table) {
            table.replaceChildren();

            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 7;
            cell.textContent =
                "Unable to load automatic IP intelligence.";

            row.appendChild(cell);
            table.appendChild(row);
        }
    }
}

async function loadDashboard() {
    if (window.dashboardRefreshing) return;

    window.dashboardRefreshing = true;

    try {
        await Promise.all([
            loadStats(),
            loadAlerts(),
            loadEvents()
        ]);

        setText("lastUpdated", new Date().toLocaleTimeString());

    } finally {
        window.dashboardRefreshing = false;
    }
}

// Initial dashboard load
loadDashboard();

// Initial automatic IP intelligence load
loadAutomaticIPIntelligence();

// Dashboard refresh every 5 seconds
setInterval(loadDashboard, REFRESH_INTERVAL);

// Automatic IP intelligence refresh every 60 seconds
setInterval(
    loadAutomaticIPIntelligence,
    IP_INTELLIGENCE_INTERVAL
);
