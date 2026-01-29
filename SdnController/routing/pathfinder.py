"""
Pathfinding and Route Installation Module

This module handles finding shortest paths through the network topology
and installing the necessary OpenFlow rules to forward traffic along those paths.
"""

import logging
from collections import deque


class PathFinder:
    """
    Handles path computation and flow rule installation for SDN routing.
    
    Attributes:
        datapaths (dict): Reference to controller's datapath dictionary {dpid: datapath_obj}
        adjacency (dict): Network topology {(src_dpid, dst_dpid): out_port_on_src}
        hosts (dict): Host locations {mac_addr: (dpid, port_no)}
        flow_manager: FlowManager instance for installing flows
        logger (Logger): Module-specific logger
    """
    
    def __init__(self, datapaths, adjacency, hosts, flow_manager):
        self.datapaths = datapaths
        self.adjacency = adjacency
        self.hosts = hosts
        self.flow_manager = flow_manager
        
        self.logger = logging.getLogger('routing.pathfinder')
        self.logger.info("PathFinder module initialized")
    
    def find_path(self, src_dpid, dst_dpid):
        """
        Find the shortest path between two switches using BFS.
        
        Args:
            src_dpid (int): Source switch datapath ID
            dst_dpid (int): Destination switch datapath ID
            
        Returns:
            list: List of switch DPIDs forming the path [src, ..., dst]
                  Returns None if no path exists
                  Returns [src_dpid] if src and dst are the same
        """
        self.logger.debug(f"Computing path: S{src_dpid} → S{dst_dpid}")
        
        if src_dpid == dst_dpid:
            self.logger.debug(f"Source and destination are the same switch: S{src_dpid}")
            return [src_dpid]

        queue = deque([[src_dpid]])
        visited = {src_dpid}
        
        while queue:
            current_path = queue.popleft()
            current_node = current_path[-1]
            
            self.logger.debug(f"BFS exploring from S{current_node}, path so far: {current_path}")
            
            for (src_switch, dst_switch) in self.adjacency.keys():
                if src_switch == current_node and dst_switch not in visited:
                    if dst_switch == dst_dpid:
                        final_path = current_path + [dst_switch]
                        self.logger.info(f"Path found: {' → '.join(f'S{s}' for s in final_path)}")
                        return final_path
                    
                    visited.add(dst_switch)
                    new_path = current_path + [dst_switch]
                    queue.append(new_path)
                    
                    self.logger.debug(f"BFS added neighbor S{dst_switch} to queue")
        
        self.logger.warning(f"No path exists between S{src_dpid} and S{dst_dpid}")
        return None
    
    def install_path_flows(self, src_mac, dst_mac, src_ip, dst_ip, allow, priority = 0):
        """
        Install bidirectional flow rules along the path between two hosts.
        
        Args:
            src_mac (str): Source host MAC address
            dst_mac (str): Destination host MAC address
            allow (bool): If True, install normal forwarding flows
                          If False, install drop flows (empty actions)
            
        Returns:
            bool: True if path was successfully installed, False otherwise
        """
        if src_mac not in self.hosts:
            self.logger.error(f"Source host {src_mac} not found in host table")
            return False
        
        if dst_mac not in self.hosts:
            self.logger.error(f"Destination host {dst_mac} not found in host table")
            return False
        
        src_dpid, src_port = self.hosts[src_mac]
        dst_dpid, dst_port = self.hosts[dst_mac]
        
        self.logger.info(
            f"Installing path: {src_ip}@S{src_dpid}:P{src_port} → "
            f"{dst_ip}@S{dst_dpid}:P{dst_port}"
        )
        
        path = self.find_path(src_dpid, dst_dpid)
        
        if not path:
            self.logger.error(f"Cannot install flows: no path between S{src_dpid} and S{dst_dpid}")
            return False
        
        for i, switch_dpid in enumerate(path):
            datapath = self.datapaths.get(switch_dpid)
            
            if not datapath:
                self.logger.error(f"Switch S{switch_dpid} not connected, skipping flow installation")
                continue
            
            forward_out_port = self._get_forward_port(i, path, dst_dpid, dst_port)
            reverse_out_port = self._get_reverse_port(i, path, src_dpid, src_port)
            
            self.logger.debug(
                f"S{switch_dpid}: Forward port={forward_out_port}, Reverse port={reverse_out_port}"
            )
            
            if allow:  # normal forwarding
                self.flow_manager.install_flow(
                    datapath=datapath,
                    priority=priority,
                    match={'eth_type':0x0800, 'ipv4_src': src_ip, 'ipv4_dst': dst_ip},
                    out_port=forward_out_port
                )

                self.flow_manager.install_flow(
                    datapath=datapath,
                    priority=priority,
                    match={'eth_type':0x0800, 'ipv4_src': dst_ip, 'ipv4_dst': src_ip},
                    out_port=reverse_out_port
                )
            else:  # DENY - install drop flow
                self.flow_manager.install_flow(
                    datapath=datapath,
                    priority=priority,                  
                    match={'eth_type':0x0800, 'ipv4_src': src_ip, 'ipv4_dst': dst_ip},
                    out_port=forward_out_port,
                    allow=0
                )

                self.flow_manager.install_flow(
                    datapath=datapath,
                    priority=priority,
                    match={'eth_type':0x0800, 'ipv4_src': dst_ip, 'ipv4_dst': src_ip},
                    out_port=reverse_out_port,
                    allow=0
                )
            
            self.logger.info(
                f"Flows installed on S{switch_dpid}: "
                f"({src_mac}→{dst_mac})→P{forward_out_port}, "
                f"({dst_mac}→{src_mac})→P{reverse_out_port}"
            )
        
        if allow:
            self._send_initial_packet(src_dpid, src_port, path, dst_dpid, dst_port)
        
        return True
    
    def _get_forward_port(self, switch_index, path, dst_dpid, dst_port):
        """
        Determine the output port for forward flow on a switch in the path.
        
        Args:
            switch_index (int): Index of current switch in the path
            path (list): List of switch DPIDs in the path
            dst_dpid (int): Destination switch DPID
            dst_port (int): Destination host's port number
            
        Returns:
            int: Output port number for the forward flow
        """
        current_switch = path[switch_index]
        
        if current_switch == dst_dpid:
            return dst_port
        
        next_switch = path[switch_index + 1]
        return self.adjacency[(current_switch, next_switch)]
    
    def _get_reverse_port(self, switch_index, path, src_dpid, src_port):
        """
        Determine the output port for reverse flow on a switch in the path.
        
        Args:
            switch_index (int): Index of current switch in the path
            path (list): List of switch DPIDs in the path
            src_dpid (int): Source switch DPID
            src_port (int): Source host's port number
            
        Returns:
            int: Output port number for the reverse flow
        """
        current_switch = path[switch_index]
        
        if current_switch == src_dpid:
            return src_port
        
        previous_switch = path[switch_index - 1]
        return self.adjacency[(current_switch, previous_switch)]
    
    def _send_initial_packet(self, src_dpid, src_port, path, dst_dpid, dst_port):
        """
        Send the initial packet that triggered path installation.
                
        Args:
            src_dpid (int): Source switch DPID
            src_port (int): Source port number
            path (list): Computed path
            dst_dpid (int): Destination switch DPID
            dst_port (int): Destination port number
        """
        first_datapath = self.datapaths.get(src_dpid)
        
        if not first_datapath:
            self.logger.error(f"Cannot send initial packet: S{src_dpid} not connected")
            return

        if src_dpid == dst_dpid:
            out_port = dst_port
        else:
            next_switch = path[1]
            out_port = self.adjacency[(src_dpid, next_switch)]

        self.flow_manager.send_packet(
            datapath=first_datapath,
            buffer_id=first_datapath.ofproto.OFP_NO_BUFFER,
            in_port=src_port,
            out_port=out_port,
            data=None
        )
        
        self.logger.debug(f"Initial packet sent from S{src_dpid}:P{src_port} → P{out_port}")