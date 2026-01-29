"""
Flow Management Module

This module provides utility functions for OpenFlow operations including:
- Installing flow rules on switches
- Sending packets from the controller
- (Future) Removing and modifying flows
"""

import logging


class FlowManager:
    """
    Manages OpenFlow flow rules and packet operations.
    
    This class provides a high-level interface for common OpenFlow operations,
    abstracting away the details of OpenFlow message construction and making
    the code more maintainable and testable.
    """
    
    flow_table = {} # dpid -> {(src_mac, dst_mac): flow_info}

    def __init__(self):
        self.logger = logging.getLogger('network.flow_manager')
        self.logger.info("FlowManager module initialized")
    
    def install_flow(self, datapath, priority, match, out_port, allow=1,
                     idle_timeout=0, hard_timeout=0, buffer_id=None, update=0):
        """
        Install a flow rule on an OpenFlow switch.
        
        Args:
            datapath: OpenFlow datapath object (the switch)
            priority (int): Flow priority (0-65535, higher = more important)
            match (dict): Match fields as dict, e.g., {'eth_src': 'aa:bb:cc:dd:ee:ff'}
            out_port (int): Port number to forward matching packets to
            idle_timeout (int): Remove flow after N seconds of inactivity (0 = never)
            hard_timeout (int): Remove flow after N seconds regardless (0 = never)
            buffer_id (int): If provided, apply actions to buffered packet
        
        Returns:
            None
        """
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        match_obj = parser.OFPMatch(**match)
        
        if allow:
            actions = [parser.OFPActionOutput(out_port)]
        else:
            actions = []  # no actions = drop

        instructions = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions)]

        if not update:
            command = ofproto.OFPFC_ADD
        else:
            command = ofproto.OFPFC_MODIFY

        # track flows on switches
        src = match.get('ipv4_src')
        dst = match.get('ipv4_dst')
        if src and dst:
            self.flow_table[datapath.id][(src, dst)] = {
                'priority': priority,
                'actions': actions,
                'datapath': datapath,
                'out_port': out_port
            }
        
        kwargs = {
            'datapath': datapath,
            'priority': priority,
            'match': match_obj,
            'command': command,
            'instructions': instructions,
            'idle_timeout': idle_timeout,
            'hard_timeout': hard_timeout
        }
        
        if buffer_id is not None:
            kwargs['buffer_id'] = buffer_id
        
        flow_mod = parser.OFPFlowMod(**kwargs)
        
        datapath.send_msg(flow_mod)
        
        match_str = ', '.join(f"{k}={v}" for k, v in match.items())
        self.logger.debug(
            f"Flow installed on S{datapath.id}: "
            f"priority={priority}, match=({match_str}), out_port={out_port}"
        )
    
    def send_packet(self, datapath, buffer_id, in_port, out_port, data=None):
        """
        Send a packet from the controller to a switch.
        
        Args:
            datapath: OpenFlow datapath object (the switch)
            buffer_id (int): Buffer ID of packet at switch, or OFP_NO_BUFFER
            in_port (int): Input port number (or OFPP_CONTROLLER for controller)
            out_port (int): Output port number (or OFPP_FLOOD for flooding)
            data (bytes): Raw packet data (required if buffer_id is OFP_NO_BUFFER)
        
        Returns:
            None
        """
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        
        actions = [parser.OFPActionOutput(out_port)]
        
        packet_out = parser.OFPPacketOut(
            datapath=datapath,
            buffer_id=buffer_id,
            in_port=in_port,
            actions=actions,
            data=data
        )
        
        datapath.send_msg(packet_out)
        
        port_name = self._port_to_string(out_port, ofproto)
        self.logger.debug(
            f"PacketOut sent on S{datapath.id}: in_port={in_port} → {port_name}"
        )
    
    def remove_flow(self, datapath, priority, match):
        """
        Remove a specific flow rule from a switch.

        Args:
            datapath: OpenFlow datapath object
            priority (int): Priority of flow to remove
            match (dict): Match fields to identify the flow
        
        Returns:
            None
        """
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        
        match_obj = parser.OFPMatch(**match)
        
        flow_mod = parser.OFPFlowMod(
            datapath=datapath,
            command=ofproto.OFPFC_DELETE,
            out_port=ofproto.OFPP_ANY,
            out_group=ofproto.OFPG_ANY,
            priority=priority,
            match=match_obj
        )
        
        datapath.send_msg(flow_mod)
        
        match_str = ', '.join(f"{k}={v}" for k, v in match.items())
        self.logger.info(
            f"Flow removed from S{datapath.id}: "
            f"priority={priority}, match=({match_str})"
        )
    
    def remove_all_flows(self, datapath):
        """
        Remove all flow rules from a switch (except default table-miss flow).
        
        Args:
            datapath: OpenFlow datapath object
        
        Returns:
            None
        """
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        
        match = parser.OFPMatch()
        
        flow_mod = parser.OFPFlowMod(
            datapath=datapath,
            command=ofproto.OFPFC_DELETE,
            out_port=ofproto.OFPP_ANY,
            out_group=ofproto.OFPG_ANY,
            match=match
        )
        
        datapath.send_msg(flow_mod)
        
        self.logger.info(f"All flows removed from S{datapath.id}")
    
    def _port_to_string(self, port_no, ofproto):
        """
        Convert port number to human-readable string.
        
        Args:
            port_no (int): Port number
            ofproto: OpenFlow protocol object
        
        Returns:
            str: Human-readable port name
        """
        special_ports = {
            ofproto.OFPP_FLOOD: "FLOOD",
            ofproto.OFPP_ALL: "ALL",
            ofproto.OFPP_CONTROLLER: "CONTROLLER",
            ofproto.OFPP_NORMAL: "NORMAL",
            ofproto.OFPP_IN_PORT: "IN_PORT"
        }
        
        return special_ports.get(port_no, f"P{port_no}")