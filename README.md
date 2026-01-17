# Diplomski projekt 2025-2026

# **Wireless** hostapd AP and radius server

## Prerequisites:
### 1
`apt-get_imunes update`
`sudo apt-get_imunes install hostapd freeradius wpasupplicant'
installs packets to the docker container so we don't have to install them every time we run the experiment
the alternative would be connecting the IMUNES node to the internet and installing it directly on the node with 'apt-get install' or via costum config

### 2
Wireless interface needs to have AP mode available.
More information can be found with:
'ip a' -> find your available wireless interfaces
'iw dev' -> connecting the wireless interface to the physical device
'iw dev' -> capabilities of your device - important ones are:
	- supported interface mode: AP
	- frequencies - tells you if you can run 2.4GHz or 5GHz
		      - in hostapd it is configured to connect to 2.4GHz[6] -> channel 6
		      - if a channel isn't supported or is disabled, it won't connect and needs to be reconfigured

## Starting the AP

Before starting please *provide WIRELESS_IF in ./wireless_script file*
*Warning*: you will lose this interface while experiment is running, can't be used for Wi-Fi and AP

./wireless_script
 - starts IMUNES experiment in the background
 - gives wireless interface from the host to the IMUNES hostapd node
 - starts hostapd
 - starts DHCP server on hostapd node
 - starts radius server

If you want IMUNES GUI, run 'sudo imunes' in cmd
Experiment -> Attach to experiment -> i01

## Connecting to the AP

After running the ./start_script, you can connect some other device to the IMUNES_AP.
It should be available in your available networks interface either on mobile phone or pc.
*Warning*: this was only tested on a mobile phone and should be further tested with pc connectivity.

### AP credentials
Information for connecting:
AP name: IMUNES_AP
username/identity: testuser
password: testing123
EAP method: PEAP
Phase 2 authentication: MSCHAPV2
No certificate

## Debugging
First check if every process is running(script is currently buggy):
`ps aux` on nodes:
hostapd - dhcp and hostapd process
radius - freeradius

Radius
- traffic should be seen on eth0 interface of hostapd node in Wireshark
  hostapd -> Wireshark -> eth0

DHCP messages can be seen using:
on host: `sudo himage hostapd tcpdump -s 0 -U -i $WIRELESS_IF`
on hostapd: `tcpdump -s 0 -U -i $WIRELESS_IF`

Debug modes:
`sudo imunes -d`
`hostapd -dd /etc/hostapd/hostapd.conf`

## Configuration file(s) locations on node
hostapd: /etc/hostapd/hostapd.conf
dhcp: /etc/dhcp/dhcpd.conf
freeradius: /etc/freeradius/3.0/clients.conf 
			/etc/freeradius/3.0/users


# **Wired** hostapd AP and radius server

## Prerequisites:
### 1
`apt-get_imunes update`
`sudo apt-get_imunes install hostapd freeradius wpasupplicant'
installs packets to the docker container so we don't have to install them every time we run the experiment
the alternative would be connecting the IMUNES node to the internet and installing it directly on the node with 'apt-get install' or via costum config
*Warning*: might be some packets missing

## Starting the nodes

./wired_script
 - starts IMUNES experiment in the background
 - starts hostapd
 - (starts DHCP server on hostapd node) unecessary
 - starts radius server

If you want IMUNES GUI, run 'sudo imunes' in cmd
Experiment -> Attach to experiment -> i01

## Connecting the user

`wpa_supplicant -i eth0 -D wired -c /etc/wpa_supplicant/wired.conf -dd`
-> you should see EAPOL messages on hostapd eth2 and RADIUS messages on eth0

### AP credentials
Information for connecting:
AP name: IMUNES_AP
username/identity: testuser
password: testing123
EAP method: PEAP
Phase 2 authentication: MSCHAPV2
No certificate

## Debugging
First check if every process is running(script is currently buggy):
`ps aux` on nodes:
hostapd - hostapd process (and dhpc but not necessary)
radius - freeradius

Radius traffic should be seen on eth0 interface of hostapd node in Wireshark
hostapd -> Wireshark -> eth0

EAPOL traffic should be seen on eth2 interface of hostapd node in Wireshark
hostapd -> Wireshark -> eth2

Debug modes:
`sudo imunes -d`
`hostapd -dd /etc/hostapd/hostapd.conf`
`wpa_supplicant -i eth0 -D wired -c /etc/wpa_supplicant/wired.conf -dd`

## Configuration file(s) locations on node
hostapd: /etc/hostapd/hostapd.conf
dhcp: /etc/dhcp/dhcpd.conf
freeradius: /etc/freeradius/3.0/clients.conf 
			/etc/freeradius/3.0/users
wpa_supplicant: /etc/wpa_supplicant/wired.conf
