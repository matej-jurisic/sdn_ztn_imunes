from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER
from ryu.controller.handler import set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.app.wsgi import WSGIApplication

from firewall_manager import FirewallManager
from flow_manager import FlowManager
from utils.packet_handler import PacketAnalyzer
from api.rest_controller import HostapdAPIController
from config import DEFAULT_PRIORITY

class ExampleSwitch13Firewall(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]
    _CONTEXTS = {'wsgi': WSGIApplication}

    def __init__(self, *args, **kwargs):
        super(ExampleSwitch13Firewall, self).__init__(*args, **kwargs)
        
        # Komponente
        self.flow_manager = FlowManager(self.logger)
        self.firewall_manager = FirewallManager(
            self.logger, self.flow_manager)
        self.packet_analyzer = PacketAnalyzer()
        
        # State
        self.datapaths = {}
        self.mac_to_port = {}
        
        # REST API
        wsgi = kwargs['wsgi']
        wsgi.register(HostapdAPIController, {'app_instance': self})
        
        self.logger.info("Firewall started - blocking all by default")

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        """Inicijalizacija switch-a"""
        datapath = ev.msg.datapath
        self.datapaths[datapath.id] = datapath
        self.mac_to_port.setdefault(datapath.id, {})
        
        self.flow_manager.install_table_miss(datapath)
        self.logger.info("Switch connected - default policy: drop all")

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        """Obrada dolaznih paketa"""
        msg = ev.msg
        datapath = msg.datapath
        parser = datapath.ofproto_parser
        ofproto = datapath.ofproto
        in_port = msg.match['in_port']
        dpid = datapath.id
        
        # Parsiraj paket
        protocols = self.packet_analyzer.parse_packet(msg.data)
        eth = protocols['ethernet']
        
        # Nauči MAC adresu
        self.mac_to_port[dpid][eth.src] = in_port
        
        # Odredi izlazni port
        out_port = self.mac_to_port[dpid].get(
            eth.dst, ofproto.OFPP_FLOOD)
        
        # Provjeri autorizaciju
        if not self.firewall_manager.is_packet_allowed(
                protocols, eth.src):
            return  # Drop
        
        # Proslijedi paket
        actions = [parser.OFPActionOutput(out_port)]
        
        # Instaliraj flow za budućnost
        if out_port != ofproto.OFPP_FLOOD and protocols['ipv4']:
            ip_pkt = protocols['ipv4']
            match = parser.OFPMatch(
                in_port=in_port,
                eth_dst=eth.dst,
                eth_type=0x0800,
                ipv4_dst=ip_pkt.dst
            )
            self.flow_manager.add_flow(
                datapath, DEFAULT_PRIORITY, match, actions)
        
        # Pošalji paket
        out = parser.OFPPacketOut(
            datapath=datapath,
            buffer_id=msg.buffer_id,
            in_port=in_port,
            actions=actions,
            data=msg.data
        )
        datapath.send_msg(out)
    
    # API methods
    def handle_client_connected(self, mac):
        """Callback za povezivanje klijenta"""
        self.firewall_manager.authorize_client(mac, self.datapaths)
    
    def handle_client_disconnected(self, mac):
        """Callback za odjavu klijenta"""
        self.firewall_manager.revoke_client(mac, self.datapaths)
    
    def get_authorized_clients(self):
        """Vraća autorizirane klijente"""
        return self.firewall_manager.get_authorized_clients()