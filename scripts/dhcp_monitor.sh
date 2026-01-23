#!/bin/bash

# dnsmasq passes these arguments:
# $1 = action (add, old, del)
# $2 = MAC address
# $3 = IP address
# $4 = hostname (if available)

ACTION=$1
MAC=$2
IP=$3
HOSTNAME=$4

# Policy API endpoint
POLICY_API="http://10.0.0.28:8080/api/devices/register-ip"

# Log the event
echo "$(date): DHCP $ACTION - MAC: $MAC, IP: $IP, Hostname: $HOSTNAME" >> /var/log/dhcp-events.log

# Only send POST for new leases (add) and renewals (old)
if [ "$ACTION" = "add" ] || [ "$ACTION" = "old" ]; then
    # Send HTTP POST to policy API
    curl -X POST "$POLICY_API" \
        -H "Content-Type: application/json" \
        -d "{\"ip\":\"$IP\",\"mac\":\"$MAC\"}" \
        >> /var/log/dhcp-api-calls.log 2>&1
    
    if [ $? -eq 0 ]; then
        echo "$(date): Successfully sent POST to policy API for $MAC -> $IP" >> /var/log/dhcp-events.log
    else
        echo "$(date): ERROR: Failed to send POST to policy API for $MAC -> $IP" >> /var/log/dhcp-events.log
    fi
fi

exit 0