from ryu.lib.packet import packet, ethernet, arp, ipv4

class PacketAnalyzer:
    """Analizira pakete i izvlači potrebne informacije"""
    
    @staticmethod
    def parse_packet(data):
        """Parsira paket i vraća relevantne protokole"""
        pkt = packet.Packet(data)
        eth = pkt.get_protocol(ethernet.ethernet)
        ip_pkt = pkt.get_protocol(ipv4.ipv4)
        arp_pkt = pkt.get_protocol(arp.arp)
        
        return {
            'ethernet': eth,
            'ipv4': ip_pkt,
            'arp': arp_pkt
        }
    
    @staticmethod
    def get_target_mac(protocols, target_ip):
        """Pokušava pronaći MAC adresu za zadani IP"""
        ip_pkt = protocols['ipv4']
        arp_pkt = protocols['arp']
        eth = protocols['ethernet']
        
        if ip_pkt and ip_pkt.src == target_ip:
            return eth.src
        elif arp_pkt and arp_pkt.src_ip == target_ip:
            return arp_pkt.src_mac
        
        return None