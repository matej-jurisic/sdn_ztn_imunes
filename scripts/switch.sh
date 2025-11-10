#!/bin/sh
service openvswitch-switch start
ovs-vsctl add-br br0
ovs-vsctl add-port br0 eth0
ovs-vsctl add-port br0 eth1
ovs-vsctl add-port br0 eth4
ovs-vsctl set-controller br0 tcp:10.0.2.21:6633