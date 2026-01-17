#!/usr/bin/env python3
import subprocess
import re
import requests
import sys
from datetime import datetime

POLICY_API_URL = "http://172.18.0.1:5000/api/devices/login"
SYSLOG_FILE = "test_syslog.log"


def send_to_policy_api(user, client_mac):
    """Send authenticated user event to Policy API"""
    try:
        payload = {
            "user": user,
            "mac": client_mac
        }

        response = requests.post(
            POLICY_API_URL,
            json=payload,
            timeout=3
        )

        if response.status_code == 200:
            print(f"✓ Sent AUTH for {user} ({client_mac})")
        else:
            print(f"✗ Policy API returned {response.status_code}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Failed to contact Policy API: {e}")


def parse_wifi_auth_event(line):
    """
    Example:
    wifi-auth[9999]: user=matej@example.com mac=42:00:aa:00:00:09 auth=success
    """
    match = re.search(
        r'user=([^\s]+)\s+mac=([0-9a-fA-F:]{17})\s+auth=success',
        line
    )

    if match:
        return match.group(1), match.group(2)

    return None


def monitor_syslog():
    print(f"Monitoring syslog file: {SYSLOG_FILE}")
    print(f"Policy API URL: {POLICY_API_URL}")

    process = subprocess.Popen(
        ["tail", "-f", SYSLOG_FILE],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        bufsize=1
    )

    for line in process.stdout:
        if "wifi-auth" not in line.lower():
            continue

        parsed = parse_wifi_auth_event(line)
        if not parsed:
            continue

        user, mac = parsed
        ts = datetime.now().strftime('%H:%M:%S')
        print(f"[{ts}] AUTHENTICATED: {user} ({mac})")

        send_to_policy_api(user, mac)


if __name__ == "__main__":
    try:
        monitor_syslog()
    except KeyboardInterrupt:
        print("\nShutting down monitor...")
        sys.exit(0)
