from ryu.app.wsgi import ControllerBase, route
from webob import Response
import json

from flow.flow_manager import FlowManager

class HostapdAPIController(ControllerBase):
    
    def __init__(self, req, link, data, **config):
        super(HostapdAPIController, self).__init__(req, link, data, **config)
        self.flow_manager = FlowManager()
        self.app = data['app_instance']

    def _success_response(self, message):
        return Response(
            status=200,
            content_type='application/json',
            body=json.dumps({'status': 'ok', 'message': message}).encode('utf-8')
        )
    
    def _error_response(self, status, message):
        return Response(
            status=status,
            content_type='application/json',
            body=json.dumps({'status': 'error', 'message': message}).encode('utf-8')
        )

    @route('policy', '/policy_update', methods=['POST'])
    def policy_update(self, req, **kwargs):
        try:
            print("=== /policy_update called ===")

            raw_body = req.body

            # Decode bytes to string
            raw_text = raw_body.decode('utf-8')
            print(f"Raw request body (text): {raw_text}")

            data = req.json

            pairs = data.get('pairs', [])
            priority = data.get('priority', 0)
            action = data.get('action', 'deny').lower()  # 'allow' or 'deny'
            allow_new = 1 if action == 'allow' else 0

            print(f"Parsed action: {action} (allow_new={allow_new}), priority: {priority}, number of pairs: {len(pairs)}")

            processed_count = 0

            # Iterate over all switches in flow_table
            for dpid, flows in self.flow_manager.flow_table.items():
                for (src_ip, dst_ip), flow_info in flows.items():
                    
                    # Check if this flow matches any pair from request
                    for pair in pairs:
                        req_src = pair.get('src_ip')
                        req_dst = pair.get('dst_ip')

                        forward_match = (src_ip == req_src and dst_ip == req_dst)
                        reverse_match = (src_ip == req_dst and dst_ip == req_src)

                        if forward_match or reverse_match:

                            # Determine current flow state
                            current_allow = 1 if flow_info['actions'] else 0
                            datapath = flow_info['datapath']
                            out_port = flow_info['out_port']
                            match = {'eth_type': 0x0800, 'ipv4_src': src_ip, 'ipv4_dst': dst_ip}

                            if allow_new == 1:
                                # case 1 and 2: allow -> allow, deny -> allow
                                self.flow_manager.install_flow(datapath, priority, match, out_port, allow=1, update=1)
                            elif allow_new == 0:
                                # case 3 and 4: allow -> deny, deny -> deny
                                self.flow_manager.install_flow(datapath, priority, match, out_port, allow=0, update=1)

                            flow_info['actions'] = [flow_info['datapath'].ofproto_parser.OFPActionOutput(out_port)] if allow_new else []
                            flow_info['priority'] = priority

                            processed_count += 1

            print(f"=== Finished processing {processed_count} IP pairs ===")
            return self._success_response(f"Processed {processed_count} IP pairs")

        except Exception as e:
            print(f"!!! ERROR in /policy_update: {e}")
            import traceback
            traceback.print_exc()
            return self._error_response(500, str(e))

