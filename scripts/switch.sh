#!/bin/sh

# Usage: ./script.sh 1,2,3

INTERFACES=$1  # comma-separated list like "1,2,3"

service openvswitch-switch start
ovs-vsctl add-br br0

# Add ports dynamically
IFS=','  # split on comma
for i in $INTERFACES; do
    i=$(echo $i | xargs)  # trim whitespace
    ovs-vsctl add-port br0 eth$i
done

ovs-vsctl set bridge br0 protocols=OpenFlow13
ovs-vsctl set bridge br0 other-config:disable-in-band=true
ovs-vsctl set-controller br0 tcp:10.0.2.21:6633
ip link set br0 up
