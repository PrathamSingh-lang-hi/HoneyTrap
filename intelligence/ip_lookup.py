
import ipaddress
import json
import urllib.request
import urllib.error
import sqlite3

from datetime import datetime, timezone

from database.db import get_connection

API_URL = "https://ipwho.is/{}"
TIMEOUT = 8

def lookup_ip(ip_address):
    """Look up an IP address using cache-first intelligence."""

    # Validate IP address
    try:
        ip = ipaddress.ip_address(ip_address)
    except ValueError:
        return {
            "status": "invalid",
            "ip": str(ip_address),
            "error": "Invalid IP address"
        }

    # Skip private, reserved and localhost addresses
    if not ip.is_global:
        return {
            "status": "local",
            "ip": str(ip),
            "message": "Private, reserved or local IP address"
        }

    ip_string = str(ip)

    # Check database cache first
    try:
        with get_connection() as connection:
            cached = connection.execute(
                "SELECT * FROM ip_intelligence WHERE ip = ?",
                (ip_string,)
            ).fetchone()

        if cached:
            result = dict(cached)
            result["status"] = "success"
            result["cached"] = True
            return result

    except sqlite3.Error as error:
        print(f"IP cache read error: {error}")

    # Query external IP intelligence API
    try:
        url = API_URL.format(ip_string)

        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "HoneyTrap-IP-Intelligence/1.0"
            }
        )

        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            data = json.loads(response.read().decode("utf-8"))

        if not data.get("success"):
            return {
                "status": "error",
                "ip": ip_string,
                "error": data.get("message", "IP lookup failed")
            }

        connection_data = data.get("connection") or {}
        timezone_data = data.get("timezone") or {}

        result = {
            "status": "success",
            "ip": data.get("ip"),
            "country": data.get("country"),
            "country_code": data.get("country_code"),
            "region": data.get("region"),
            "city": data.get("city"),
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "isp": connection_data.get("isp"),
            "organization": connection_data.get("org"),
            "asn": connection_data.get("asn"),
            "domain": connection_data.get("domain"),
            "network_type": connection_data.get("type"),
            "timezone": timezone_data.get("id"),
            "cached": False
        }

        # Save successful lookup in database
        try:
            with get_connection() as db:
                db.execute("""
                    INSERT OR REPLACE INTO ip_intelligence (
                        ip, country, region, city, isp,
                        organization, asn, domain, network_type,
                        latitude, longitude, timezone, last_checked
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    ip_string,
                    result["country"],
                    result["region"],
                    result["city"],
                    result["isp"],
                    result["organization"],
                    str(result["asn"]) if result["asn"] is not None else None,
                    result["domain"],
                    result["network_type"],
                    result["latitude"],
                    result["longitude"],
                    result["timezone"],
                    datetime.now(timezone.utc).isoformat()
                ))

        except sqlite3.Error as error:
            print(f"IP cache write error: {error}")

        return result

    except (urllib.error.URLError, TimeoutError) as error:
        return {
            "status": "error",
            "ip": ip_string,
            "error": str(error)
        }

    except (json.JSONDecodeError, KeyError, TypeError) as error:
        return {
            "status": "error",
            "ip": ip_string,
            "error": str(error)
        }

    except Exception as error:
        return {
            "status": "error",
            "ip": ip_string,
            "error": str(error)
        }
