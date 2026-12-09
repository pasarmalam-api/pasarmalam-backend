import http.client
import json
import os
import pathlib
import tempfile
import threading
import unittest
from unittest.mock import patch

import pyotp
from cryptography.fernet import Fernet
import server


class AdminMfaHttp(unittest.TestCase):
    def test_real_routes_enrollment_and_old_session_rejection(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(server, 'DB_PATH', str(pathlib.Path(directory) / 'test.db')), patch.object(server, 'USE_POSTGRES', False), patch.object(server, 'AUTH_SECRET', 'test-only-production-auth-secret-at-least-32-characters'), patch.dict(os.environ, ADMIN_MFA_ENCRYPTION_KEY=Fernet.generate_key().decode()):
            server.init_db()
            httpd = server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            def request(path, data=None, token=''):
                con = http.client.HTTPConnection('127.0.0.1', httpd.server_address[1], timeout=10)
                headers = {'Content-Type':'application/json'}
                if token:
                    headers['Authorization'] = 'Bearer ' + token
                con.request('GET' if data is None else 'POST', path, body=json.dumps(data) if data is not None else None, headers=headers)
                response = con.getresponse()
                payload = json.loads(response.read())
                status = response.status
                cache = response.getheader('Cache-Control')
                con.close()
                return status, payload, cache
            try:
                status, login, _ = request('/api/auth/login', {'email':'admin@pasarmalam.my','password':'admin123'})
                self.assertEqual(status,200)
                old = login['token']
                self.assertEqual(request('/api/admin/mfa/status')[0],401)
                self.assertEqual(request('/api/admin/mfa/setup', {'current_password':'bad'},old)[0],401)
                status, setup, cache = request('/api/admin/mfa/setup', {'current_password':'admin123'}, old)
                self.assertEqual(status,200)
                self.assertEqual(cache,'no-store')
                status, enabled, _ = request('/api/admin/mfa/confirm', {'code':pyotp.TOTP(setup['secret']).now()}, old)
                self.assertEqual(status,200)
                self.assertEqual(len(enabled['recovery_codes']),8)
                self.assertEqual(request('/api/admin/mfa/status',token=old)[0],401)
                status, state, _ = request('/api/admin/mfa/status',token=enabled['token'])
                self.assertEqual(status,200)
                self.assertTrue(state['enabled'])
                status, login, _ = request('/api/auth/login', {'email':'admin@pasarmalam.my','password':'admin123','role':'buyer'})
                self.assertEqual(status,200)
                self.assertTrue(login['mfa_required'])
                self.assertNotIn('token',login)
                status, result, _ = request('/api/auth/admin-mfa', {'challenge':login['challenge'],'code':enabled['recovery_codes'][0]})
                self.assertEqual(status,200)
                self.assertEqual(result['user']['role'],'admin')
                self.assertNotIn('password', result['user'])
                self.assertEqual(request('/api/admin/mfa/status',token=result['token'])[0],200)
                self.assertEqual(request('/api/admin/mfa/status',token=enabled['token'])[0],401)
            finally:
                httpd.shutdown()
                httpd.server_close()
                thread.join(timeout=10)


if __name__ == '__main__':
    unittest.main()
