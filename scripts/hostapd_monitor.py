#!/usr/bin/env python3
import subprocess
import re
import requests
import time
import sys
from datetime import datetime

# Konfiguracija
CONTROLLER_URL = "http://10.0.0.10:8080"  # Zamijeni s IP adresom Ryu kontrolera
HOSTAPD_CLI = "/usr/sbin/hostapd_cli"

def send_to_controller(event_type, client_mac, client_ip=None):
    """Šalje HTTP POST zahtjev Ryu kontroleru"""
    try:
        data = {
            "event": event_type,
            "mac": client_mac,
            "ip": client_ip,
            "timestamp": datetime.now().isoformat()
        }
        
        response = requests.post(
            f"{CONTROLLER_URL}/hostapd/event",
            json=data,
            timeout=5
        )
        
        if response.status_code == 200:
            print(f"✓ Sent {event_type} for {client_mac} to controller")
        else:
            print(f"✗ Controller returned {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"✗ Failed to contact controller: {e}")

def parse_hostapd_event(line):
    """Parsira hostapd event iz loga"""
    
    # AP-STA-CONNECTED 00:11:22:33:44:55
    if "AP-STA-CONNECTED" in line:
        match = re.search(r'AP-STA-CONNECTED ([0-9a-fA-F:]{17})', line)
        if match:
            return ("connected", match.group(1))
    
    # AP-STA-DISCONNECTED 00:11:22:33:44:55
    elif "AP-STA-DISCONNECTED" in line:
        match = re.search(r'AP-STA-DISCONNECTED ([0-9a-fA-F:]{17})', line)
        if match:
            return ("disconnected", match.group(1))
    
    return None

def monitor_hostapd_events():
    """Prati hostapd događaje u realnom vremenu"""
    print(f"Starting hostapd monitor...")
    print(f"Controller URL: {CONTROLLER_URL}")
    print("-" * 50)
    
    try:
        # Pokreni hostapd_cli u watch modu
        process = subprocess.Popen(
            [HOSTAPD_CLI, "-a", "/dev/stdin"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            bufsize=1
        )
        
        # Alternativno: čitaj iz hostapd loga
        # hostapd obično logira u syslog, ali možeš i direktno pratiti
        
    except FileNotFoundError:
        print("hostapd_cli not found, trying log monitoring...")
        monitor_from_logs()
        return

def monitor_from_logs():
    """Alternativni način - prati hostapd logove"""
    print("Monitoring hostapd via logs...")
    
    # Pokreni hostapd s verbose outputom i prati ga
    process = subprocess.Popen(
        ["tail", "-f", "test_syslog.log"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        bufsize=1
    )
    
    for line in process.stdout:
        if "hostapd" in line.lower():
            event = parse_hostapd_event(line)
            if event:
                event_type, mac = event
                print(f"[{datetime.now().strftime('%H:%M:%S')}] {event_type.upper()}: {mac}")
                send_to_controller(event_type, mac)

def monitor_with_hostapd_cli():
    """Koristi hostapd_cli za monitoring"""
    print("Monitoring via hostapd_cli...")
    
    while True:
        try:
            # Dohvati sve povezane stanice
            result = subprocess.run(
                [HOSTAPD_CLI, "all_sta"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            # Možeš parsirati output i detektirati promjene
            # Ovo je jednostavniji ali manje real-time pristup
            
            time.sleep(5)  # Provjeri svakih 5 sekundi
            
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        CONTROLLER_URL = sys.argv[1]
    
    try:
        monitor_from_logs()
    except KeyboardInterrupt:
        print("\nShutting down monitor...")
        sys.exit(0)