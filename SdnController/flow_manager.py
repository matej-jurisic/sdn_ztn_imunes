class FlowManager:
    """Upravlja OpenFlow pravilima na switch-evima"""
    
    def __init__(self, logger):
        self.logger = logger
    
    def add_flow(self, datapath, priority, match, actions):
        """Dodaje flow pravilo"""
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        inst = [parser.OFPInstructionActions(
            ofproto.OFPIT_APPLY_ACTIONS, actions)]
        mod = parser.OFPFlowMod(
            datapath=datapath,
            priority=priority,
            match=match,
            instructions=inst
        )
        datapath.send_msg(mod)
        self.logger.debug(f"Flow added: priority={priority}")
    
    def delete_flow(self, datapath, match):
        """Briše flow pravilo"""
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        mod = parser.OFPFlowMod(
            datapath=datapath,
            command=ofproto.OFPFC_DELETE,
            out_port=ofproto.OFPP_ANY,
            out_group=ofproto.OFPG_ANY,
            match=match
        )
        datapath.send_msg(mod)
        self.logger.debug("Flow deleted")
    
    def delete_flows_by_mac(self, datapath, mac):
        """Briše sva pravila za određeni MAC"""
        parser = datapath.ofproto_parser
        try:
            match = parser.OFPMatch(eth_src=mac)
            self.delete_flow(datapath, match)
        except Exception as e:
            self.logger.warning(f"Failed to delete flows for {mac}: {e}")
    
    def install_table_miss(self, datapath):
        """Instalira default pravilo (table-miss)"""
        parser = datapath.ofproto_parser
        ofproto = datapath.ofproto
        
        match = parser.OFPMatch()
        actions = [parser.OFPActionOutput(
            ofproto.OFPP_CONTROLLER,
            ofproto.OFPCML_NO_BUFFER
        )]
        self.add_flow(datapath, 1, match, actions)