import struct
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
from ryu.lib.packet import packet, ethernet, arp, lldp, ipv4  # Corrected
from ryu.lib import hub
from collections import deque

from api.rest_controller import HostapdAPIController

POLICY_API_URL = "http://10.0.10.21:8080/api/policies/check"
LLDP_ETHERTYPE = 0x88cc


class SimpleFirewall(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]
    _CONTEXTS = {'wsgi': WSGIApplication}

    def __init__(self, *args, **kwargs):
        super(SimpleFirewall, self).__init__(*args, **kwargs)

        self.datapaths = {}
        self.port_info = {}
        self.hosts = {}      
        self.adjacency = {}  # (src_dpid, dst_dpid) -> out_port_on_src

        wsgi = kwargs['wsgi']
        wsgi.register(HostapdAPIController, {'app_instance': self})

        self.discovery_thread = hub.spawn(self._monitor)
        self.logger.info("Firewall started with LLDP-based topology discovery")

    @set_ev_cls(ofp_event.EventOFPStateChange, [MAIN_DISPATCHER, DEAD_DISPATCHER])
    def _state_change_handler(self, ev):
        datapath = ev.datapath
        if ev.state == MAIN_DISPATCHER:
            self.logger.info(f"Switch connected: {datapath.id}")
            self.datapaths[datapath.id] = datapath
            self.port_info[datapath.id] = {}
            req = datapath.ofproto_parser.OFPPortDescStatsRequest(datapath, 0)
            datapath.send_msg(req)
        elif ev.state == DEAD_DISPATCHER:
            self.logger.info(f"Switch disconnected: {datapath.id}")
            self.datapaths.pop(datapath.id, None)
            self.port_info.pop(datapath.id, None)
            self.adjacency = {k: v for k, v in self.adjacency.items() if datapath.id not in k}

    @set_ev_cls(ofp_event.EventOFPPortDescStatsReply, MAIN_DISPATCHER)
    def port_desc_stats_reply_handler(self, ev):
        datapath = ev.msg.datapath
        dpid = datapath.id
        for p in ev.msg.body:
            if p.port_no < datapath.ofproto.OFPP_MAX:
                self.port_info[dpid][p.port_no] = p.hw_addr
                # RESTORED LOGS
                self.logger.info(
                    f"Port discovered: DPID={dpid}, "
                    f"Port={p.port_no}, "
                    f"MAC={p.hw_addr}"
                )

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        datapath = ev.msg.datapath
        parser = datapath.ofproto_parser
        self.add_flow(datapath, 2, parser.OFPMatch(eth_type=0x0806), 
                     [parser.OFPActionOutput(datapath.ofproto.OFPP_NORMAL)])
        self.add_flow(datapath, 0, parser.OFPMatch(), 
                     [parser.OFPActionOutput(datapath.ofproto.OFPP_CONTROLLER)])
        self.logger.info(f"Switch {datapath.id} configured")

    def _monitor(self):
        while True:
            try:
                for dpid, datapath in self.datapaths.items():
                    for port_no, hw_addr in self.port_info.get(dpid, {}).items():
                        self._send_lldp(datapath, port_no, hw_addr)
            except Exception as e:
                self.logger.error(f"Discovery loop error: {e}")
            hub.sleep(5)

    def _send_lldp(self, datapath, port_no, hw_addr):
        pkt = packet.Packet()
        pkt.add_protocol(ethernet.ethernet(ethertype=LLDP_ETHERTYPE, src=hw_addr, dst=lldp.LLDP_MAC_NEAREST_BRIDGE))
        chassis = lldp.ChassisID(subtype=lldp.ChassisID.SUB_LOCALLY_ASSIGNED, chassis_id=str(datapath.id).encode('ascii'))
        port = lldp.PortID(subtype=lldp.PortID.SUB_PORT_COMPONENT, port_id=str(port_no).encode('ascii'))
        pkt.add_protocol(lldp.lldp(tlvs=[chassis, port, lldp.TTL(ttl=120), lldp.End()]))
        pkt.serialize()
        out = datapath.ofproto_parser.OFPPacketOut(
            datapath=datapath, buffer_id=datapath.ofproto.OFP_NO_BUFFER,
            in_port=datapath.ofproto.OFPP_CONTROLLER,
            actions=[datapath.ofproto_parser.OFPActionOutput(port_no)], data=pkt.data)
        datapath.send_msg(out)

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        msg = ev.msg
        dp = msg.datapath
        in_port = msg.match['in_port']
        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocol(ethernet.ethernet)
        if not eth: return        

        # 1. Fix Topology Discovery Logic
        if eth.ethertype == LLDP_ETHERTYPE:
            lldp_p = pkt.get_protocol(lldp.lldp)
            src_dpid = int(lldp_p.tlvs[0].chassis_id.decode('ascii'))
            if (dp.id, src_dpid) not in self.adjacency:
                self.adjacency[(dp.id, src_dpid)] = in_port
                self.logger.info(f"Link Found: S{dp.id}:P{in_port} -> S{src_dpid}")
            return

        if eth.src not in self.hosts:
            self.hosts[eth.src] = (dp.id, in_port)
            self.logger.info(f"Learned host MAC {eth.src} at S{dp.id}:P{in_port}")

        if pkt.get_protocol(arp.arp): 
            return

        # 3. Handle Known/Unknown Destinations
        if eth.dst not in self.hosts:
            self._send_packet(dp, msg.buffer_id, in_port, dp.ofproto.OFPP_FLOOD, msg.data)
            return

        # 4. Policy and Path Installation
        pkt_ipv4 = pkt.get_protocol(ipv4.ipv4)
        if pkt_ipv4:
            self.logger.info(
                f"IPV4: {pkt_ipv4.src} -> {pkt_ipv4.dst}, "
                f"proto={pkt_ipv4.proto} "
                f"on S{dp.id}:P{in_port}"
            )
            src_ip = pkt_ipv4.src
            dst_ip = pkt_ipv4.dst
            
            if self.check_policy(pkt):
                self.install_path(eth.src, eth.dst, src_ip, dst_ip)

    # ---------------------------------------------------------------------
    # Pathfinding & Flow Installation (Simplified with full logging)
    # ---------------------------------------------------------------------
    def find_path(self, src_dpid, dst_dpid):
        self.logger.info(f"PATH: Finding path from S{src_dpid} to S{dst_dpid}")
        if src_dpid == dst_dpid: return [src_dpid]
        queue = deque([[src_dpid]])
        visited = {src_dpid}
        while queue:
            path = queue.popleft()
            node = path[-1]
            for (s, d) in self.adjacency.keys():
                if s == node and d not in visited:
                    if d == dst_dpid:
                        res = path + [d]
                        self.logger.info(f"PATH: Computed path: {res}")
                        return res
                    visited.add(d)
                    queue.append(path + [d])
                    self.logger.info(f"PATH: BFS exploring S{node} -> S{d}")
        return None

    def install_path(self, src_mac, dst_mac, src_ip, dst_ip):
        s_dpid, s_in_port = self.hosts[src_mac]
        d_dpid, d_out_port = self.hosts[dst_mac]
        
        path = self.find_path(s_dpid, d_dpid)
        if not path:
            return False
        
        self.logger.info(f"Found path for: {path}")

        for i, node in enumerate(path):
            dp = self.datapaths.get(node)
            if not dp: continue
            
            fwd_out = d_out_port if node == d_dpid else self.adjacency[(node, path[i+1])]
            rev_out = s_in_port if node == s_dpid else self.adjacency[(node, path[i-1])]

            # Match for IPv4 traffic specifically
            match_fwd = dp.ofproto_parser.OFPMatch(
                eth_type=0x0800,
                ipv4_src=src_ip, 
                ipv4_dst=dst_ip
            )
            
            match_rev = dp.ofproto_parser.OFPMatch(
                eth_type=0x0800, 
                ipv4_src=dst_ip, 
                ipv4_dst=src_ip
            )

            self.add_flow(dp, 10, match_fwd, [dp.ofproto_parser.OFPActionOutput(fwd_out)])
            self.add_flow(dp, 10, match_rev, [dp.ofproto_parser.OFPActionOutput(rev_out)])

        self.logger.info(f"Installed path for: {path}")

    def _send_packet(self, datapath, buffer_id, in_port, out_port, data):
        actions = [datapath.ofproto_parser.OFPActionOutput(out_port)]
        out = datapath.ofproto_parser.OFPPacketOut(datapath=datapath, buffer_id=buffer_id,
                                                 in_port=in_port, actions=actions, data=data)
        datapath.send_msg(out)

    def add_flow(self, datapath, priority, match, actions):
        inst = [datapath.ofproto_parser.OFPInstructionActions(datapath.ofproto.OFPIT_APPLY_ACTIONS, actions)]
        mod = datapath.ofproto_parser.OFPFlowMod(datapath=datapath, priority=priority, match=match, instructions=inst)
        datapath.send_msg(mod)

    def check_policy(self, pkt):
        pkt_ipv4 = pkt.get_protocol(ipv4.ipv4)
        if not pkt_ipv4:
            return False # Or allow ARP/LLDP by default

        src_ip = pkt_ipv4.src 
        dst_ip = pkt_ipv4.dst
        
        try:
            params = {
                'fromIp': src_ip,
                'toIp': dst_ip
            }
            r = requests.get(POLICY_API_URL, params=params, timeout=1)
            action = r.json().get('data', {}).get('action')
            self.logger.info(f"Policy check returned {r.status_code} for traffic from {src_ip} to {dst_ip} with action {action}")
            return r.status_code == 200 and action == 'allow'
        except:
            return False