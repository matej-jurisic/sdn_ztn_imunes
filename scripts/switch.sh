#!/bin/sh
echo "nameserver 8.8.8.8" > /etc/resolv.conf
apt-get update
apt-get install -y openvswitch-switch openvswitch-common
service openvswitch-switch start
ovs-vsctl add-br br0
ovs-vsctl add-port br0 eth0
ovs-vsctl add-port br0 eth1
ovs-vsctl add-port br0 eth4
ovs-vsctl set-controller br0 tcp:10.0.2.21:6633