from ryu.app.wsgi import ControllerBase, route
from webob import Response
import json

class HostapdAPIController(ControllerBase):
    
    def __init__(self, req, link, data, **config):
        super(HostapdAPIController, self).__init__(req, link, data, **config)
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