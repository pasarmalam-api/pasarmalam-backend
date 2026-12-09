import ast
import base64
import concurrent.futures
import hashlib
import hmac
import json
import os
import pathlib
import sqlite3
import tempfile
import types
import unittest
from unittest.mock import patch, Mock

import pyotp
from cryptography.fernet import Fernet
import admin_mfa as mfa


class Connection:
    def __init__(self, path):
        self.con = sqlite3.connect(path)
        self.con.row_factory = sqlite3.Row
    def __enter__(self):
        return self
    def __exit__(self, kind, value, trace):
        self.con.rollback() if kind else self.con.commit()
        self.con.close()
    def execute(self, sql, args=()):
        return self.con.execute(sql, args)


class AdminMfaTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = pathlib.Path(self.tmp.name) / 'test.db'
        self.connect = lambda: Connection(self.path)
        self.env = patch.dict(os.environ, ADMIN_MFA_ENCRYPTION_KEY=Fernet.generate_key().decode())
        self.env.start()
        self.addCleanup(self.env.stop)
        self.t = 1800000000
        self.user = {'id': 1, 'role': 'admin', 'status': 'active', 'email':'admin@example.test', 'password':'test-hash'}
        with self.connect() as con:
            con.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, role TEXT, status TEXT, email TEXT, password TEXT, shop_owner_id INTEGER DEFAULT 0, name TEXT DEFAULT 'Admin', shop_name TEXT DEFAULT '', seller_status TEXT DEFAULT 'not_applicable')")
            con.execute('INSERT INTO users (id, role, status, email, password) VALUES (?, ?, ?, ?, ?)', tuple(self.user.values()))
            mfa.migrate(con)
            mfa.migrate(con)

    def enroll(self):
        setup = mfa.start(self.connect, 1, self.user['email'], self.t)
        self.secret = setup['secret']
        result = mfa.confirm(self.connect, 1, pyotp.TOTP(self.secret).at(self.t), self.t)
        self.codes = result['recovery_codes']
        return result

    def challenge(self, stamp=None):
        return mfa.challenge(self.connect, self.user, 'auth-test', self.t + 30 if stamp is None else stamp)

    def verify(self, challenge, code, stamp=None):
        return mfa.verify(self.connect, challenge, code, 'auth-test', self.t + 30 if stamp is None else stamp)

    def test_setup_is_pending_and_secret_is_encrypted(self):
        setup = mfa.start(self.connect, 1, self.user['email'], self.t)
        self.assertFalse(mfa.state(self.connect, 1)['enabled'])
        self.assertTrue(setup['qr'].startswith('data:image/png;base64,'))
        with self.connect() as con:
            row = mfa.credential(con, 1)
            self.assertNotIn(setup['secret'], row['pending'])
            self.assertEqual(row['secret'], '')

    def test_missing_server_key_never_activates(self):
        with patch.dict(os.environ, ADMIN_MFA_ENCRYPTION_KEY=''):
            with self.assertRaises(PermissionError):
                mfa.start(self.connect, 1, self.user['email'], self.t)
        self.assertFalse(mfa.state(self.connect, 1)['enabled'])

    def test_wrong_setup_code_and_expired_setup(self):
        setup = mfa.start(self.connect, 1, self.user['email'], self.t)
        with self.assertRaises(PermissionError):
            mfa.confirm(self.connect, 1, 'invalid', self.t)
        with self.connect() as con:
            self.assertEqual(mfa.credential(con, 1)['failures'], 1)
        with self.assertRaises(PermissionError):
            mfa.confirm(self.connect, 1, pyotp.TOTP(setup['secret']).at(self.t + 600), self.t + 600)

    def test_setup_cannot_replace_enabled_authenticator(self):
        self.enroll()
        with self.assertRaises(PermissionError):
            mfa.start(self.connect, 1, self.user['email'], self.t + 30)

    def test_confirmation_generates_only_hashed_recovery_codes(self):
        result = self.enroll()
        self.assertEqual(len(set(result['recovery_codes'])), 8)
        with self.connect() as con:
            row = mfa.credential(con, 1)
            self.assertEqual(row['pending'], '')
            for code in self.codes:
                self.assertNotIn(code, row['recovery'])

    def test_valid_login_and_used_challenge_rejected(self):
        self.enroll()
        token = self.challenge()
        code = pyotp.TOTP(self.secret).at(self.t + 30)
        self.assertEqual(self.verify(token, code)['user_id'], 1)
        with self.assertRaises(PermissionError):
            self.verify(token, code)

    def test_used_totp_rejected_even_on_new_challenge(self):
        self.enroll()
        code = pyotp.TOTP(self.secret).at(self.t + 30)
        self.verify(self.challenge(), code)
        with self.assertRaises(PermissionError):
            self.verify(self.challenge(), code)

    def test_enrollment_code_cannot_be_reused_for_login(self):
        self.enroll()
        with self.assertRaises(PermissionError):
            self.verify(self.challenge(self.t), pyotp.TOTP(self.secret).at(self.t), self.t)

    def test_throttle_persists_across_new_challenges(self):
        self.enroll()
        for _ in range(5):
            with self.assertRaises(PermissionError):
                self.verify(self.challenge(), 'invalid')
        with self.assertRaises(PermissionError):
            self.challenge()
        with self.assertRaises(PermissionError):
            self.verify('invalid', '123456')
        stamp = self.t + 331
        token = self.challenge(stamp)
        self.assertEqual(self.verify(token, pyotp.TOTP(self.secret).at(stamp), stamp)['user_id'], 1)

    def test_expired_challenge_rejected(self):
        self.enroll()
        token = self.challenge()
        with self.assertRaises(PermissionError):
            self.verify(token, pyotp.TOTP(self.secret).at(self.t + 330), self.t + 330)

    def test_password_change_invalidates_pending_challenge(self):
        self.enroll()
        token = self.challenge()
        with self.connect() as con:
            con.execute("UPDATE users SET password='changed' WHERE id=1")
        with self.assertRaises(PermissionError):
            self.verify(token, pyotp.TOTP(self.secret).at(self.t + 30))

    def test_suspended_or_nonadmin_cannot_finish_challenge(self):
        self.enroll()
        token = self.challenge()
        with self.connect() as con:
            con.execute("UPDATE users SET status='suspended' WHERE id=1")
        with self.assertRaises(PermissionError):
            self.verify(token, pyotp.TOTP(self.secret).at(self.t + 30))
        with self.connect() as con:
            con.execute("UPDATE users SET status='active', role='buyer' WHERE id=1")
        with self.assertRaises(PermissionError):
            self.verify(token, pyotp.TOTP(self.secret).at(self.t + 30))

    def test_recovery_is_one_use_and_rotates_session_version(self):
        before = self.enroll()['version']
        token = self.challenge()
        result = self.verify(token, self.codes[0])
        self.assertNotEqual(result['version'], before)
        with self.assertRaises(PermissionError):
            self.verify(self.challenge(), self.codes[0])
        self.assertEqual(self.verify(self.challenge(), self.codes[1])['user_id'], 1)

    def test_counter_tracks_matching_window_not_server_counter(self):
        self.enroll()
        code = pyotp.TOTP(self.secret).at(self.t + 60)
        self.verify(self.challenge(), code)
        with self.assertRaises(PermissionError):
            self.verify(self.challenge(self.t + 60), code, self.t + 60)

    def test_password_stage_returns_challenge_without_token_or_user(self):
        self.enroll()
        tree = ast.parse(pathlib.Path(__file__).with_name('server.py').read_text(encoding='utf-8'))
        method = next(n for n in next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Handler').body if isinstance(n, ast.FunctionDef) and n.name == 'login')
        capture = Mock()
        ns = dict(connect=self.connect, row_to_dict=dict, verify_password=lambda p, s: True,
                  hash_password=lambda p: 'test-hash', admin_mfa=mfa, AUTH_SECRET='auth-test', send_json=capture,
                  make_token=Mock(side_effect=AssertionError('No token before second factor')))
        with self.connect() as con:
            con.execute("UPDATE users SET password='pbkdf2_sha256$test' WHERE id=1")
        exec(compile(ast.Module(body=[method], type_ignores=[]), '<login>', 'exec'), ns)
        types.MethodType(ns['login'], object())({'email': self.user['email'], 'password':'test', 'role':'buyer'})
        reply = capture.call_args.args[2]
        self.assertTrue(reply['mfa_required'])
        self.assertNotIn('token', reply)
        self.assertNotIn('user', reply)

    def session_functions(self):
        tree = ast.parse(pathlib.Path(__file__).with_name('server.py').read_text(encoding='utf-8'))
        selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ('make_token', 'parse_token')]
        handler = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Handler')
        selected += [next(n for n in handler.body if isinstance(n, ast.FunctionDef) and n.name == 'current_user')]
        ns = dict(admin_mfa=mfa, connect=self.connect, now=lambda:self.t, AUTH_SECRET='auth-test',
                  hmac=hmac, hashlib=hashlib, base64=base64, json=json, row_to_dict=dict)
        exec(compile(ast.Module(body=selected, type_ignores=[]), '<sessions>', 'exec'), ns)
        return ns

    def test_admin_session_requires_second_factor_and_old_sessions_revoked(self):
        ns = self.session_functions()
        old = ns['make_token']({**self.user, 'name':'Admin'})
        result = self.enroll()
        with self.assertRaises(PermissionError):
            ns['make_token']({**self.user, 'name':'Admin'})
        token = ns['make_token']({**self.user, 'name':'Admin'}, mfa_version=result['version'])
        fake = types.SimpleNamespace(headers={'Authorization':'Bearer ' + old})
        self.assertIsNone(ns['current_user'](fake))
        fake.headers['Authorization'] = 'Bearer ' + token
        self.assertEqual(ns['current_user'](fake)['role'], 'admin')
        with self.connect() as con:
            con.execute("UPDATE users SET password='new' WHERE id=1")
        self.assertIsNone(ns['current_user'](fake))

    def test_admin_session_expires_after_eight_hours(self):
        ns = self.session_functions()
        token = ns['make_token']({**self.user, 'name':'Admin'})
        ns['now'] = lambda:self.t + 8 * 3600 + 1
        self.assertIsNone(ns['parse_token'](token))

    def test_concurrent_same_code_only_one_login_succeeds(self):
        self.enroll()
        tokens = [self.challenge(), self.challenge()]
        code = pyotp.TOTP(self.secret).at(self.t + 30)
        def attempt(token):
            try:
                self.verify(token, code)
                return True
            except PermissionError:
                return False
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sum(pool.map(attempt, tokens)), 1)


if __name__ == '__main__':
    unittest.main()
