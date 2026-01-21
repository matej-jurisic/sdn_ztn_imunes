#!/bin/bash

# start IMUNES experiment
echo 'Starting IMUNES experiment'
sudo imunes -b -e i01 ./wired+radius.imn

#start hostapd
echo 'Starting hostapd'
sudo himage hostapd hostapd -B /etc/hostapd/hostapd.conf

#start DHCP server on hostapd node - not needed
#echo 'Starting DHCP server'
#sudo himage hostapd ip a add 10.254.239.1/24 dev $WIRELESS_IF
#sudo himage hostapd dhcpd -4 -d $WIRELESS_IF &

# start freeradius
echo 'Starting radius'
sudo himage radius freeradius -d /etc/freeradius/3.0 -X


# connecting the user
sudo himage pc1 wpa_supplicant -i eth0 -D wired -c /etc/wpa_supplicant/wired.conf -dd
