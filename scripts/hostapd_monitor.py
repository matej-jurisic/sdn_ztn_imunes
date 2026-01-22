#!/usr/bin/env python3
import sys
import requests
import subprocess
import time

POLICY_API_URL = "http://10.0.2.24:8080/api/devices/login"

def get_username(mac):
    # Give hostapd a moment to update the internal database
    time.sleep(0.5) 
    try:
        res = subprocess.check_output(["hostapd_cli", "-i", "eth3", "all_sta"], universal_newlines=True)
        lines = res.splitlines()
        found_mac = False
        for line in lines:
            if mac.lower() in line.lower():
                found_mac = True
            if found_mac and "dot1xAuthSessionUserName=" in line:
                return line.split("=")[1]
            if found_mac and line.startswith("dot1x"):
                continue
    except Exception as e:
        return f"error_{str(e)}"
    return "not_found_in_sta"

def main():

    # hostapd_cli passes: [interface] [event] [payload]
    if len(sys.argv) < 3:
        return

    event = sys.argv[2]
    
    with open("/tmp/script_log.txt", "a") as f:
        f.write(f"EVENT: {event}")

    # Matches the exact string found in your interactive log: CTRL-EVENT-EAP-SUCCESS2
    if "EAP-SUCCESS2" in event:
        # In your log, the MAC follows the event string
        mac = sys.argv[3] if len(sys.argv) > 3 else "unknown"
        user = get_username(mac)
        
        try:
            payload = {"user": user, "mac": mac}
            response = requests.post(POLICY_API_URL, json=payload, timeout=3)
            with open("/tmp/script_log.txt", "a") as f:
                f.write(f"REQUEST: {user} {mac} sent to API\n")
                f.write(f"RESPONSE: {response.status_code} {response.json()}\n")
        except Exception as e:
            with open("/tmp/script_log.txt", "a") as f:
                f.write(f"ERROR: {str(e)}\n")

if __name__ == "__main__":
    main()