"""
Topology Discovery Module

This module handles network topology discovery using LLDP (Link Layer Discovery Protocol).
It periodically sends LLDP packets to discover switch-to-switch connections and maintains
the network topology graph.
"""

import logging
from ryu.lib.packet import packet, ethernet, lldp
from ryu.lib import hub

LLDP_ETHERTYPE = 0x88cc


class TopologyDiscovery:
    """
    Handles LLDP-based topology discovery for SDN network.
    
    Attributes:
        datapaths (dict): Reference to controller's datapath dictionary {dpid: datapath_obj}
        port_info (dict): Stores port information {dpid: {port_no: hw_addr}}
        adjacency (dict): Network links {(src_dpid, dst_dpid): out_port_on_src}
        discovery_interval (int): Seconds between LLDP broadcasts (default: 5)
        logger (Logger): Module-specific logger
    """
    
    def __init__(self, datapaths, port_info, adjacency, discovery_interval=5):
        self.datapaths = datapaths
        self.port_info = port_info
        self.adjacency = adjacency
        self.discovery_interval = discovery_interval
        
        self.logger = logging.getLogger('topology.discovery')
        self.logger.info("Topology Discovery module initialized")
        
        self.discovery_thread = None
    
    def start_discovery(self):
        """
        Start the topology discovery thread.
        """
        self.discovery_thread = hub.spawn(self._discovery_loop)
        self.logger.info(f"Topology discovery started (interval: {self.discovery_interval}s)")
    
    def _discovery_loop(self):
        while True:
            try:
                for dpid, datapath in list(self.datapaths.items()):
                    for port_no, hw_addr in self.port_info.get(dpid, {}).items():
                        lldp_packet = self.build_lldp_packet(datapath, port_no, hw_addr)
                        self._send_lldp_packet(datapath, port_no, lldp_packet)
                        
            except Exception as e:
                self.logger.error(f"Error in discovery loop: {e}", exc_info=True)
            
            hub.sleep(self.discovery_interval)
    
    def build_lldp_packet(self, datapath, port_no, hw_addr):
        """
        Build an LLDP packet for topology discovery.
        
        LLDP packet structure:
        - Ethernet frame with LLDP ethertype
        - Chassis ID TLV: Identifies the source switch (using DPID)
        - Port ID TLV: Identifies the source port number
        - TTL TLV: Time-to-live for this LLDP information (120 seconds)
        - End TLV: Marks end of LLDP data
        
        Args:
            datapath: OpenFlow datapath object representing the switch
            port_no (int): Port number from which this packet will be sent
            hw_addr (str): MAC address of the port
            
        Returns:
            bytes: Serialized LLDP packet ready to be sent
        """
        pkt = packet.Packet()
        pkt.add_protocol(ethernet.ethernet(
            ethertype=LLDP_ETHERTYPE,
            src=hw_addr,
            dst=lldp.LLDP_MAC_NEAREST_BRIDGE
        ))
        
        chassis_id = lldp.ChassisID(
            subtype=lldp.ChassisID.SUB_LOCALLY_ASSIGNED,
            chassis_id=str(datapath.id).encode('ascii')
        )

        port_id = lldp.PortID(
            subtype=lldp.PortID.SUB_PORT_COMPONENT,
            port_id=str(port_no).encode('ascii')
        )
        
        ttl = lldp.TTL(ttl=120)
        
        end = lldp.End()
        
        pkt.add_protocol(lldp.lldp(tlvs=[chassis_id, port_id, ttl, end]))
        
        pkt.serialize()
        
        return pkt.data
    
    def _send_lldp_packet(self, datapath, port_no, lldp_packet_data):
        """
        Send an LLDP packet out of a specific switch port.
        
        Creates an OpenFlow Packet-Out message to send the LLDP packet
        through the specified port on the given switch.
        
        Args:
            datapath: OpenFlow datapath object
            port_no (int): Port number to send the packet from
            lldp_packet_data (bytes): Serialized LLDP packet
        """
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        
        out = parser.OFPPacketOut(
            datapath=datapath,
            buffer_id=ofproto.OFP_NO_BUFFER,
            in_port=ofproto.OFPP_CONTROLLER,
            actions=[parser.OFPActionOutput(port_no)],
            data=lldp_packet_data
        )
        
        datapath.send_msg(out)
    
    def parse_lldp_packet(self, pkt, receiving_dpid, receiving_port):
        """
        Parse an incoming LLDP packet to discover a network link.
        
        When a switch receives an LLDP packet on one of its ports, it means
        that port is connected to another switch. This method extracts the
        sender's information and updates the topology.
        
        Args:
            pkt: Ryu packet object containing the LLDP packet
            receiving_dpid (int): DPID of switch that received this LLDP
            receiving_port (int): Port on which LLDP was received
            
        Returns:
            tuple: (src_dpid, src_port) if LLDP was valid, None otherwise
        """
        try:
            lldp_pkt = pkt.get_protocol(lldp.lldp)
            
            if not lldp_pkt or not lldp_pkt.tlvs:
                self.logger.warning("Invalid LLDP packet received")
                return None
            
            chassis_id_tlv = lldp_pkt.tlvs[0]
            src_dpid = int(chassis_id_tlv.chassis_id.decode('ascii'))

            port_id_tlv = lldp_pkt.tlvs[1]
            src_port = int(port_id_tlv.port_id.decode('ascii'))

            link_key = (receiving_dpid, src_dpid)
            
            if link_key not in self.adjacency:
                self.adjacency[link_key] = receiving_port
                self.logger.info(
                    f"Link discovered: S{receiving_dpid}:P{receiving_port} <-> S{src_dpid}:P{src_port}"
                )
            return (src_dpid, src_port)
            
        except Exception as e:
            self.logger.error(f"Error parsing LLDP packet: {e}", exc_info=True)
            return None
    
    def stop_discovery(self):
        """
        Stop the topology discovery thread.
        """
        if self.discovery_thread:
            hub.kill(self.discovery_thread)
            self.logger.info("Topology discovery stopped")