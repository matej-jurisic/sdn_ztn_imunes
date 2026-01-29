"""
SDN Firewall Controller

This is the main controller module that orchestrates all SDN operations.
It handles OpenFlow events and coordinates between specialized modules:
- Topology Discovery: Network topology management via LLDP
- PathFinder: Shortest path routing and flow installation
- FlowManager: OpenFlow flow rule management
- Policy API: External firewall policy enforcement
"""

import requests
from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import (
    CONFIG_DISPATCHER,
    MAIN_DISPATCHER,
    DEAD_DISPATCHER,
    set_ev_cls
)
from ryu.ofproto import ofproto_v1_3
from ryu.app.wsgi import WSGIApplication
from ryu.lib.packet import packet, ethernet, arp, ipv4

# Import our custom modules
from topology.discovery import TopologyDiscovery, LLDP_ETHERTYPE
from routing.pathfinder import PathFinder
from flow.flow_manager import FlowManager
from api.rest_controller import HostapdAPIController


# External policy API endpoint
POLICY_API_URL = "http://10.0.10.21:8080/api/policies/check"


class SDNController(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]
    
    _CONTEXTS = {'wsgi': WSGIApplication}

    def __init__(self, *args, **kwargs):
        super(SDNController, self).__init__(*args, **kwargs)
        
        self.datapaths = {}
        self.port_info = {}
        self.hosts = {}
        self.adjacency = {}

        self.flow_manager = FlowManager()

        self.topology_discovery = TopologyDiscovery(
            datapaths=self.datapaths,
            port_info=self.port_info,
            adjacency=self.adjacency,
            discovery_interval=5
        )

        self.pathfinder = PathFinder(
            datapaths=self.datapaths,
            adjacency=self.adjacency,
            hosts=self.hosts,
            flow_manager=self.flow_manager
        )

        self.topology_discovery.start_discovery()

        wsgi = kwargs['wsgi']
        wsgi.register(HostapdAPIController, {'app_instance': self})
        
        self.logger.info("=" * 60)
        self.logger.info("SDN Controller Started")
        self.logger.info("Modules: Topology Discovery, PathFinder, FlowManager")
        self.logger.info("=" * 60)

    @set_ev_cls(ofp_event.EventOFPStateChange, [MAIN_DISPATCHER, DEAD_DISPATCHER])
    def _state_change_handler(self, ev):
        datapath = ev.datapath
        dpid = datapath.id
        
        if ev.state == MAIN_DISPATCHER:
            self.logger.info(f"Switch S{dpid} connected")
            self.datapaths[dpid] = datapath
            self.port_info[dpid] = {}
            self.flow_manager.flow_table.setdefault(dpid, {})
            req = datapath.ofproto_parser.OFPPortDescStatsRequest(datapath, 0)
            datapath.send_msg(req)
            
        elif ev.state == DEAD_DISPATCHER:
            self.logger.info(f"Switch S{dpid} disconnected")
            self.datapaths.pop(dpid, None)
            self.port_info.pop(dpid, None)
            self.flow_manager.flow_table.pop(dpid, None)
            self.adjacency = {
                link: port for link, port in self.adjacency.items()
                if dpid not in link
            }
            
            self.logger.info(f"Cleaned up topology for S{dpid}")

    @set_ev_cls(ofp_event.EventOFPPortDescStatsReply, MAIN_DISPATCHER)
    def port_desc_stats_reply_handler(self, ev):
        datapath = ev.msg.datapath
        dpid = datapath.id
        for port in ev.msg.body:
            if port.port_no < datapath.ofproto.OFPP_MAX:
                self.port_info[dpid][port.port_no] = port.hw_addr
                self.logger.info(
                    f"Port discovered: S{dpid}:P{port.port_no} "
                    f"MAC={port.hw_addr}"
                )

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        dpid = datapath.id
        
        self.logger.info(f"Installing default flows on S{dpid}")
        self.flow_manager.install_flow(
            datapath=datapath,
            priority=2,
            match={'eth_type': 0x0806},
            out_port=ofproto.OFPP_NORMAL
        )
        self.logger.debug(f"S{dpid}: ARP flow installed (normal processing)")
        self.flow_manager.install_flow(
            datapath=datapath,
            priority=0,
            match={},
            out_port=ofproto.OFPP_CONTROLLER
        )
        self.logger.debug(f"S{dpid}: Table-miss flow installed")
        
        self.logger.info(f"S{dpid} configuration complete")

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        msg = ev.msg
        datapath = msg.datapath
        dpid = datapath.id
        ofproto = datapath.ofproto
        in_port = msg.match['in_port']

        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocol(ethernet.ethernet)

        if not eth:
            return
        
        # LLDP discovery
        if eth.ethertype == LLDP_ETHERTYPE:
            result = self.topology_discovery.parse_lldp_packet(pkt, dpid, in_port)
            
            if result:
                src_dpid, src_port = result
                self.logger.debug(f"LLDP processed: S{src_dpid}:P{src_port} → S{dpid}:P{in_port}")
            return

        # Learn HOST locations
        if eth.src not in self.hosts:
            self.hosts[eth.src] = (dpid, in_port)
            self.logger.info(f"Host learned: {eth.src} at S{dpid}:P{in_port}")
        
        # Handle ARP packets
        if pkt.get_protocol(arp.arp):
            self.logger.debug(f"ARP packet received from {eth.src}, ignoring")
            return
        
        # Handle unknown destination
        if eth.dst not in self.hosts:
            self.logger.debug(
                f"Unknown destination {eth.dst}, flooding from S{dpid}:P{in_port}"
            )
            self.flow_manager.send_packet(
                datapath=datapath,
                buffer_id=msg.buffer_id,
                in_port=in_port,
                out_port=ofproto.OFPP_FLOOD,
                data=msg.data
            )
            return
        
        # Policy check
        pkt_ipv4 = pkt.get_protocol(ipv4.ipv4)
        if pkt_ipv4:
            self.logger.info(
                f"IPV4: {pkt_ipv4.src} -> {pkt_ipv4.dst}, "
                f"proto={pkt_ipv4.proto} "
                f"on S{datapath.id}:P{in_port}"
            )
            src_ip = pkt_ipv4.src
            dst_ip = pkt_ipv4.dst

        action, priority = self.check_policy(pkt)

        if action != "allow":
            self.logger.info(
                f"Policy DENIED: {pkt_ipv4.src} → {pkt_ipv4.dst} "
                f"(priority={priority})"
            )
            self.pathfinder.install_path_flows(eth.src, eth.dst, pkt_ipv4.src, pkt_ipv4.dst, False, priority)
            return

        # Install path flows (ALLOW)
        self.logger.info(
            f"Policy ALLOWED: {pkt_ipv4.src} → {pkt_ipv4.dst} (priority={priority})"
        )

        success = self.pathfinder.install_path_flows(eth.src, eth.dst, pkt_ipv4.src, pkt_ipv4.dst, True, priority)
        
        if success:
            self.logger.info(f"Path installed for {pkt_ipv4.src} → {pkt_ipv4.dst}")
        else:
            self.logger.error(f"Failed to install path for {pkt_ipv4.src} → {pkt_ipv4.dst}")

    def check_policy(self, pkt):
        DEFAULT_DENY = ("deny", 20)

        pkt_ipv4 = pkt.get_protocol(ipv4.ipv4)
        if not pkt_ipv4:
            return DEFAULT_DENY # Or allow ARP/LLDP by default

        src_ip = pkt_ipv4.src 
        dst_ip = pkt_ipv4.dst

        try:
            response = requests.get(
                POLICY_API_URL,
                params={"fromIp": src_ip, "toIp": dst_ip},
                timeout=1
            )

            if response.status_code == 200:
                data = response.json().get("data", {})
                action = data.get("action", "deny")
                priority = data.get("priority", DEFAULT_DENY[1])

                self.logger.debug(
                    f"Policy check: {src_ip} → {dst_ip} = {action.upper()} (priority={priority})"
                )

                return action, priority

            self.logger.debug(f"Policy check failed HTTP {response.status_code}, default DENY")
            return DEFAULT_DENY

        except requests.exceptions.Timeout:
            self.logger.warning(f"Policy API timeout for {src_ip} → {dst_ip}, denying")
            return DEFAULT_DENY

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Policy API error: {e}, denying {src_ip} → {dst_ip}")
            return DEFAULT_DENY

        except Exception as e:
            self.logger.error(f"Unexpected error in policy check: {e}, denying")
            return DEFAULT_DENY