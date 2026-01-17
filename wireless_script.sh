#!/bin/bash

WIRELESS_IF=wlp0s20f0u1

# start IMUNES experiment
echo 'Starting IMUNES experiment'
sudo imunes -b -e i01 ./radius.imn

# get experiment id
#EXPERIMENT_ID=$(sudo himage -ln | awk '{print $1}')
#echo Experiment ID: $EXPERIMENT_ID 

#find physical for the wireless if
PHY=$(iw dev | grep -B 1 $WIRELESS_IF | grep phy | tr -d '#')
echo 'Wireless interface is on $PHY'

#give wireless if to hostapd IMUNES node
echo 'Giving the hostapd wireless interface'
sudo iw phy $PHY set netns name i01-n4

#start hostapd
echo 'Starting hostapd'
sudo himage hostapd hostapd -B /etc/hostapd/hostapd.conf

#start DHCP server on hostapd node
echo 'Starting DHCP server'
sudo himage hostapd ip a add 10.254.239.1/24 dev $WIRELESS_IF
sudo himage hostapd dhcpd -4 -d $WIRELESS_IF &

# start freeradius
echo 'Starting radius'
sudo himage radius freeradius -d /etc/freeradius/3.0 -X
