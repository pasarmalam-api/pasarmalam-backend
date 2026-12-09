"""Admin TOTP enrollment, password-bound challenges and one-use recovery codes."""
import base64
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import time

import pyotp
import qrcode
from cryptography.fernet import Fernet


def cipher():
    key = os.environ.get('ADMIN_MFA_ENCRYPTION_KEY', '').strip()
    if not key:
        raise PermissionError('Authenticator setup is unavailable until the server encryption key is configured')
    return Fernet(key.encode('ascii'))


def migrate(con):
    con.execute('''CREATE TABLE IF NOT EXISTS admin_mfa (
        id INTEGER PRIMARY KEY, enabled INTEGER NOT NULL DEFAULT 0,
        secret TEXT NOT NULL DEFAULT '', pending TEXT NOT NULL DEFAULT '',
        pending_until INTEGER NOT NULL DEFAULT 0, version TEXT NOT NULL,
        last_counter BIGINT NOT NULL DEFAULT -1, recovery TEXT NOT NULL DEFAULT '[]',
        failures INTEGER NOT NULL DEFAULT 0, blocked_until BIGINT NOT NULL DEFAULT 0)''')
    con.execute('''CREATE TABLE IF NOT EXISTS admin_mfa_challenges (
        id TEXT PRIMARY KEY, user_id INTEGER NOT NULL, password_version TEXT NOT NULL,
        mfa_version TEXT NOT NULL, expires_at BIGINT NOT NULL)''')


def credential(con, user_id, lock=False):
    suffix = ' FOR UPDATE' if lock and getattr(con, 'con', None).__class__.__module__.startswith('psycopg') else ''
    return con.execute('SELECT * FROM admin_mfa WHERE id=?' + suffix, (user_id,)).fetchone()


def lock_sqlite(con):
    underlying = getattr(con, 'con', con)
    if underlying.__class__.__module__ == 'sqlite3':
        con.execute('BEGIN IMMEDIATE')


def state(connect, user_id):
    with connect() as con:
        row = credential(con, user_id)
    return {'enabled': bool(row and row['enabled']),
            'configured': bool(os.environ.get('ADMIN_MFA_ENCRYPTION_KEY', '').strip())}


def version(connect, user_id):
    with connect() as con:
        row = credential(con, user_id)
    return row['version'] if row and row['enabled'] else ''


def password_version(password_hash, auth_secret):
    return hmac.new(auth_secret.encode(), password_hash.encode(), hashlib.sha256).hexdigest()


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def allowed(row, stamp):
    return int(row['blocked_until']) <= stamp


def fail(con, row, stamp):
    failures = int(row['failures']) + 1
    blocked = stamp + 300 if failures >= 5 else 0
    con.execute('UPDATE admin_mfa SET failures=?, blocked_until=? WHERE id=?',
                (0 if blocked else failures, blocked, row['id']))


def matched_counter(encrypted, code, stamp, last=-1):
    code = str(code).strip()
    if not re.fullmatch(r'[0-9]{6}', code):
        return None
    totp = pyotp.TOTP(cipher().decrypt(encrypted.encode()).decode())
    counter = stamp // 30
    for candidate in (counter, counter - 1, counter + 1):
        if candidate > last and hmac.compare_digest(totp.at(candidate * 30), code):
            return candidate
    return None


def start(connect, user_id, email, stamp=None):
    stamp = int(time.time()) if stamp is None else stamp
    secret = pyotp.random_base32()
    encrypted = cipher().encrypt(secret.encode()).decode()
    with connect() as con:
        lock_sqlite(con)
        row = credential(con, user_id, lock=True)
        if row and row['enabled']:
            raise PermissionError('Two-factor authentication is already enabled')
        if row and not allowed(row, stamp):
            raise PermissionError('Too many attempts. Wait five minutes')
        if not row:
            con.execute('INSERT INTO admin_mfa (id, version) VALUES (?, ?)', (user_id, secrets.token_hex(16)))
        con.execute('UPDATE admin_mfa SET pending=?, pending_until=? WHERE id=?', (encrypted, stamp + 600, user_id))
    uri = pyotp.TOTP(secret).provisioning_uri(name=email, issuer_name='PasarMalam Admin')
    image = qrcode.make(uri)
    data = io.BytesIO()
    image.save(data, format='PNG')
    return {'secret': secret, 'qr': 'data:image/png;base64,' + base64.b64encode(data.getvalue()).decode(), 'expires_in': 600}


