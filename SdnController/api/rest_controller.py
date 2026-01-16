from ryu.app.wsgi import ControllerBase, route
from webob import Response
import json

class HostapdAPIController(ControllerBase):
    """REST API za upravljanje klijentima"""
    
    def __init__(self, req, link, data, **config):
        super(HostapdAPIController, self).__init__(req, link, data, **config)
        self.app = data['app_instance']
    
    @route('hostapd', '/hostapd/event', methods=['POST'])
    def receive_hostapd_event(self, req, **kwargs):
        """
        Body: {"event": "connected|disconnected", "mac": "00:11:22:33:44:55"}
        """
        try:
            data = json.loads(req.body.decode('utf-8'))
            event_type = data.get('event')
            mac = data.get('mac')
            
            if not event_type or not mac:
                return self._error_response(
                    400, 'Missing event or mac')
            
            if event_type == "connected":
                self.app.handle_client_connected(mac)
            elif event_type == "disconnected":
                self.app.handle_client_disconnected(mac)
            else:
                return self._error_response(
                    400, 'Invalid event type')
            
            return self._success_response(
                f'{event_type} processed for {mac}')
            
        except Exception as e:
            self.app.logger.error(f"API Error: {e}")
            return self._error_response(500, str(e))
    
    @route('hostapd', '/hostapd/clients', methods=['GET'])
    def get_clients(self, req, **kwargs):
        """Vraća listu autoriziranih klijenata"""
        clients = self.app.get_authorized_clients()
        return Response(
            status=200,
            content_type='application/json',
            body=json.dumps({
                'status': 'ok',
                'count': len(clients),
                'authorized_macs': clients
            }, indent=2).encode('utf-8')
        )
    
    def _success_response(self, message):
        """Helper za success response"""
        return Response(
            status=200,
            content_type='application/json',
            body=json.dumps({
                'status': 'ok',
                'message': message
            }).encode('utf-8')
        )
    
    def _error_response(self, status, message):
        """Helper za error response"""
        return Response(
            status=status,
            content_type='application/json',
            body=json.dumps({
                'status': 'error',
                'message': message
            }).encode('utf-8')
        )