from config import TARGET_IP

class FirewallManager:
    """Upravlja autorizacijom klijenata"""
    
    def __init__(self, logger, flow_manager):
        self.logger = logger
        self.flow_manager = flow_manager
        self.authorized_macs = set()
    
    def is_packet_allowed(self, protocols, src_mac):
        """Provjerava je li paket dozvoljen"""
        ip_pkt = protocols['ipv4']
        arp_pkt = protocols['arp']
        
        # Promet OD target IP-a - uvijek dozvoli
        if self._is_from_target(ip_pkt, arp_pkt):
            self.logger.info(f"Allowing traffic FROM {TARGET_IP}")
            return True
        
        # Promet PREMA target IP-u od autoriziranog MAC-a
        if src_mac in self.authorized_macs:
            if self._is_to_target(ip_pkt, arp_pkt):
                self.logger.info(
                    f"Allowing traffic from {src_mac} to {TARGET_IP}")
                return True
            else:
                self.logger.info(
                    f"Dropping packet from {src_mac} - not to {TARGET_IP}")
                return False
        
        self.logger.info(f"Dropping packet from unauthorized MAC: {src_mac}")
        return False
    
    def _is_from_target(self, ip_pkt, arp_pkt):
        """Provjerava dolazi li promet od target IP-a"""
        if ip_pkt and ip_pkt.src == TARGET_IP:
            return True
        if arp_pkt and arp_pkt.src_ip == TARGET_IP:
            return True
        return False
    
    def _is_to_target(self, ip_pkt, arp_pkt):
        """Provjerava ide li promet prema target IP-u"""
        if ip_pkt and ip_pkt.dst == TARGET_IP:
            return True
        if arp_pkt and arp_pkt.dst_ip == TARGET_IP:
            return True
        return False
    
    def authorize_client(self, mac, datapaths):
        """Dodaje MAC u listu autoriziranih"""
        self.authorized_macs.add(mac)
        self.logger.info(f"✓ Allowed {mac} to access {TARGET_IP}")
    
    def revoke_client(self, mac, datapaths):
        """Uklanja autorizaciju za MAC"""
        if mac in self.authorized_macs:
            self.authorized_macs.remove(mac)
        
        # Obriši flow pravila
        for datapath in datapaths.values():
            self.flow_manager.delete_flows_by_mac(datapath, mac)
        
        self.logger.info(f"✓ Blocked {mac} from accessing {TARGET_IP}")
    
    def get_authorized_clients(self):
        """Vraća listu autoriziranih MAC adresa"""
        return list(self.authorized_macs)