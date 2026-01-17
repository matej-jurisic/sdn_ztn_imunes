from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.app.wsgi import WSGIApplication
from ryu.lib.packet import packet, ethernet, arp
from api.rest_controller import HostapdAPIController
import requests

POLICY_API_URL = "http://172.18.0.1:5000/api/policies/check"

class SimpleFirewall(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]
    _CONTEXTS = {'wsgi': WSGIApplication}

    def __init__(self, *args, **kwargs):
        super(SimpleFirewall, self).__init__(*args, **kwargs)
        self.mac_to_port = {}
        
        # Register REST API
        wsgi = kwargs['wsgi']
        wsgi.register(HostapdAPIController, {'app_instance': self})
        
        self.logger.info("Firewall started - ARP allowed, checking policies via API")

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        """Initialize switch with flows"""
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        # Priority 2: Allow all ARP traffic
        match = parser.OFPMatch(eth_type=0x0806)  # ARP ethertype
        actions = [parser.OFPActionOutput(ofproto.OFPP_NORMAL)]
        self.add_flow(datapath, 2, match, actions)
        self.logger.info(f"Installed ARP allow rule on switch {datapath.id}")

        # Priority 0: Table-miss flow (send to controller)
        match = parser.OFPMatch()
        actions = [parser.OFPActionOutput(ofproto.OFPP_CONTROLLER,
                                         ofproto.OFPCML_NO_BUFFER)]
        self.add_flow(datapath, 0, match, actions)
        
        self.logger.info(f"Switch {datapath.id} connected and configured")

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        """Handle incoming packets"""
        msg = ev.msg
        datapath = msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        in_port = msg.match['in_port']

        # Parse packet
        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocol(ethernet.ethernet)
        
        if eth is None:
            return

        # Skip ARP packets (already handled by flow rule)
        arp_pkt = pkt.get_protocol(arp.arp)
        if arp_pkt is not None:
            return

        # Learn MAC address to port mapping
        dpid = datapath.id
        self.mac_to_port.setdefault(dpid, {})
        self.mac_to_port[dpid][eth.src] = in_port

        # Determine destination
        if eth.dst in self.mac_to_port[dpid]:
            out_port = self.mac_to_port[dpid][eth.dst]
            
            # Check policy from API
            if not self.check_policy(eth.src, eth.dst):
                self.logger.info(f"Policy DENIED: {eth.src} -> {eth.dst}")
                return
            
            self.logger.info(f"Policy ALLOWED: {eth.src} -> {eth.dst}")
        else:
            out_port = ofproto.OFPP_FLOOD

        actions = [parser.OFPActionOutput(out_port)]

        # Install flow to avoid packet-in next time (only for allowed traffic)
        if out_port != ofproto.OFPP_FLOOD:
            # Install flow for original direction
            match = parser.OFPMatch(
                in_port=in_port,
                eth_src=eth.src,
                eth_dst=eth.dst
            )
            self.add_flow(datapath, 1, match, actions)
            
            # Install flow for reverse direction (return traffic)
            reverse_match = parser.OFPMatch(
                in_port=out_port,
                eth_src=eth.dst,
                eth_dst=eth.src
            )
            reverse_actions = [parser.OFPActionOutput(in_port)]
            self.add_flow(datapath, 1, reverse_match, reverse_actions)
            
            self.logger.info(f"Installed bidirectional flows: {eth.src} <-> {eth.dst}")

        # Send packet out
        out = parser.OFPPacketOut(
            datapath=datapath,
            buffer_id=msg.buffer_id,
            in_port=in_port,
            actions=actions,
            data=msg.data if msg.buffer_id == ofproto.OFP_NO_BUFFER else None
        )
        datapath.send_msg(out)

    def check_policy(self, from_mac, to_mac):
        """Check policy via API endpoint"""
        try:
            params = {
                'fromMac': from_mac,
                'toMac': to_mac
            }
            
            response = requests.get(
                POLICY_API_URL,
                params=params,
                timeout=2
            )
            
            if response.status_code == 200:
                result = response.json()
                # API returns Result<ActionDto>
                # Example: {"data": {"action": "allow"}, "statusCode": 200, "messages": []}
                
                action = result.get('data', {}).get('action', '').lower()
                
                if action == 'allow':
                    return True
                elif action == 'deny':
                    return False
                else:
                    self.logger.warning(f"Unknown action '{action}' from policy API, denying by default")
                    return False
            else:
                self.logger.warning(f"Policy API returned {response.status_code}, denying by default")
                return False
                
        except requests.RequestException as e:
            self.logger.error(f"Failed to check policy: {e}, denying by default")
            return False
        except (KeyError, ValueError) as e:
            self.logger.error(f"Failed to parse policy response: {e}, denying by default")
            return False

    def add_flow(self, datapath, priority, match, actions, idle_timeout=0, hard_timeout=0):
        """Add a flow entry to the switch"""
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        inst = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions)]
        
        mod = parser.OFPFlowMod(
            datapath=datapath,
            priority=priority,
            match=match,
            instructions=inst,
            idle_timeout=idle_timeout,
            hard_timeout=hard_timeout
        )
        datapath.send_msg(mod)