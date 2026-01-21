#!/usr/bin/env python3
import subprocess
import re
import requests
import sys
from datetime import datetime

POLICY_API_URL = "http://10.0.2.24:8080/api/devices/login"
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
    2026-01-20T21:53:54.293347+00:00 hostapd hostapd: eth2:
    STA 42:00:aa:00:00:03 IEEE 802.1X:
    old identity 'testuser' updated with User-Name from Access-Accept 'testuser'
    """
    match = re.search(
        r'STA\s+([0-9a-fA-F:]{17}).*Access-Accept\s+\'([^\']+)\'',
        line
    )

    if match:
        mac = match.group(1)
        user = match.group(2)
        return user, mac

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
        if "hostapd" not in line.lower() or "access-accept" not in line.lower():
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
