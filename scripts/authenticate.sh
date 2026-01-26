#!/bin/bash
set -e

IFACE="eth0"
BASE_CONF="/etc/wpa_supplicant/wired.base.conf"
RUNTIME_CONF="/etc/wpa_supplicant/wired.conf"

USER="$1"
PASS="$2"

if [ -z "$USER" ] || [ -z "$PASS" ]; then
    echo "Usage: /authenticate <username> <password>"
    exit 1
fi

# DNS (idempotent)
echo "nameserver 8.8.8.8" > /etc/resolv.conf

# Optional static route
ip route replace 10.0.0.0/24 via 10.0.1.2 dev $IFACE || true

# Generate runtime wpa_supplicant config
cat > "$RUNTIME_CONF" <<EOF
$(cat "$BASE_CONF")

network={
    key_mgmt=IEEE8021X
    eap=PEAP
    identity="$USER"
    password="$PASS"
    phase1="peapver=0"
    phase2="auth=MSCHAPV2"
}
EOF

chmod 600 "$RUNTIME_CONF"

# Kill any previous instance
pkill wpa_supplicant || true
sleep 1

# Start authentication
wpa_supplicant -i "$IFACE" -D wired -c "$RUNTIME_CONF" -B

for i in {1..10}; do
    if wpa_cli -i "$IFACE" status | grep -q '^wpa_state=COMPLETED'; then
        echo "802.1X authentication successful"
        break
    fi
    sleep 1
done

if ! wpa_cli -i "$IFACE" status | grep -q '^wpa_state=COMPLETED'; then
    echo "802.1X authentication failed"
    pkill wpa_supplicant || true
    exit 1
fi

# Refresh IP
ip addr flush dev "$IFACE"
dhcpcd "$IFACE"