def confirm(connect, user_id, code, stamp=None):
    stamp = int(time.time()) if stamp is None else stamp
    result = None
    with connect() as con:
        lock_sqlite(con)
        row = credential(con, user_id, lock=True)
        if row and not row['enabled'] and row['pending'] and row['pending_until'] > stamp and allowed(row, stamp):
            counter = matched_counter(row['pending'], code, stamp)
            if counter is None:
                fail(con, row, stamp)
            else:
                codes = [secrets.token_hex(12) for _ in range(8)]
                new_version = secrets.token_hex(16)
                con.execute("UPDATE admin_mfa SET enabled=1, secret=pending, pending='', pending_until=0, version=?, last_counter=?, recovery=?, failures=0, blocked_until=0 WHERE id=?",
                            (new_version, counter, json.dumps([digest(c) for c in codes]), user_id))
                result = {'version': new_version, 'recovery_codes': codes}
    if result is None:
        raise PermissionError('Invalid or expired setup code, or too many attempts. Start again after five minutes')
    return result


def challenge(connect, user, auth_secret, stamp=None):
    stamp = int(time.time()) if stamp is None else stamp
    token = secrets.token_urlsafe(32)
    with connect() as con:
        row = credential(con, user['id'])
        if not row or not row['enabled']:
            return None
        if not allowed(row, stamp):
            raise PermissionError('Too many authenticator attempts. Wait five minutes')
        con.execute('DELETE FROM admin_mfa_challenges WHERE expires_at<=?', (stamp,))
        con.execute('INSERT INTO admin_mfa_challenges (id, user_id, password_version, mfa_version, expires_at) VALUES (?, ?, ?, ?, ?)',
                    (digest(token), user['id'], password_version(user['password'], auth_secret), row['version'], stamp + 300))
    return token


def verify(connect, token, code, auth_secret, stamp=None):
    stamp = int(time.time()) if stamp is None else stamp
    if not isinstance(token, str) or not 20 <= len(token) <= 200:
        raise PermissionError('Sign in again to request a new verification code')
    result = None
    with connect() as con:
        lock_sqlite(con)
        request = con.execute('SELECT * FROM admin_mfa_challenges WHERE id=?', (digest(token),)).fetchone()
        if request and request['expires_at'] > stamp:
            row = credential(con, request['user_id'], lock=True)
            user = con.execute('SELECT * FROM users WHERE id=?', (request['user_id'],)).fetchone()
            if (row and row['enabled'] and allowed(row, stamp) and user and user['role'] == 'admin'
                    and user['status'] == 'active' and request['mfa_version'] == row['version']
                    and hmac.compare_digest(request['password_version'], password_version(user['password'], auth_secret))):
                counter = matched_counter(row['secret'], code, stamp, int(row['last_counter']))
                codes = json.loads(row['recovery'])
                recovery = digest(str(code).strip().lower())
                used_recovery = len(str(code).strip()) == 24 and recovery in codes
                if counter is not None or used_recovery:
                    new_version = secrets.token_hex(16) if used_recovery else row['version']
                    if used_recovery:
                        codes.remove(recovery)
                    consumed = con.execute('DELETE FROM admin_mfa_challenges WHERE id=?', (request['id'],))
                    if consumed.rowcount == 1:
                        con.execute('UPDATE admin_mfa SET last_counter=?, recovery=?, version=?, failures=0, blocked_until=0 WHERE id=?',
                                    (counter if counter is not None else row['last_counter'], json.dumps(codes), new_version, row['id']))
                        result = {'user_id': row['id'], 'version': new_version}
                else:
                    fail(con, row, stamp)
    if result is None:
        raise PermissionError('Invalid, reused or expired code. After five failed attempts, wait five minutes')
    return result
