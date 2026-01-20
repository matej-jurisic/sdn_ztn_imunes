import struct
from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER, DEAD_DISPATCHER
from ryu.controller.handler import set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.lib.packet import packet, ethernet, lldp
from ryu.lib import hub

LLDP_ETHERTYPE = 0x88cc

class NewHopeDiscoveryController(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super(NewHopeDiscoveryController, self).__init__(*args, **kwargs)
        self.datapaths = {}  
        self.port_info = {}  
        self.links = set()   
        
        self.discovery_thread = hub.spawn(self._monitor)

    def _monitor(self):
        while True:
            try:
                self.send_lldp_packets()
                self.show_topology()
            except Exception as e:
                self.logger.error(f"Discovery loop error: {e}")
            hub.sleep(5)

    def _register_datapath(self, datapath):
        if datapath.id not in self.datapaths:
            print("=================== DISCOVERY ===================")
            self.logger.info(f"Switch connected: {datapath.id}")
            self.datapaths[datapath.id] = datapath
            self.port_info[datapath.id] = {}
            
            # Request initial port stats
            req = datapath.ofproto_parser.OFPPortDescStatsRequest(datapath, 0)
            datapath.send_msg(req)

    def _unregister_datapath(self, datapath):
        if datapath.id in self.datapaths:
            del self.datapaths[datapath.id]
            del self.port_info[datapath.id]
            
            self.links = {l for l in self.links if l[0] != datapath.id and l[2] != datapath.id}

    def add_flow(self, datapath, priority, match, actions):
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        inst = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions)]
        mod = parser.OFPFlowMod(datapath=datapath, priority=priority,
                                match=match, instructions=inst)
        datapath.send_msg(mod)

    @set_ev_cls(ofp_event.EventOFPStateChange, [MAIN_DISPATCHER, DEAD_DISPATCHER])
    def _state_change_handler(self, ev):
        datapath = ev.datapath
        if ev.state == MAIN_DISPATCHER:
            self._register_datapath(datapath)
        elif ev.state == DEAD_DISPATCHER:
            self._unregister_datapath(datapath)

    @set_ev_cls(ofp_event.EventOFPPortDescStatsReply, MAIN_DISPATCHER)
    def port_desc_stats_reply_handler(self, ev):
        datapath = ev.msg.datapath
        dpid = datapath.id
        for p in ev.msg.body:
            # only get physical ports (port number <= OFPP_MAX)
            if p.port_no < datapath.ofproto.OFPP_MAX:
                self.port_info[dpid][p.port_no] = p.hw_addr
                # Log information about discovered ports
                self.logger.info(f"Port discovered: DPID={dpid:#x}, Port={p.port_no}, Name={p.name.decode('utf-8')}, MAC={p.hw_addr}")
        print("")
    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        # Table-miss flow
        match = parser.OFPMatch()
        actions = [parser.OFPActionOutput(ofproto.OFPP_CONTROLLER,
                                          ofproto.OFPCML_NO_BUFFER)]
        self.add_flow(datapath, 0, match, actions)

    '''
    Creating LLDP packet for link discovery
    '''
    def send_lldp_packets(self):
        for dpid, datapath in self.datapaths.items():
            if dpid not in self.port_info:
                continue

            for port_no, hw_addr in self.port_info[dpid].items():
                pkt = packet.Packet()
                
                pkt.add_protocol(ethernet.ethernet(
                    ethertype=LLDP_ETHERTYPE,
                    dst=lldp.LLDP_MAC_NEAREST_BRIDGE,
                    src=hw_addr))

                chassis_id = lldp.ChassisID(
                    subtype=lldp.ChassisID.SUB_LOCALLY_ASSIGNED,
                    chassis_id=str(dpid).encode('ascii'))
                
                port_id = lldp.PortID(
                    subtype=lldp.PortID.SUB_PORT_COMPONENT,
                    port_id=str(port_no).encode('ascii'))
                
                ttl = lldp.TTL(ttl=120)
                end = lldp.End()
                
                pkt.add_protocol(lldp.lldp(tlvs=[chassis_id, port_id, ttl, end]))
                pkt.serialize()

                actions = [datapath.ofproto_parser.OFPActionOutput(port_no)]
                out = datapath.ofproto_parser.OFPPacketOut(
                    datapath=datapath, buffer_id=datapath.ofproto.OFP_NO_BUFFER,
                    in_port=datapath.ofproto.OFPP_CONTROLLER, actions=actions,
                    data=pkt.data)
                datapath.send_msg(out)

    '''
    Parsing LLDP OFPT_PACKET_IN
    '''
    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def _packet_in_handler(self, ev):
        msg = ev.msg
        datapath = msg.datapath
        port = msg.match['in_port']
        
        try:
            pkt = packet.Packet(msg.data)
            eth = pkt.get_protocols(ethernet.ethernet)[0]
        except:
            return

        if eth.ethertype != LLDP_ETHERTYPE:
            return

        try:
            lldp_pkt = pkt.get_protocols(lldp.lldp)[0]
            
            # assume TLV order: ChassisID, PortID
            src_dpid = int(lldp_pkt.tlvs[0].chassis_id.decode('ascii'))
            src_port = int(lldp_pkt.tlvs[1].port_id.decode('ascii'))
            
            dst_dpid = datapath.id
            dst_port = port

            link = (src_dpid, src_port, dst_dpid, dst_port)
            
            if link not in self.links:
                self.logger.info(f"Link Found: S{src_dpid}:P{src_port} <--> S{dst_dpid}:P{dst_port}")
                self.links.add(link)

        except Exception:
            pass

    def show_topology(self):
        if not self.links:
            self.logger.info("Topology: No links yet.")
        else:
            self.logger.info(f"Topology: {len(self.links)} links detected.")
            for l in self.links:
                self.logger.info(l)