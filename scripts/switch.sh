#!/bin/sh
service openvswitch-switch start
ovs-vsctl add-br br0
ovs-vsctl add-port br0 eth1
# ovs-vsctl add-port br0 eth2
# ovs-vsctl add-port br0 eth3
# .
# .
# .
# ovs-vsctl add-port br0 ethN
ovs-vsctl set bridge br0 protocols=OpenFlow13
ovs-vsctl set bridge br0 other-config:disable-in-band=true
ovs-vsctl set-controller br0 tcp:10.0.250.10:6633
ip link set br0 up
