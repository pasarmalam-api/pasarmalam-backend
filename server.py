from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import base64
from lalamove import Client as LalamoveClient, LalamoveError
import delivery
import cod_policy
import branches
import seller_shops
import shop_branding
import seller_ai
import chat
import easyparcel
import account_deletion
import admin_mfa
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import time
import threading
import math
from html import escape
import urllib.parse
import urllib.request
from decimal import Decimal, InvalidOperation

DB_PATH = os.environ.get("PASARMALAM_DB", "pasarmalam.sqlite3")
DATABASE_URL = os.environ.get("DATABASE_URL", "")
USE_POSTGRES = DATABASE_URL.startswith(("postgres://", "postgresql://"))
PORT = int(os.environ.get("PORT", "8080"))
AUTH_SECRET = os.environ.get("AUTH_SECRET", "pasarmalam-dev-secret-change-me")
ADMIN_RESET_CODE = os.environ.get("ADMIN_RESET_CODE", "")
PUBLIC_BASE_URL = os.environ.get("PUBLIC_BASE_URL", "https://pasarmalam-backend.onrender.com")
def production_app_url(env_key, fallback):
    value = os.environ.get(env_key, fallback).strip()
    if "tiiny.site" in value:
        return fallback
    return value


ADMIN_APP_URL = os.environ.get("ADMIN_APP_URL", "https://bronze-kally-50.tiiny.site").strip().rstrip("/")
ADMIN_RESET_EMAIL = os.environ.get("ADMIN_RESET_EMAIL", "pasahmalla@gmail.com")
RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
RESEND_FROM_EMAIL = os.environ.get("RESEND_FROM_EMAIL", "PasarMalam <otp@mail.pasarmalamapp.com>")
BUYER_APP_URL = production_app_url("BUYER_APP_URL", "https://www.pasarmalamapp.com/buyer")
TOYYIBPAY_SECRET_KEY = os.environ.get("TOYYIBPAY_SECRET_KEY", "")
TOYYIBPAY_CATEGORY_CODE = os.environ.get("TOYYIBPAY_CATEGORY_CODE", "")
TOYYIBPAY_MODE = os.environ.get("TOYYIBPAY_MODE", "sandbox").lower()
TOYYIBPAY_BASE_URL = "https://dev.toyyibpay.com" if TOYYIBPAY_MODE != "live" else "https://toyyibpay.com"
BILLPLZ_API_KEY = os.environ.get("BILLPLZ_API_KEY", "")
BILLPLZ_COLLECTION_ID = os.environ.get("BILLPLZ_COLLECTION_ID", "")
BILLPLZ_X_SIGNATURE_KEY = os.environ.get("BILLPLZ_X_SIGNATURE_KEY", "")
BILLPLZ_CARD_API_KEY = os.environ.get("BILLPLZ_CARD_API_KEY", "")
BILLPLZ_CARD_COLLECTION_ID = os.environ.get("BILLPLZ_CARD_COLLECTION_ID", "")
BILLPLZ_CARD_X_SIGNATURE_KEY = os.environ.get("BILLPLZ_CARD_X_SIGNATURE_KEY", "")
BILLPLZ_MODE = os.environ.get("BILLPLZ_MODE", "sandbox").lower()
BILLPLZ_BASE_URL = "https://www.billplz-sandbox.com" if BILLPLZ_MODE != "live" else "https://www.billplz.com"
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
SHOP_CATEGORIES = ("Phones", "Chargers", "Electronics", "Car Parts", "Hardware", "Stationery", "Toys", "Shoes", "Clothes", "Meals", "Street Food", "Food", "Drinks", "Groceries", "Cosmetics")


if USE_POSTGRES:
    import psycopg
    from psycopg.rows import dict_row


class CursorProxy:
    def __init__(self, cursor, lastrowid=None):
        self.cursor = cursor
        self.lastrowid = lastrowid

    @property
    def rowcount(self):
        return self.cursor.rowcount

    def fetchone(self):
        return self.cursor.fetchone()

    def fetchall(self):
        return self.cursor.fetchall()

    def __iter__(self):
        return iter(self.cursor)


class DbConnection:
    def __init__(self, con):
        self.con = con

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type:
            self.con.rollback()
        else:
            self.con.commit()
        self.con.close()

    def execute(self, sql, params=None):
        params = params or []
        if USE_POSTGRES:
            sql = sql.replace("?", "%s")
            upper_sql = sql.lstrip().upper()
            should_return_id = upper_sql.startswith("INSERT ") and " RETURNING " not in upper_sql and "INTO ADMIN_SETTINGS" not in upper_sql
            if should_return_id:
                sql = sql.rstrip().rstrip(";") + " RETURNING id"
            cur = self.con.execute(sql, params)
            lastrowid = None
            if should_return_id:
                row = cur.fetchone()
                lastrowid = row["id"] if isinstance(row, dict) else row[0]
            return CursorProxy(cur, lastrowid)
        return self.con.execute(sql, params)

    def executemany(self, sql, rows):
        if USE_POSTGRES:
            sql = sql.replace("?", "%s")
            with self.con.cursor() as cur:
                return cur.executemany(sql, rows)
        return self.con.executemany(sql, rows)

    def executescript(self, script):
        if USE_POSTGRES:
            for statement in postgres_schema_statements():
                self.execute(statement)
            return None
        return self.con.executescript(script)


def connect():
    if USE_POSTGRES:
        return DbConnection(psycopg.connect(DATABASE_URL, row_factory=dict_row))
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return DbConnection(con)


def row_to_dict(row):
    if isinstance(row, dict):
        return dict(row)
    return {key: row[key] for key in row.keys()}


def now():
    return int(time.time())


def as_float(value):
    if isinstance(value, Decimal):
        return float(value)
    return float(value or 0)


def create_notification(con, role, user_id, title, body, type_="info", target_url=""):
    con.execute(
        "INSERT INTO notifications (role, user_id, title, body, type, target_url, read_at, created_at) VALUES (?, ?, ?, ?, ?, ?, 0, ?)",
        (role, int(user_id or 0), title, body, type_, target_url, now()),
    )


def notify_admins(con, title, body, type_="admin", target_url=""):
    create_notification(con, "admin", 0, title, body, type_, target_url)


def order_context(con, order_id):
    row = con.execute(
        """
        SELECT orders.*, products.seller_id, products.name AS product_name, products.shop AS seller_shop
        FROM orders LEFT JOIN products ON products.id = orders.product_id
        WHERE orders.id = ?
        """,
        (int(order_id),),
    ).fetchone()
    return row_to_dict(row) if row else None


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"pbkdf2_sha256${salt}${base64.urlsafe_b64encode(digest).decode('ascii')}"


def verify_password(password, stored):
    if not stored:
        return False
    if not stored.startswith("pbkdf2_sha256$"):
        return hmac.compare_digest(password, stored)
    _, salt, digest = stored.split("$", 2)
    expected = hash_password(password, salt)
    return hmac.compare_digest(expected, stored)


def make_token(user, mfa_version=None):
    payload = {"id": user["id"], "role": user["role"], "name": user["name"], "email": user.get("email", ""), "shop_name": user.get("shop_name", ""), "exp": now() + 60 * 60 * 24 * 30}
    if user['role'] == 'admin':
        required = admin_mfa.version(connect, user['id'])
        if required and (not mfa_version or not hmac.compare_digest(required, mfa_version)):
            raise PermissionError('Admin authenticator verification required')
        with connect() as con:
            row = con.execute('SELECT password FROM users WHERE id=?', (user['id'],)).fetchone()
        payload['password_version'] = admin_mfa.password_version(row['password'], AUTH_SECRET)
        payload['admin_mfa_version'] = required
        payload['exp'] = now() + 60 * 60 * 8
    if user['role'] in ('buyer', 'seller'):
        with connect() as con:
            shop = con.execute('SELECT shop_owner_id FROM users WHERE id=?', (user['id'],)).fetchone()
            owner_id = shop['shop_owner_id'] if shop and shop['shop_owner_id'] else user['id']
            payload['account_id'] = owner_id
            row = con.execute('SELECT password FROM users WHERE id=?', (owner_id,)).fetchone()
        if row:
            payload['password_version'] = hmac.new(AUTH_SECRET.encode(), row['password'].encode(), hashlib.sha256).hexdigest()
    body = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8")).decode("ascii")
    sig = hmac.new(AUTH_SECRET.encode("utf-8"), body.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


def parse_token(token):
    if not token or "." not in token:
        return None
    body, sig = token.rsplit(".", 1)
    expected = hmac.new(AUTH_SECRET.encode("utf-8"), body.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, sig):
        return None
    payload = json.loads(base64.urlsafe_b64decode(body.encode("ascii")).decode("utf-8"))
    if payload.get("exp", 0) < now():
        return None
    return payload


def init_db():
    with connect() as con:
        con.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              role TEXT NOT NULL CHECK(role IN ('buyer','seller','admin')),
              name TEXT NOT NULL,
              phone TEXT DEFAULT '',
              email TEXT UNIQUE NOT NULL,
              password TEXT NOT NULL,
              address TEXT DEFAULT '',
              shop_name TEXT DEFAULT '',
              identity_type TEXT DEFAULT '',
              identity_number TEXT DEFAULT '',
              business_type TEXT DEFAULT '',
              ssm_number TEXT DEFAULT '',
              ssm_document_url TEXT DEFAULT '',
              business_verification_status TEXT DEFAULT 'not_submitted',
              business_verification_submitted_at INTEGER DEFAULT 0,
              bank_name TEXT DEFAULT '',
              bank_account_name TEXT DEFAULT '',
              bank_account_number TEXT DEFAULT '',
              status TEXT DEFAULT 'active',
              seller_status TEXT DEFAULT 'pending',
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS products (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              seller_id INTEGER DEFAULT 1,
              name TEXT NOT NULL,
              shop TEXT NOT NULL,
              category TEXT NOT NULL,
              price REAL NOT NULL,
              stock INTEGER NOT NULL DEFAULT 0,
              condition TEXT NOT NULL CHECK(condition IN ('New','Used')),
              price_mode TEXT NOT NULL CHECK(price_mode IN ('Fixed','Negotiable')),
              description TEXT DEFAULT '',
              warranty TEXT DEFAULT '',
              variants TEXT DEFAULT '[]',
              images TEXT DEFAULT '[]',
              image_url TEXT DEFAULT '',
              moderation_status TEXT DEFAULT 'approved',
              rating REAL DEFAULT 4.8,
              sold INTEGER DEFAULT 0,
              shipping_type TEXT DEFAULT 'Lalamove Regular',
              weight_kg REAL DEFAULT 0.5,
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS cart_items (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              buyer_id INTEGER NOT NULL DEFAULT 1,
              product_id INTEGER NOT NULL,
              quantity INTEGER NOT NULL DEFAULT 1,
              variant TEXT DEFAULT '',
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS wishlist (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              buyer_id INTEGER NOT NULL DEFAULT 1,
              product_id INTEGER NOT NULL,
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              product_id INTEGER,
              buyer_name TEXT NOT NULL,
              seller_name TEXT NOT NULL,
              sender_role TEXT NOT NULL CHECK(sender_role IN ('buyer','seller')),
              body TEXT NOT NULL,
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS reviews (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              product_id INTEGER,
              seller_id INTEGER DEFAULT 1,
              buyer_name TEXT NOT NULL,
              rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
              title TEXT NOT NULL,
              body TEXT NOT NULL,
              seller_reply TEXT DEFAULT '',
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS orders (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              buyer_id INTEGER DEFAULT 1,
              buyer_name TEXT NOT NULL,
              product_id INTEGER NOT NULL,
              quantity INTEGER NOT NULL DEFAULT 1,
              variant TEXT DEFAULT '',
              address TEXT DEFAULT '',
              total REAL NOT NULL,
              logistics_method TEXT NOT NULL,
              logistics_fee REAL NOT NULL,
              payment_method TEXT DEFAULT 'E-Wallet',
              payment_status TEXT NOT NULL DEFAULT 'unpaid',
              payment_reference TEXT DEFAULT '',
              payment_url TEXT DEFAULT '',
              payment_proof_url TEXT DEFAULT '',
              payment_review_note TEXT DEFAULT '',
              payment_reviewed_at INTEGER DEFAULT 0,
              order_status TEXT NOT NULL DEFAULT 'placed',
              escrow_status TEXT NOT NULL DEFAULT 'holding',
              status_updated_at INTEGER DEFAULT 0,
              delivered_at INTEGER DEFAULT 0,
              completed_at INTEGER DEFAULT 0,
              return_deadline_at INTEGER DEFAULT 0,
              escrow_release_at INTEGER DEFAULT 0,
              tracking_no TEXT DEFAULT '',
              awb_label TEXT DEFAULT '',
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS returns (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              buyer_id INTEGER DEFAULT 1,
              order_id INTEGER NOT NULL,
              buyer_name TEXT NOT NULL,
              reason TEXT NOT NULL,
              request_type TEXT NOT NULL DEFAULT 'Return/Refund',
              status TEXT NOT NULL DEFAULT 'requested',
              evidence_url TEXT DEFAULT '',
              seller_response TEXT DEFAULT '',
              dispute_status TEXT DEFAULT 'open',
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS payments (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              order_id INTEGER NOT NULL,
              provider TEXT NOT NULL,
              bill_code TEXT DEFAULT '',
              amount REAL NOT NULL,
              status TEXT NOT NULL DEFAULT 'pending',
              checkout_url TEXT DEFAULT '',
              raw_response TEXT DEFAULT '',
              created_at INTEGER NOT NULL,
              updated_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS campaigns (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              seller_id INTEGER DEFAULT 1,
              name TEXT NOT NULL,
              type TEXT NOT NULL,
              value TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'active',
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS wallet (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              seller_id INTEGER DEFAULT 1,
              order_id INTEGER DEFAULT 0,
              type TEXT NOT NULL,
              amount REAL NOT NULL,
              gross_amount REAL DEFAULT 0,
              commission_rate REAL DEFAULT 0,
              commission_amount REAL DEFAULT 0,
              seller_earning REAL DEFAULT 0,
              status TEXT DEFAULT 'pending',
              reviewed_at INTEGER DEFAULT 0,
              payout_proof_url TEXT DEFAULT '',
              payout_reference TEXT DEFAULT '',
              payout_paid_at INTEGER DEFAULT 0,
              note TEXT DEFAULT '',
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS admin_settings (
              key TEXT PRIMARY KEY,
              value TEXT NOT NULL,
              updated_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS audit_logs (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              actor_id INTEGER DEFAULT 0,
              action TEXT NOT NULL,
              target_type TEXT DEFAULT '',
              target_id INTEGER DEFAULT 0,
              note TEXT DEFAULT '',
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS email_otps (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              email TEXT NOT NULL,
              code_hash TEXT NOT NULL,
              purpose TEXT NOT NULL DEFAULT 'buyer_signup',
              verified INTEGER DEFAULT 0,
              attempts INTEGER DEFAULT 0,
              expires_at INTEGER NOT NULL,
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS notifications (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              role TEXT NOT NULL,
              user_id INTEGER DEFAULT 0,
              title TEXT NOT NULL,
              body TEXT NOT NULL,
              type TEXT DEFAULT 'info',
              target_url TEXT DEFAULT '',
              read_at INTEGER DEFAULT 0,
              created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS support_tickets (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              user_id INTEGER DEFAULT 0,
              role TEXT NOT NULL DEFAULT 'buyer',
              name TEXT NOT NULL,
              email TEXT DEFAULT '',
              category TEXT NOT NULL DEFAULT 'General',
              subject TEXT NOT NULL,
              message TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'open',
              priority TEXT NOT NULL DEFAULT 'normal',
              admin_response TEXT DEFAULT '',
              updated_at INTEGER DEFAULT 0,
              created_at INTEGER NOT NULL
            );
            """
        )
        migrate_products(con)
        chat.migrate(con, table_columns(con, "messages"))
        migrate_orders(con)
        migrate_payments(con)
        migrate_wallet(con)
        migrate_reviews(con)
        migrate_returns(con)
        migrate_users(con)
        admin_mfa.migrate(con)
        migrate_passwords(con)
        seed(con)
        sync_demo_seller_ownership(con)
        ensure_admin(con)
        ensure_admin_settings(con)
        migrate_email_otps(con)
        migrate_notifications(con)
        migrate_support_tickets(con)
        migrate_seller_email_queue(con)
        account_deletion.migrate(con, USE_POSTGRES)


def migrate_seller_email_queue(con):
    pk = "SERIAL PRIMARY KEY" if USE_POSTGRES else "INTEGER PRIMARY KEY AUTOINCREMENT"
    con.execute(f"""CREATE TABLE IF NOT EXISTS seller_email_queue (
        id {pk}, user_id INTEGER NOT NULL, kind TEXT NOT NULL,
        recipient TEXT NOT NULL, subject TEXT NOT NULL, html TEXT NOT NULL,
        created_at BIGINT NOT NULL, sent_at BIGINT DEFAULT 0,
        attempts INTEGER DEFAULT 0, next_attempt_at BIGINT DEFAULT 0,
        UNIQUE(user_id, kind))""")


def queue_seller_emails(con, user_id, data):
    name = escape(data["name"])
    shop = escape(data["shop_name"])
    acknowledgement = (
        f"<p>Hello {name},</p><h2>Thank you for your registration</h2>"
        f"<p>We have received your seller application for {shop}. Your status is <strong>Pending review</strong>.</p>"
        "<p>You will be contacted shortly. Seller access will be available after approval.</p>"
        "<p>Terima kasih atas pendaftaran anda. Permohonan penjual anda sedang menunggu semakan. "
        "Kami akan menghubungi anda tidak lama lagi.</p><p>PasarMalam</p>"
    )
    admin_message = (
        f"<h2>New seller application #{user_id}</h2><p>Status: Pending review</p>"
        f"<p>Name: {name}<br>Shop: {shop}<br>Email: {escape(data['email'])}"
        f"<br>Phone: {escape(data.get('phone', ''))}</p>"
        '<p><a href="https://bronze-kally-50.tiiny.site/sellers.html">Review seller application</a></p>'
    )
    for kind, recipient, subject, html in (
        ("acknowledgement", data["email"].strip(), "PasarMalam seller registration received - Pending review", acknowledgement),
        ("admin", "pasahmallam@gmail.com", "PasarMalam - New seller application", admin_message),
    ):
        con.execute("INSERT INTO seller_email_queue (user_id, kind, recipient, subject, html, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (user_id, kind, recipient, subject, html, now()))
    notify_admins(con, f"New seller application #{user_id}", f"{data['shop_name']} is awaiting review.", "seller", "sellers.html")


def deliver_seller_emails():
    if not RESEND_API_KEY:
        return
    with connect() as con:
        rows = [row_to_dict(row) for row in con.execute(
            "SELECT * FROM seller_email_queue WHERE sent_at = 0 AND attempts < 8 AND next_attempt_at <= ? ORDER BY id LIMIT 20", (now(),))]
    for row in rows:
        try:
            send_email(row["recipient"], row["subject"], row["html"], idempotency_key=f"seller-registration-{row['user_id']}-{row['kind']}")
        except Exception:
            with connect() as con:
                con.execute("UPDATE seller_email_queue SET attempts = attempts + 1, next_attempt_at = ? WHERE id = ?",
                            (now() + min(3600, 60 * 2 ** row["attempts"]), row["id"]))
            print(f"Seller registration email {row['id']} failed; attempt {row['attempts'] + 1}/8", flush=True)
        else:
            with connect() as con:
                con.execute("UPDATE seller_email_queue SET sent_at = ?, attempts = attempts + 1 WHERE id = ?", (now(), row["id"]))


def seller_email_worker():
    while True:
        try:
            with connect() as con:
                account_deletion.expire_identity(con, now())
            deliver_seller_emails()
        except Exception:
            print("Seller registration email queue could not be processed", flush=True)
        time.sleep(30)


def postgres_schema_statements():
    return [
        """
        CREATE TABLE IF NOT EXISTS users (
          id SERIAL PRIMARY KEY,
          role TEXT NOT NULL CHECK(role IN ('buyer','seller','admin')),
          name TEXT NOT NULL,
          phone TEXT DEFAULT '',
          email TEXT UNIQUE NOT NULL,
          password TEXT NOT NULL,
          address TEXT DEFAULT '',
          shop_name TEXT DEFAULT '',
          identity_type TEXT DEFAULT '',
          identity_number TEXT DEFAULT '',
          business_type TEXT DEFAULT '',
          ssm_number TEXT DEFAULT '',
          ssm_document_url TEXT DEFAULT '',
          business_verification_status TEXT DEFAULT 'not_submitted',
          business_verification_submitted_at INTEGER DEFAULT 0,
          bank_name TEXT DEFAULT '',
          bank_account_name TEXT DEFAULT '',
          bank_account_number TEXT DEFAULT '',
          status TEXT DEFAULT 'active',
          seller_status TEXT DEFAULT 'pending',
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS products (
          id SERIAL PRIMARY KEY,
          seller_id INTEGER DEFAULT 1,
          name TEXT NOT NULL,
          shop TEXT NOT NULL,
          category TEXT NOT NULL,
          price DOUBLE PRECISION NOT NULL,
          stock INTEGER NOT NULL DEFAULT 0,
          condition TEXT NOT NULL CHECK(condition IN ('New','Used')),
          price_mode TEXT NOT NULL CHECK(price_mode IN ('Fixed','Negotiable')),
          description TEXT DEFAULT '',
          warranty TEXT DEFAULT '',
          variants TEXT DEFAULT '[]',
          images TEXT DEFAULT '[]',
          image_url TEXT DEFAULT '',
          moderation_status TEXT DEFAULT 'approved',
          rating DOUBLE PRECISION DEFAULT 4.8,
          sold INTEGER DEFAULT 0,
          shipping_type TEXT DEFAULT 'Lalamove Regular',
          weight_kg DOUBLE PRECISION DEFAULT 0.5,
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS cart_items (
          id SERIAL PRIMARY KEY,
          buyer_id INTEGER NOT NULL DEFAULT 1,
          product_id INTEGER NOT NULL,
          quantity INTEGER NOT NULL DEFAULT 1,
          variant TEXT DEFAULT '',
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS wishlist (
          id SERIAL PRIMARY KEY,
          buyer_id INTEGER NOT NULL DEFAULT 1,
          product_id INTEGER NOT NULL,
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS messages (
          id SERIAL PRIMARY KEY,
          product_id INTEGER,
          buyer_name TEXT NOT NULL,
          seller_name TEXT NOT NULL,
          sender_role TEXT NOT NULL CHECK(sender_role IN ('buyer','seller')),
          body TEXT NOT NULL,
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS reviews (
          id SERIAL PRIMARY KEY,
          product_id INTEGER,
          seller_id INTEGER DEFAULT 1,
          buyer_name TEXT NOT NULL,
          rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
          title TEXT NOT NULL,
          body TEXT NOT NULL,
          seller_reply TEXT DEFAULT '',
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS orders (
          id SERIAL PRIMARY KEY,
          buyer_id INTEGER DEFAULT 1,
          buyer_name TEXT NOT NULL,
          product_id INTEGER NOT NULL,
          quantity INTEGER NOT NULL DEFAULT 1,
          variant TEXT DEFAULT '',
          address TEXT DEFAULT '',
          total DOUBLE PRECISION NOT NULL,
          logistics_method TEXT NOT NULL,
          logistics_fee DOUBLE PRECISION NOT NULL,
          payment_method TEXT DEFAULT 'E-Wallet',
          payment_status TEXT NOT NULL DEFAULT 'unpaid',
          payment_reference TEXT DEFAULT '',
          payment_url TEXT DEFAULT '',
          payment_proof_url TEXT DEFAULT '',
          payment_review_note TEXT DEFAULT '',
          payment_reviewed_at INTEGER DEFAULT 0,
          order_status TEXT NOT NULL DEFAULT 'placed',
          escrow_status TEXT NOT NULL DEFAULT 'holding',
          status_updated_at INTEGER DEFAULT 0,
          delivered_at INTEGER DEFAULT 0,
          completed_at INTEGER DEFAULT 0,
          return_deadline_at INTEGER DEFAULT 0,
          escrow_release_at INTEGER DEFAULT 0,
          tracking_no TEXT DEFAULT '',
          awb_label TEXT DEFAULT '',
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS payments (
          id SERIAL PRIMARY KEY,
          order_id INTEGER NOT NULL,
          provider TEXT NOT NULL,
          bill_code TEXT DEFAULT '',
          amount DOUBLE PRECISION NOT NULL,
          status TEXT NOT NULL DEFAULT 'pending',
          checkout_url TEXT DEFAULT '',
          raw_response TEXT DEFAULT '',
          created_at INTEGER NOT NULL,
          updated_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS returns (
          id SERIAL PRIMARY KEY,
          buyer_id INTEGER DEFAULT 1,
          order_id INTEGER NOT NULL,
          buyer_name TEXT NOT NULL,
          reason TEXT NOT NULL,
          request_type TEXT NOT NULL DEFAULT 'Return/Refund',
          status TEXT NOT NULL DEFAULT 'requested',
          evidence_url TEXT DEFAULT '',
          seller_response TEXT DEFAULT '',
          dispute_status TEXT DEFAULT 'open',
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS campaigns (
          id SERIAL PRIMARY KEY,
          seller_id INTEGER DEFAULT 1,
          name TEXT NOT NULL,
          type TEXT NOT NULL,
          value TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'active',
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS wallet (
          id SERIAL PRIMARY KEY,
          seller_id INTEGER DEFAULT 1,
          order_id INTEGER DEFAULT 0,
          type TEXT NOT NULL,
          amount DOUBLE PRECISION NOT NULL,
          gross_amount DOUBLE PRECISION DEFAULT 0,
          commission_rate DOUBLE PRECISION DEFAULT 0,
          commission_amount DOUBLE PRECISION DEFAULT 0,
          seller_earning DOUBLE PRECISION DEFAULT 0,
          status TEXT DEFAULT 'pending',
          reviewed_at INTEGER DEFAULT 0,
          payout_proof_url TEXT DEFAULT '',
          payout_reference TEXT DEFAULT '',
          payout_paid_at INTEGER DEFAULT 0,
          note TEXT DEFAULT '',
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS admin_settings (
          key TEXT PRIMARY KEY,
          value TEXT NOT NULL,
          updated_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS audit_logs (
          id SERIAL PRIMARY KEY,
          actor_id INTEGER DEFAULT 0,
          action TEXT NOT NULL,
          target_type TEXT DEFAULT '',
          target_id INTEGER DEFAULT 0,
          note TEXT DEFAULT '',
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS email_otps (
          id SERIAL PRIMARY KEY,
          email TEXT NOT NULL,
          code_hash TEXT NOT NULL,
          purpose TEXT NOT NULL DEFAULT 'buyer_signup',
          verified INTEGER DEFAULT 0,
          attempts INTEGER DEFAULT 0,
          expires_at INTEGER NOT NULL,
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS notifications (
          id SERIAL PRIMARY KEY,
          role TEXT NOT NULL,
          user_id INTEGER DEFAULT 0,
          title TEXT NOT NULL,
          body TEXT NOT NULL,
          type TEXT DEFAULT 'info',
          target_url TEXT DEFAULT '',
          read_at INTEGER DEFAULT 0,
          created_at INTEGER NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS support_tickets (
          id SERIAL PRIMARY KEY,
          user_id INTEGER DEFAULT 0,
          role TEXT NOT NULL DEFAULT 'buyer',
          name TEXT NOT NULL,
          email TEXT DEFAULT '',
          category TEXT NOT NULL DEFAULT 'General',
          subject TEXT NOT NULL,
          message TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'open',
          priority TEXT NOT NULL DEFAULT 'normal',
          admin_response TEXT DEFAULT '',
          updated_at INTEGER DEFAULT 0,
          created_at INTEGER NOT NULL
        )
        """,
    ]


def table_columns(con, table):
    if USE_POSTGRES:
        rows = con.execute(
            """
            SELECT column_name AS name
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = ?
            """,
            (table,),
        )
        return {row["name"] for row in rows}
    return {row["name"] for row in con.execute(f"PRAGMA table_info({table})")}


def migrate_products(con):
    columns = table_columns(con, "products")
    additions = {
        "seller_id": "INTEGER DEFAULT 1",
        "warranty": "TEXT DEFAULT ''",
        "variants": "TEXT DEFAULT '[]'",
        "images": "TEXT DEFAULT '[]'",
        "image_url": "TEXT DEFAULT ''",
        "moderation_status": "TEXT DEFAULT 'approved'",
        "rating": "REAL DEFAULT 4.8",
        "sold": "INTEGER DEFAULT 0",
        "shipping_type": "TEXT DEFAULT 'Lalamove Regular'",
        "weight_kg": "REAL DEFAULT 0.5",
        "selling_mode": "TEXT NOT NULL DEFAULT 'retail'",
        "minimum_order": "INTEGER NOT NULL DEFAULT 1",
        "storage_class": "TEXT NOT NULL DEFAULT 'unknown'",
    }
    for name, sql in additions.items():
        if name not in columns:
            con.execute(f"ALTER TABLE products ADD COLUMN {name} {sql}")
    con.execute("UPDATE products SET minimum_order=10 WHERE selling_mode='bulk' AND minimum_order<10")
    con.execute("UPDATE products SET minimum_order=500 WHERE selling_mode='factory' AND minimum_order<500")


def migrate_orders(con):
    delivery.migrate(con)
    branches.migrate(con)
    columns = table_columns(con, "orders")
    additions = {
        "buyer_id": "INTEGER DEFAULT 1",
        "variant": "TEXT DEFAULT ''",
        "address": "TEXT DEFAULT ''",
        "payment_method": "TEXT DEFAULT 'E-Wallet'",
        "payment_reference": "TEXT DEFAULT ''",
        "payment_url": "TEXT DEFAULT ''",
        "payment_proof_url": "TEXT DEFAULT ''",
        "payment_review_note": "TEXT DEFAULT ''",
        "payment_reviewed_at": "INTEGER DEFAULT 0",
        "escrow_status": "TEXT DEFAULT 'holding'",
        "status_updated_at": "INTEGER DEFAULT 0",
        "delivered_at": "INTEGER DEFAULT 0",
        "completed_at": "INTEGER DEFAULT 0",
        "return_deadline_at": "INTEGER DEFAULT 0",
        "escrow_release_at": "INTEGER DEFAULT 0",
        "tracking_no": "TEXT DEFAULT ''",
        "awb_label": "TEXT DEFAULT ''",
        "delivery_data": "TEXT DEFAULT ''",
        "logistics_admin_fee": "REAL DEFAULT 0",
        "order_type": "TEXT NOT NULL DEFAULT 'retail'",
        "agreed_commission_rate": "REAL DEFAULT NULL",
    }
    for name, sql in additions.items():
        if name not in columns:
            con.execute(f"ALTER TABLE orders ADD COLUMN {name} {sql}")
    if 'order_type' not in columns:
        con.execute("UPDATE orders SET order_type='bulk', agreed_commission_rate=5 WHERE payment_method='Bank Transfer'")


def migrate_payments(con):
    if USE_POSTGRES:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS payments (
              id SERIAL PRIMARY KEY,
              order_id INTEGER NOT NULL,
              provider TEXT NOT NULL,
              bill_code TEXT DEFAULT '',
              amount DOUBLE PRECISION NOT NULL,
              status TEXT NOT NULL DEFAULT 'pending',
              checkout_url TEXT DEFAULT '',
              raw_response TEXT DEFAULT '',
              created_at INTEGER NOT NULL,
              updated_at INTEGER NOT NULL
            )
            """
        )
    else:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS payments (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              order_id INTEGER NOT NULL,
              provider TEXT NOT NULL,
              bill_code TEXT DEFAULT '',
              amount REAL NOT NULL,
              status TEXT NOT NULL DEFAULT 'pending',
              checkout_url TEXT DEFAULT '',
              raw_response TEXT DEFAULT '',
              created_at INTEGER NOT NULL,
              updated_at INTEGER NOT NULL
            )
            """
        )


def migrate_wallet(con):
    columns = table_columns(con, "wallet")
    additions = {
        "order_id": "INTEGER DEFAULT 0",
        "gross_amount": "REAL DEFAULT 0",
        "commission_rate": "REAL DEFAULT 0",
        "commission_amount": "REAL DEFAULT 0",
        "seller_earning": "REAL DEFAULT 0",
        "status": "TEXT DEFAULT 'pending'",
        "reviewed_at": "INTEGER DEFAULT 0",
        "payout_proof_url": "TEXT DEFAULT ''",
        "payout_reference": "TEXT DEFAULT ''",
        "payout_paid_at": "INTEGER DEFAULT 0",
    }
    for name, sql in additions.items():
        if name not in columns:
            con.execute(f"ALTER TABLE wallet ADD COLUMN {name} {sql}")


def migrate_email_otps(con):
    if USE_POSTGRES:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS email_otps (
              id SERIAL PRIMARY KEY,
              email TEXT NOT NULL,
              code_hash TEXT NOT NULL,
              purpose TEXT NOT NULL DEFAULT 'buyer_signup',
              verified INTEGER DEFAULT 0,
              attempts INTEGER DEFAULT 0,
              expires_at INTEGER NOT NULL,
              created_at INTEGER NOT NULL
            )
            """
        )
    else:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS email_otps (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              email TEXT NOT NULL,
              code_hash TEXT NOT NULL,
              purpose TEXT NOT NULL DEFAULT 'buyer_signup',
              verified INTEGER DEFAULT 0,
              attempts INTEGER DEFAULT 0,
              expires_at INTEGER NOT NULL,
              created_at INTEGER NOT NULL
            )
            """
            )


def migrate_notifications(con):
    if USE_POSTGRES:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS notifications (
              id SERIAL PRIMARY KEY,
              role TEXT NOT NULL,
              user_id INTEGER DEFAULT 0,
              title TEXT NOT NULL,
              body TEXT NOT NULL,
              type TEXT DEFAULT 'info',
              target_url TEXT DEFAULT '',
              read_at INTEGER DEFAULT 0,
              created_at INTEGER NOT NULL
            )
            """
        )
    else:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS notifications (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              role TEXT NOT NULL,
              user_id INTEGER DEFAULT 0,
              title TEXT NOT NULL,
              body TEXT NOT NULL,
              type TEXT DEFAULT 'info',
              target_url TEXT DEFAULT '',
              read_at INTEGER DEFAULT 0,
              created_at INTEGER NOT NULL
            )
            """
        )


def migrate_support_tickets(con):
    if USE_POSTGRES:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS support_tickets (
              id SERIAL PRIMARY KEY,
              user_id INTEGER DEFAULT 0,
              role TEXT NOT NULL DEFAULT 'buyer',
              name TEXT NOT NULL,
              email TEXT DEFAULT '',
              category TEXT NOT NULL DEFAULT 'General',
              subject TEXT NOT NULL,
              message TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'open',
              priority TEXT NOT NULL DEFAULT 'normal',
              admin_response TEXT DEFAULT '',
              updated_at INTEGER DEFAULT 0,
              created_at INTEGER NOT NULL
            )
            """
        )
    else:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS support_tickets (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              user_id INTEGER DEFAULT 0,
              role TEXT NOT NULL DEFAULT 'buyer',
              name TEXT NOT NULL,
              email TEXT DEFAULT '',
              category TEXT NOT NULL DEFAULT 'General',
              subject TEXT NOT NULL,
              message TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'open',
              priority TEXT NOT NULL DEFAULT 'normal',
              admin_response TEXT DEFAULT '',
              updated_at INTEGER DEFAULT 0,
              created_at INTEGER NOT NULL
            )
            """
        )


def migrate_reviews(con):
    if 'buyer_id' not in table_columns(con, 'reviews'):
        con.execute('ALTER TABLE reviews ADD COLUMN buyer_id INTEGER DEFAULT 0')
    columns = table_columns(con, "reviews")
    if "seller_id" not in columns:
        con.execute("ALTER TABLE reviews ADD COLUMN seller_id INTEGER DEFAULT 1")


def migrate_returns(con):
    columns = table_columns(con, "returns")
    if "buyer_id" not in columns:
        con.execute("ALTER TABLE returns ADD COLUMN buyer_id INTEGER DEFAULT 1")
    if "dispute_status" not in columns:
        con.execute("ALTER TABLE returns ADD COLUMN dispute_status TEXT DEFAULT 'open'")


def migrate_users(con):
    columns = table_columns(con, "users")
    additions = {
        "shop_owner_id": "INTEGER NOT NULL DEFAULT 0",
        "shop_logo_url": "TEXT NOT NULL DEFAULT ''",
        "shop_banner_url": "TEXT NOT NULL DEFAULT ''",
        "shop_description": "TEXT NOT NULL DEFAULT ''",
        "delivery_location": "TEXT DEFAULT ''",
        "shop_open": "INTEGER DEFAULT 1",
        "shop_category": "TEXT DEFAULT ''",
        "store_type": "TEXT NOT NULL DEFAULT ''",
        "status": "TEXT DEFAULT 'active'",
        "seller_status": "TEXT DEFAULT 'pending'",
        "identity_type": "TEXT DEFAULT ''",
        "identity_number": "TEXT DEFAULT ''",
        "business_type": "TEXT DEFAULT ''",
        "ssm_number": "TEXT DEFAULT ''",
        "ssm_document_url": "TEXT DEFAULT ''",
        "business_verification_status": "TEXT DEFAULT 'not_submitted'",
        "business_verification_submitted_at": "INTEGER DEFAULT 0",
        "bank_name": "TEXT DEFAULT ''",
        "bank_account_name": "TEXT DEFAULT ''",
        "bank_account_number": "TEXT DEFAULT ''",
    }
    for name, sql in additions.items():
        if name not in columns:
            con.execute(f"ALTER TABLE users ADD COLUMN {name} {sql}")
    con.execute('CREATE INDEX IF NOT EXISTS users_shop_owner ON users(shop_owner_id)')


def migrate_passwords(con):
    rows = con.execute("SELECT id, password FROM users")
    for row in rows:
        password = row["password"]
        if password and not password.startswith("pbkdf2_sha256$"):
            con.execute("UPDATE users SET password = ? WHERE id = ?", (hash_password(password), row["id"]))


def seed(con):
    if USE_POSTGRES:
        return
    if con.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"] == 0:
        con.executemany(
            """
            INSERT INTO users (role, name, phone, email, password, address, shop_name, status, seller_status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                ("buyer", "Aina Buyer", "0123456789", "buyer@pasarmalam.my", hash_password("demo123"), "Kuala Lumpur", "", "active", "not_applicable", now()),
                ("seller", "PM Seller", "01122223333", "seller@pasarmalam.my", hash_password("demo123"), "Petaling Jaya", "PasarMalam Seller", "active", "approved", now()),
                ("admin", "PM Admin", "0100000000", "admin@pasarmalam.my", hash_password("admin123"), "HQ", "", "active", "not_applicable", now()),
            ],
        )
    if con.execute("SELECT COUNT(*) AS c FROM products").fetchone()["c"] == 0:
        rows = [
            ("Used iPhone 12 128GB", "Mobile Malam", "Phones", 899, 3, "Used", "Negotiable", "Verified used phone", "7-day shop warranty", '["128GB","Black","Used A grade"]', "Lalamove Regular", 0.4),
            ("USB-C fast charger 30W", "Gerai Gadget", "Chargers", 29.9, 20, "New", "Negotiable", "Fast charging adapter", "7-day shop warranty", '["30W","White","Type-C"]', "Lalamove Regular", 0.2),
            ("Bluetooth speaker mini", "Tech Lane", "Electronics", 45, 16, "New", "Fixed", "Portable speaker", "14-day warranty", '["Black","Blue"]', "Lalamove Regular", 0.6),
            ("Used Myvi headlamp", "Auto Parts Corner", "Car Parts", 120, 2, "Used", "Negotiable", "Left side headlamp", "No warranty for used part", '["Left side","Used"]', "Lalamove Regular", 2.8),
            ("Running shoes size 42", "Lorong Bundle", "Shoes", 55, 6, "Used", "Negotiable", "Clean used shoes", "As-is", '["Size 42","Used"]', "Lalamove Regular", 0.8),
            ("Cotton baju kurung set", "Cantik Craft", "Clothes", 38, 18, "New", "Fixed", "Local clothing", "Exchange size in 7 days", '["S","M","L"]', "Lalamove Regular", 0.5),
            ("Satay ayam set", "Abang Din Satay", "Food", 12.9, 48, "New", "Fixed", "Fresh pasar malam food", "Fresh item, no return", '["10 sticks","20 sticks"]', "In-Store Pickup", 0.3),
            ("Air balang mango float", "Balang Boss", "Drinks", 6.5, 35, "New", "Fixed", "Cold drink", "Fresh item, no return", '["Small","Large"]', "In-Store Pickup", 0.7),
        ]
        con.executemany(
            """
            INSERT INTO products
            (seller_id, name, shop, category, price, stock, condition, price_mode, description, warranty, variants, images, image_url, rating, sold, shipping_type, weight_kg, created_at)
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '[]', '', 4.8, 0, ?, ?, ?)
            """,
            [(*row, now()) for row in rows],
        )
    extra_products = [
        ("Cordless drill set", "Hardware Lane", "Hardware", 159, 8, "New", "Fixed", "Home repair drill kit with bits", "30-day shop warranty", '["12V","Tool kit"]', "Lalamove Regular", 2.2),
        ("A4 notebook bundle", "Stationery Corner", "Stationery", 12.5, 40, "New", "Fixed", "Exercise books and pens bundle", "No warranty", '["5 books","Blue pen"]', "Lalamove Regular", 0.9),
        ("Kids building blocks", "Toy Night", "Toys", 28, 15, "New", "Negotiable", "Creative toy set for kids", "7-day shop warranty", '["Small set","Large set"]', "Lalamove Regular", 0.8),
        ("Nasi lemak ayam", "Malam Meals", "Meals", 9.9, 30, "New", "Fixed", "Fresh cooked meal for pickup", "Fresh item, no return", '["Normal","Extra sambal"]', "In-Store Pickup", 0.4),
        ("Char kuey teow special", "Street Wok", "Street Food", 11.5, 25, "New", "Fixed", "Hot street food cooked fresh", "Fresh item, no return", '["Regular","Spicy"]', "In-Store Pickup", 0.5),
    ]
    for row in extra_products:
        if con.execute("SELECT COUNT(*) AS c FROM products WHERE name = ?", (row[0],)).fetchone()["c"] == 0:
            con.execute(
                """
                INSERT INTO products
                (seller_id, name, shop, category, price, stock, condition, price_mode, description, warranty, variants, images, image_url, rating, sold, shipping_type, weight_kg, created_at)
                VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '[]', '', 4.8, 0, ?, ?, ?)
                """,
                (*row, now()),
            )
    if con.execute("SELECT COUNT(*) AS c FROM campaigns").fetchone()["c"] == 0:
        con.executemany(
            "INSERT INTO campaigns (seller_id, name, type, value, status, created_at) VALUES (1, ?, ?, ?, 'active', ?)",
            [("Flash Sale Slot", "flash_sale", "10% off", now()), ("Seller Voucher RM5", "voucher", "RM5 above RM50", now()), ("Free Shipping Campaign", "shipping", "RM0 pickup", now())],
        )
    if con.execute("SELECT COUNT(*) AS c FROM wallet").fetchone()["c"] == 0:
        con.executemany(
            "INSERT INTO wallet (seller_id, type, amount, note, created_at) VALUES (1, ?, ?, ?, ?)",
            [("settlement", 2842, "Completed orders", now()), ("fee", -142.1, "Platform fee estimate", now()), ("refund", -55, "Return refund reserve", now())],
        )
    if con.execute("SELECT COUNT(*) AS c FROM reviews").fetchone()["c"] == 0:
        con.executemany(
            "INSERT INTO reviews (product_id, seller_id, buyer_name, rating, title, body, seller_reply, created_at) VALUES (?, 1, ?, ?, ?, ?, ?, ?)",
            [(1, "Aina", 5, "Fast reply", "Item condition matched the listing.", "Thank you.", now()), (2, "Jason", 4, "Good charger", "Works well and fair price.", "", now())],
        )


def ensure_admin(con):
    # Preserve existing admin identities, including a changed login email.
    if con.execute("SELECT id FROM users WHERE role = 'admin' LIMIT 1").fetchone():
        return
    row = con.execute("SELECT id FROM users WHERE email = ?", ("admin@pasarmalam.my",)).fetchone()
    if row:
        con.execute("UPDATE users SET role = 'admin', status = 'active', seller_status = 'not_applicable' WHERE email = ?", ("admin@pasarmalam.my",))
        return
    con.execute(
        "INSERT INTO users (role, name, phone, email, password, address, shop_name, status, seller_status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        ("admin", "PM Admin", "0100000000", "admin@pasarmalam.my", hash_password("admin123"), "HQ", "", "active", "not_applicable", now()),
    )


def sync_demo_seller_ownership(con):
    seller = con.execute("SELECT id FROM users WHERE email = ? AND role = 'seller'", ("seller@pasarmalam.my",)).fetchone()
    if not seller:
        return
    seller_id = int(seller["id"])
    if seller_id == 1:
        return
    con.execute("UPDATE products SET seller_id = ? WHERE seller_id = 1", (seller_id,))
    con.execute("UPDATE campaigns SET seller_id = ? WHERE seller_id = 1", (seller_id,))
    con.execute("UPDATE wallet SET seller_id = ? WHERE seller_id = 1", (seller_id,))
    con.execute("UPDATE reviews SET seller_id = ? WHERE seller_id = 1", (seller_id,))


def ensure_admin_settings(con):
    defaults = {
        "commission_rate": "5",
        "escrow_release": "completed",
        "return_window_days": "7",
        "free_shipping_budget": "500",
        "late_shipment_threshold_days": "2",
        "payment_bank_name": "Affin Bank",
        "payment_account_name": "TANITOOLUWA Ventures",
        "payment_account_number": "101-770000-653",
        "payment_support_phone": "+60 11-6418 9641",
        "payment_duitnow_note": "DuitNow QR will be added when ready.",
        "payment_tng_note": "TNG / eWallet details will be added when ready.",
    }
    for key, value in defaults.items():
        row = con.execute("SELECT key FROM admin_settings WHERE key = ?", (key,)).fetchone()
        if not row:
            con.execute("INSERT INTO admin_settings (key, value, updated_at) VALUES (?, ?, ?)", (key, value, now()))


def read_json(handler):
    length = int(handler.headers.get("Content-Length", "0") or "0")
    if length > 2_000_000:
        raise ValueError("Request body too large")
    if length == 0:
        return {}
    raw = handler.rfile.read(length).decode("utf-8")
    content_type = handler.headers.get("Content-Type", "")
    if "application/x-www-form-urlencoded" in content_type:
        return {key: values[0] if values else "" for key, values in urllib.parse.parse_qs(raw).items()}
    if not raw.strip():
        return {}
    return json.loads(raw)


def compact_product_context(limit=24):
    try:
        with connect() as con:
            rows = [
                row_to_dict(row)
                for row in con.execute(
                    "SELECT name, category, price, stock, condition, price_mode, shop, shipping_type, rating FROM products ORDER BY id DESC LIMIT ?",
                    (limit,),
                )
            ]
    except Exception:
        rows = []
    if not rows:
        return "No live product context is available."
    return "\n".join(
        f"- {r.get('name')} | {r.get('category')} | RM{as_float(r.get('price')):.2f} | stock {r.get('stock')} | {r.get('condition')} | {r.get('price_mode')} | {r.get('shipping_type')} | {r.get('shop')}"
        for r in rows
    )


def local_ai_fallback(mode, prompt):
    text = str(prompt or "").strip()
    if mode == "seller":
        return {
            "answer": (
                "AI setup is waiting for the server API key, but here is a seller-ready draft:\n\n"
                f"Title: {text[:70] or 'Quality marketplace item'}\n"
                "Description: Describe the item condition, size/model, what is included, pickup or Lalamove option, and return rule. "
                "Add clear photos, weight, stock count, warranty notes and whether the price is fixed or negotiable.\n"
                "Pricing tip: Compare similar items nearby and avoid overpricing so buyers close to your location can buy faster."
            ),
            "source": "local_fallback",
        }
    return {
        "answer": (
            "AI setup is waiting for the server API key, but here is a buyer guide:\n\n"
            "Search by item name, category and location. Check seller rating, item condition, stock, return rule and shipping option. "
            "Use Lalamove Instant for urgent orders, Lalamove Regular for normal delivery, and chat with the seller before paying when details are unclear."
        ),
        "source": "local_fallback",
    }


def call_openai_ai(mode, prompt):
    if not OPENAI_API_KEY:
        return local_ai_fallback(mode, prompt)
    role = "seller listing assistant" if mode == "seller" else "buyer shopping assistant"
    system = (
        "You are PasarMalam AI, a practical Malaysia marketplace assistant. "
        "Keep answers concise, safe, policy-compliant and commerce-focused. "
        "Do not promise unavailable payment, refund, delivery or warranty terms. "
        "Recommend fair prices and nearby transactions where useful."
    )
    user = (
        f"Mode: {role}\n"
        f"User request: {str(prompt or '').strip()}\n\n"
        f"Current marketplace context:\n{compact_product_context()}\n\n"
        "Answer in simple English unless the user asks for Malay. "
        "For sellers, include title, description, category, pricing, photos, condition and shipping tips when relevant. "
        "For buyers, suggest relevant categories, what to check, and next action."
    )
    payload = {"model": OPENAI_MODEL, "input": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    req = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {OPENAI_API_KEY}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            data = json.loads(res.read().decode("utf-8"))
        answer = data.get("output_text", "")
        if not answer:
            chunks = []
            for item in data.get("output", []):
                for content in item.get("content", []):
                    if content.get("type") in ("output_text", "text"):
                        chunks.append(content.get("text", ""))
            answer = "\n".join(chunks).strip()
        return {"answer": answer or local_ai_fallback(mode, prompt)["answer"], "source": "openai"}
    except Exception as exc:
        fallback = local_ai_fallback(mode, prompt)
        fallback["warning"] = f"AI provider unavailable: {exc}"
        return fallback


def send_json(handler, status, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    if getattr(handler, 'path', '').startswith(('/api/auth/', '/api/admin/mfa/')):
        handler.send_header('Cache-Control', 'no-store')
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
    handler.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-PM-Token")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    if status != 204:
        handler.wfile.write(body)


def send_html(handler, status, html):
    body = html.encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "text/html; charset=utf-8")
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def backend_homepage():
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>PasarMalam API</title>
  <style>
    :root{{--brand:#0f9f8f;--purple:#4f46e5;--pink:#e43f8f;--bg:#f5f7fb;--text:#18212f;--muted:#667085;--line:#e5e7eb}}
    *{{box-sizing:border-box}}
    body{{margin:0;font-family:Arial,sans-serif;background:var(--bg);color:var(--text)}}
    header{{background:linear-gradient(135deg,var(--brand),var(--purple));color:#fff;padding:28px 18px}}
    main,nav{{max-width:980px;margin:auto}}
    .brand{{display:flex;gap:12px;align-items:center}}
    .logo{{width:58px;height:58px;border-radius:14px;background:conic-gradient(from 160deg,var(--brand),var(--purple),var(--pink),var(--brand));display:grid;place-items:center;font-weight:900;box-shadow:inset 0 0 0 3px #ffffffcc}}
    h1{{margin:0;font-size:32px}} p{{line-height:1.55}}
    .status{{display:inline-flex;gap:8px;align-items:center;background:#ffffff20;border:1px solid #ffffff55;border-radius:999px;padding:8px 12px;margin-top:14px;font-weight:700}}
    .dot{{width:10px;height:10px;border-radius:50%;background:#38d98a}}
    section{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:18px;margin:18px}}
    .grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}
    a.card{{display:block;text-decoration:none;color:var(--text);border:1px solid var(--line);border-radius:8px;padding:14px;background:#fff}}
    a.card:hover{{border-color:var(--brand)}}
    .muted{{color:var(--muted)}} code{{background:#eef2ff;padding:2px 6px;border-radius:6px}}
    @media(max-width:760px){{.grid{{grid-template-columns:1fr}} h1{{font-size:26px}}}}
  </style>
</head>
<body>
  <header>
    <nav>
      <div class="brand"><div class="logo">PM</div><div><h1>PasarMalam API</h1><div>Backend service for buyer, seller and admin apps</div></div></div>
      <div class="status"><span class="dot"></span> Online</div>
    </nav>
  </header>
  <main>
    <section>
      <h2>Service Status</h2>
      <p>This Render service powers PasarMalam products, users, orders, payments, returns, wallet settlement, notifications and admin operations.</p>
      <p class="muted">Base URL: <code>{PUBLIC_BASE_URL}</code></p>
    </section>
    <section>
      <h2>API Checks</h2>
      <div class="grid">
        <a class="card" href="/api/health"><b>Health</b><p class="muted">Backend service check</p></a>
        <a class="card" href="/api/products"><b>Products</b><p class="muted">Live marketplace products</p></a>
        <a class="card" href="/api/public/settings"><b>Public Settings</b><p class="muted">Payment/support settings</p></a>
      </div>
    </section>
    <section>
      <h2>Connected Apps</h2>
      <div class="grid">
        <a class="card" href="https://www.pasarmalamapp.com"><b>Landing</b><p class="muted">Main public website</p></a>
        <a class="card" href="{BUYER_APP_URL}"><b>Buyer App</b><p class="muted">Shopping, checkout and returns</p></a>
        <a class="card" href="{ADMIN_APP_URL}"><b>Admin App</b><p class="muted">Operations and settlement</p></a>
      </div>
    </section>
  </main>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def current_user(self):
        auth = self.headers.get("Authorization", "")
        token = self.headers.get("X-PM-Token", "")
        if auth.lower().startswith("bearer "):
            token = auth.split(" ", 1)[1].strip()
        try:
            payload = parse_token(token)
        except (ValueError, TypeError, KeyError):
            return None
        if not payload:
            return None
        with connect() as con:
            row = con.execute("SELECT * FROM users WHERE id=?", (payload["id"],)).fetchone()
            owner_id = int(payload.get('account_id') or payload['id'])
            owner = con.execute('SELECT * FROM users WHERE id=?', (owner_id,)).fetchone()
            if not row or not owner or owner['shop_owner_id'] or owner['status'] != 'active':
                return None
            if int(row['shop_owner_id'] or row['id']) != owner_id:
                return None
            if row['shop_owner_id'] and (payload.get('role') != 'seller' or owner['role'] != 'seller' or owner['seller_status'] != 'approved'):
                return None
            if row and row['role'] in ('buyer', 'seller'):
                version = hmac.new(AUTH_SECRET.encode(), owner['password'].encode(), hashlib.sha256).hexdigest()
                reset = con.execute("SELECT id FROM email_otps WHERE email=? AND purpose='buyer_password_reset' AND verified=1 LIMIT 1", (owner['email'].lower(),)).fetchone()
                if (payload.get('password_version') and not hmac.compare_digest(payload['password_version'], version)) or (reset and not payload.get('password_version')):
                    return None
        if not row or row["status"] != "active":
            return None
        if row['role'] == 'admin':
            required = admin_mfa.version(connect, row['id'])
            if required and (not payload.get('admin_mfa_version') or not hmac.compare_digest(required, payload['admin_mfa_version'])):
                return None
            expected = admin_mfa.password_version(row['password'], AUTH_SECRET)
            if payload.get('password_version') and not hmac.compare_digest(expected, payload['password_version']):
                return None
            if required and not payload.get('password_version'):
                return None
        user = row_to_dict(row)
        user['email'] = owner['email']
        user['account_id'] = owner_id
        if user['role'] == 'admin':
            user['_admin_mfa_version'] = payload.get('admin_mfa_version', '')
        # A seller retains shopping access; the signed session selects its mode.
        mode = payload.get('role', user['role'])
        if mode == 'buyer' and user['role'] in ('buyer', 'seller'):
            user['role'] = 'buyer'
        elif mode != user['role']:
            return None
        if user["role"] == "seller" and user["seller_status"] != "approved":
            return None
        user.pop("password", None)
        return user

    def require_user(self, role=None):
        user = self.current_user()
        if not user:
            raise PermissionError("Login required")
        if role and user["role"] != role:
            raise PermissionError(f"{role} access required")
        return user

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def log_request(self, code='-', size='-'):
        # OAuth query parameters may contain authorization codes; never log them.
        if urlparse(self.path).path.startswith('/api/integrations/easyparcel/'):
            self.log_message('%s %s %s', 'EasyParcel callback', str(code), str(size))
        else:
            super().log_request(code, size)

    def easyparcel_callback(self):
        query = parse_qs(urlparse(self.path).query, keep_blank_values=True)
        if not query:
            return self.easyparcel_page('Start the connection from Admin Settings. No account is connected by visiting this page.')
        try:
            easyparcel.finish(connect, query, self.headers.get('Cookie', ''))
        except easyparcel.ConnectionError as exc:
            return self.easyparcel_page(str(exc), 400)
        except Exception:
            return self.easyparcel_page('Connection could not be saved. Start again from Admin Settings.', 503)
        self.easyparcel_page('EasyParcel authorized. Demo/live account selection is not yet verified. Booking remains disabled.')

    def easyparcel_authorize(self):
        try:
            tickets = parse_qs(urlparse(self.path).query).get('ticket', [])
            if len(tickets) != 1:
                raise ValueError()
            url, browser = easyparcel.launch(connect, tickets[0])
        except Exception:
            return self.easyparcel_page('Connection link expired or unavailable. Start again from Admin Settings.', 400)
        self.send_response(303)
        self.send_header('Location', url)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Set-Cookie', easyparcel.COOKIE + '=' + browser + '; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=600')
        self.end_headers()

    def easyparcel_admin(self, start=False):
        admin = self.require_user('admin')
        try:
            data = {'authorization_url': easyparcel.start(connect, admin['id'])} if start else easyparcel.status(connect)
        except easyparcel.ConnectionError as exc:
            return send_json(self, 503, {'error': str(exc)})
        send_json(self, 200, data)

    def easyparcel_page(self, message, status=200):
        body = ('<!doctype html><html lang="en"><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width,initial-scale=1">'
                '<title>PasarMalam EasyParcel</title><h1>EasyParcel connection</h1><p>'
                + escape(message) + '</p><p>No shipment was booked.</p>'
                '<p>Return to Admin Settings to check connection status.</p></html>').encode()
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header('Set-Cookie', easyparcel.COOKIE + '=; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=0')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        send_json(self, 204, {})

    def do_GET(self):
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        try:
            routes = {
                "/": lambda: send_html(self, 200, backend_homepage()),
                "/api/health": lambda: send_json(self, 200, {"ok": True, "service": "PasarMalam API", "features": "marketplace", "version": "admin-ops-2026-06-05"}),
                "/api/profile": self.get_buyer_profile,
                "/api/account/deletion": self.account_deletion_status,
                "/api/admin/account-deletions": self.admin_account_deletions,
                "/api/admin/mfa/status": self.admin_mfa_status,
                "/api/integrations/easyparcel/callback": self.easyparcel_callback,
                "/api/integrations/easyparcel/authorize": self.easyparcel_authorize,
                "/api/admin/easyparcel/status": self.easyparcel_admin,
                "/api/seller/onboarding": self.seller_onboarding,
                "/api/products": lambda: self.get_products(query),
                "/api/seller/availability": self.seller_availability,
                "/api/seller/category": self.seller_category,
                "/api/seller/profile": self.seller_profile,
                "/api/seller/branches": self.seller_branches,
                "/api/seller/shops": self.seller_shops,
                "/api/seller/branding": self.seller_branding,
                "/api/storefront": lambda: self.storefront(query),
                "/api/product/branches": lambda: self.product_branches(query),
                "/api/messages": lambda: self.list_table("messages", "messages"),
                "/api/reviews": lambda: self.list_table("reviews", "reviews"),
                "/api/orders": self.get_orders,
                "/api/cart": lambda: self.get_cart(query),
                "/api/wishlist": self.get_wishlist,
                "/api/notifications": self.get_notifications,
                "/api/support/tickets": self.get_support_tickets,
                "/api/returns": self.get_returns,
                "/api/campaigns": lambda: self.list_table("campaigns", "campaigns"),
                "/api/wallet": self.get_wallet,
                "/api/metrics": self.get_metrics,
                "/api/logistics/rates": self.get_logistics_rates,
                "/api/delivery/pickup": self.delivery_pickup,
                "/api/delivery/services": self.delivery_services,
                "/api/maps/config": self.maps_config,
                "/api/public/settings": self.public_settings,
                "/api/payments/toyyibpay/status": lambda: self.toyyibpay_status(query),
                "/api/payments/toyyibpay/return": lambda: self.toyyibpay_return(query),
                "/api/payments/billplz/status": lambda: self.billplz_status(query),
                "/api/payments/options": self.payment_options,
                "/api/payments/bank-transfer": lambda: self.bank_transfer_details(query),
                "/api/payments/billplz/return": lambda: self.billplz_return(query),
                "/api/admin/users": self.admin_users,
                "/api/admin/sellers": self.admin_sellers,
                "/api/admin/products": self.admin_products,
                "/api/admin/orders": self.admin_orders,
                "/api/admin/payments": self.admin_payments,
                "/api/admin/returns": self.admin_returns,
                "/api/admin/metrics": self.admin_metrics,
                "/api/admin/analytics": self.admin_analytics,
                "/api/admin/risk": self.admin_risk,
                "/api/admin/tickets": self.admin_tickets,
                "/api/admin/logistics": self.admin_logistics,
                "/api/admin/lalamove/cities": self.admin_lalamove_cities,
                "/api/admin/settings": self.admin_settings,
                "/api/admin/audit": self.admin_audit,
            }
            route = routes.get(parsed.path)
            if route:
                route()
            else:
                send_json(self, 404, {"error": "Not found"})
        except PermissionError as exc:
            send_json(self, 401, {"error": str(exc)})
        except Exception as exc:
            send_json(self, 500, {"error": str(exc)})

    def do_POST(self):
        self.write_route("POST")

    def do_PUT(self):
        self.write_route("PUT")

    def do_DELETE(self):
        self.write_route("DELETE")

    def write_route(self, method):
        parsed = urlparse(self.path)
        try:
            data = read_json(self)
            if parsed.path == "/api/admin/easyparcel/connect" and method == "POST":
                self.easyparcel_admin(start=True)
            elif parsed.path == "/api/account/deletion" and method == "POST":
                self.request_account_deletion(data)
            elif parsed.path == "/api/admin/account-deletions" and method == "POST":
                self.admin_account_deletions(data)
            elif parsed.path == "/api/auth/signup":
                self.signup(data)
            elif parsed.path == "/api/auth/login":
                self.login(data)
            elif parsed.path == "/api/auth/admin-mfa":
                self.verify_admin_mfa(data)
            elif parsed.path == "/api/admin/mfa/setup":
                self.setup_admin_mfa(data)
            elif parsed.path == "/api/admin/mfa/confirm":
                self.confirm_admin_mfa(data)
            elif parsed.path == "/api/auth/switch-role":
                self.switch_role(data)
            elif parsed.path == "/api/seller/onboarding":
                self.seller_onboarding(data)
            elif parsed.path == "/api/otp/email/send":
                self.send_email_otp(data)
            elif parsed.path == "/api/otp/email/verify":
                self.verify_email_otp(data)
            elif parsed.path == "/api/auth/password-reset":
                self.request_buyer_password_reset(data)
            elif parsed.path == "/api/auth/password-reset/confirm":
                self.confirm_buyer_password_reset(data)
            elif parsed.path == "/api/auth/change-password":
                self.change_password(data)
            elif parsed.path == "/api/admin/email-reset-request":
                self.send_admin_reset_email(data)
            elif parsed.path == "/api/admin/reset-password":
                self.reset_admin_password(data)
            elif parsed.path == "/api/profile":
                self.update_profile(data)
            elif parsed.path == "/api/seller/availability" and method == "POST":
                self.seller_availability(data)
            elif parsed.path == "/api/seller/category" and method == "POST":
                self.seller_category(data)
            elif parsed.path == "/api/seller/branches" and method == "POST":
                self.seller_branches(data)
            elif parsed.path == "/api/seller/shops" and method == "POST":
                self.seller_shops(data)
            elif parsed.path == "/api/seller/branding" and method == "POST":
                self.seller_branding(data)
            elif parsed.path == "/api/seller/shops/switch" and method == "POST":
                self.switch_shop(data)
            elif parsed.path == "/api/delivery/pickup" and method == "POST":
                self.delivery_pickup(data)
            elif parsed.path == "/api/delivery/quotation" and method == "POST":
                self.delivery_quotation(data)
            elif parsed.path == "/api/products" and method == "POST":
                self.create_product(data)
            elif parsed.path.startswith("/api/products/"):
                self.product_by_id(method, parsed.path, data)
            elif parsed.path == "/api/cart":
                self.cart_route(method, data)
            elif parsed.path == "/api/wishlist":
                user = self.require_user('buyer')
                product_id = int(data.get('product_id') or 0)
                with connect() as con:
                    if method == 'DELETE':
                        con.execute('DELETE FROM wishlist WHERE buyer_id=? AND product_id=?', (user['id'], product_id))
                    elif method == 'POST':
                        if not con.execute('SELECT id FROM products WHERE id=?', (product_id,)).fetchone():
                            raise ValueError('Product not found')
                        if not con.execute('SELECT id FROM wishlist WHERE buyer_id=? AND product_id=?', (user['id'], product_id)).fetchone():
                            con.execute('INSERT INTO wishlist (buyer_id, product_id, created_at) VALUES (?, ?, ?)', (user['id'], product_id, now()))
                    else:
                        raise ValueError('Unsupported wishlist action')
                send_json(self, 200, {'ok': True})
            elif parsed.path == "/api/messages/block":
                user = self.require_user()
                with connect() as con:
                    chat.block(con, user, data)
                send_json(self, 200, {"ok": True})
            elif parsed.path == "/api/messages/report":
                user = self.require_user()
                with connect() as con:
                    report = chat.report_data(con, user, data)
                self.create_support_ticket(report)
            elif parsed.path == "/api/messages/read":
                user = self.require_user()
                with connect() as con:
                    chat.read(con, user, data, now())
                send_json(self, 200, {"ok": True})
            elif parsed.path == "/api/messages":
                self.create_message(data)
            elif parsed.path == "/api/reviews":
                self.create_review(data)
            elif parsed.path == "/api/reviews/reply":
                self.reply_review(data)
            elif parsed.path == "/api/checkout":
                self.checkout(data)
            elif parsed.path == "/api/payments/bank-transfer/notify":
                self.bank_transfer_notify(data)
            elif parsed.path == "/api/payments/toyyibpay/create":
                self.create_toyyibpay_payment(data)
            elif parsed.path == "/api/payments/toyyibpay/callback":
                self.toyyibpay_callback(data)
            elif parsed.path == "/api/payments/billplz/create":
                self.create_billplz_payment(data)
            elif parsed.path == "/api/payments/billplz/callback":
                self.billplz_callback(data)
            elif parsed.path == "/api/orders/status":
                self.update_order_status(data)
            elif parsed.path == "/api/returns":
                user = self.current_user()
                self.create_return(data, user)
            elif parsed.path == "/api/returns/respond":
                self.seller_respond_return(data)
            elif parsed.path == "/api/notifications/read":
                self.mark_notifications_read(data)
            elif parsed.path == "/api/support/tickets":
                self.create_support_ticket(data)
            elif parsed.path == "/api/seller/ai/listing":
                self.seller_ai_listing(data)
            elif parsed.path == "/api/ai/assistant":
                mode = str(data.get("mode", "buyer")).lower()
                if mode not in ("buyer", "seller"):
                    mode = "buyer"
                prompt = str(data.get("prompt", "")).strip()
                if not prompt:
                    raise ValueError("Prompt is required")
                send_json(self, 200, {"ok": True, **call_openai_ai(mode, prompt)})
            elif parsed.path == "/api/campaigns":
                self.create_campaign(data)
            elif parsed.path == "/api/logistics/awb":
                self.awb(data)
            elif parsed.path == "/api/admin/lalamove/quotation" and method == "POST":
                self.admin_lalamove_quotation(data)
            elif parsed.path == "/api/admin/user-status":
                self.admin_update_user_status(data)
            elif parsed.path == "/api/admin/user-delete":
                self.admin_delete_user(data)
            elif parsed.path == "/api/admin/business-verification":
                self.admin_update_business_verification(data)
            elif parsed.path == "/api/admin/product-status":
                self.admin_update_product_status(data)
            elif parsed.path == "/api/admin/payment-status":
                self.admin_update_payment_status(data)
            elif parsed.path == "/api/admin/payment-cancel":
                self.admin_cancel_pending_payment(data)
            elif parsed.path == "/api/admin/payout-status":
                self.admin_update_payout_status(data)
            elif parsed.path == "/api/admin/return-status":
                self.admin_update_return_status(data)
            elif parsed.path == "/api/admin/support-status":
                self.admin_update_support_ticket(data)
            elif parsed.path == "/api/admin/settings":
                self.admin_update_settings(data)
            else:
                send_json(self, 404, {"error": "Not found"})
        except PermissionError as exc:
            send_json(self, 401, {"error": str(exc)})
        except Exception as exc:
            send_json(self, 400, {"error": str(exc)})

    def seller_ai_listing(self, data):
        user = self.require_user("seller")
        action = data.get("action")
        if action not in ("draft", "research"):
            raise ValueError("Unknown AI action")
        seller_ai.throttle((user["id"], action))
        result = (seller_ai.draft(data, OPENAI_API_KEY, OPENAI_MODEL) if action == "draft"
                  else seller_ai.research(data, OPENAI_API_KEY))
        send_json(self, 200, {"ok": True, **result})

    def list_table(self, table, key):
        user = self.current_user()
        where, params = "", []
        if table == "messages":
            user = self.require_user()
            with connect() as con:
                rows = chat.listing(con, user)
            send_json(self, 200, {key: rows})
            return
        elif table in ("reviews", "campaigns") and user and user["role"] == "seller":
            where, params = " WHERE seller_id=?", [user["id"]]
        with connect() as con:
            rows = [row_to_dict(row) for row in con.execute(f"SELECT * FROM {table}{where} ORDER BY created_at DESC, id DESC", params)]
        send_json(self, 200, {key: rows})

    def admin_lalamove_cities(self):
        self.require_user("admin")
        try:
            client = LalamoveClient()
            send_json(self, 200, {"environment": client.mode, "cities": client.cities(),
                                  "booking_enabled": False, "pooling_enabled": False})
        except LalamoveError as exc:
            send_json(self, 503, {"error": str(exc)})

    def delivery_pickup(self, data=None):
        user = self.require_user("seller")
        with connect() as con:
            point = delivery.pickup(con, user["id"]) if data is None else delivery.save_pickup(con, user["id"], data)
        send_json(self, 200, {"pickup": point})

    def storefront(self, query):
        seller_id = int(query.get('seller_id', ['0'])[0])
        with connect() as con:
            shop = shop_branding.read(con, seller_id)
        send_json(self, 200, {'shop': shop})


    def seller_branding(self, data=None):
        user = self.require_user('seller')
        with connect() as con:
            shop = (shop_branding.read(con, user['id'], public=False) if data is None
                    else shop_branding.save(con, user['id'], data))
        send_json(self, 200, {'shop': shop})


    def seller_shops(self, data=None):
        user = self.require_user('seller')
        owner_id = seller_shops.account_id(user)
        with connect() as con:
            created = seller_shops.create(con, owner_id, data, SHOP_CATEGORIES, USE_POSTGRES) if data is not None else None
            shops = seller_shops.listing(con, owner_id)
        send_json(self, 200, {'shops': shops, 'limit': seller_shops.LIMIT,
                             'active_shop_id': user['id'], 'created_shop_id': created['id'] if created else None,
                             'categories': SHOP_CATEGORIES})

    def switch_shop(self, data):
        user = self.require_user('seller')
        try:
            ident = int(data.get('shop_id'))
        except (ValueError, TypeError):
            raise ValueError('Choose a shop') from None
        with connect() as con:
            row = seller_shops.select(con, seller_shops.account_id(user), ident)
        row.pop('password', None)
        row['email'] = user['email']
        row['account_id'] = seller_shops.account_id(user)
        send_json(self, 200, {'user': row, 'token': make_token(row)})

    def seller_branches(self, data=None):
        user = self.require_user('seller')
        with connect() as con:
            ident = branches.save(con, user['id'], data, USE_POSTGRES) if data is not None else None
            rows = branches.listing(con, user['id'])
        send_json(self, 200, {'branches': rows, 'saved_id': ident})

    def product_branches(self, query):
        product_id = int(query.get('product_id', ['0'])[0])
        with connect() as con:
            product = con.execute('SELECT * FROM products WHERE id=?', (product_id,)).fetchone()
            if not product:
                raise ValueError('Product not found')
            rows = branches.offers(con, product)
        send_json(self, 200, {'branches': rows})

    def delivery_services(self):
        self.require_user()
        try:
            send_json(self, 200, {"cities": LalamoveClient().cities(), "pooling_enabled": False})
        except LalamoveError as exc:
            send_json(self, 503, {"error": str(exc)})

    def delivery_quotation(self, data):
        user = self.require_user("buyer")
        if data.get('logistics_method') == 'EasyParcel':
            easyparcel.refresh_if_needed(connect)
        with connect() as con:
            product, qty, _, _, _ = self.validate_checkout_payload(con, {**data, "payment_method": "quotation"}, user)
            quote = delivery.create_quote(con, user, product, qty, data)
            if data.get('logistics_method') == 'PM Express':
                quote['cod'] = cod_policy.eligibility(con, user, product, data,
                    float(product['price']) * qty + float(quote['fee']))
        send_json(self, 200, quote)

    def attach_delivery(self, con, order_id, details):
        if details:
            con.execute("UPDATE orders SET delivery_data=?, logistics_admin_fee=?, tracking_no='', awb_label='' WHERE id=?",
                        (json.dumps(details), details.get('charges', {}).get('admin_fee', 0), order_id))
            payment = con.execute('SELECT payment_method, payment_status FROM orders WHERE id=?', (order_id,)).fetchone()
            if payment and payment['payment_method'] == 'Bank Transfer' and payment['payment_status'] != 'paid':
                return
            if details.get('provider') == 'pickup':
                return
            if details.get('provider') == 'pm_pooling':
                notify_admins(con, f"PM Pooling rider required for PM-{order_id}",
                              "Confirm online payment before dispatch. Assign a Pasar Malam rider for pooled delivery within 5 working days. Do not book Lalamove.",
                              "logistics", "orders.html")
                return
            if details.get('provider') == 'pm_express':
                notify_admins(con, f"PM Express rider required for PM-{order_id}",
                              "Assign a Pasar Malam rider. Do not book Lalamove. Check payment method and collect the full order total on arrival if unpaid.",
                              "logistics", "orders.html")
                return
            notify_admins(con, f"Courier booking required for PM-{order_id}",
                          "Check payment before manually booking the selected courier. A quotation is not a courier booking.",
                          "logistics", "orders.html")

    def admin_lalamove_quotation(self, data):
        self.require_user("admin")
        try:
            quote = LalamoveClient().quote(data)
            send_json(self, 200, {"quotation": quote, "checkout_enabled": False,
                                  "booking_enabled": False})
        except LalamoveError as exc:
            send_json(self, 503, {"error": str(exc)})

    def seller_profile(self):
        user = self.require_user("seller")
        fields = ("id", "role", "name", "email", "phone", "address", "shop_name",
                  "shop_category", "store_type", "identity_type", "identity_number", "bank_name",
                  "bank_account_name", "bank_account_number", "business_type",
                  "ssm_number", "ssm_document_url", "business_verification_status")
        with connect() as con:
            row = con.execute("SELECT " + ",".join(fields) + " FROM users WHERE id=?",
                              (user["id"],)).fetchone()
        profile = {field: row[field] for field in fields}
        profile["role"] = user["role"]
        profile['email'] = user['email']
        profile['account_id'] = seller_shops.account_id(user)
        send_json(self, 200, {"user": profile})

    def seller_category(self, data=None):
        user = self.require_user("seller")
        with connect() as con:
            suffix = " FOR UPDATE" if USE_POSTGRES else ""
            row = con.execute("SELECT shop_category FROM users WHERE id=?" + suffix, (user['id'],)).fetchone()
            category = row['shop_category'] or ''
            if data is not None:
                chosen = data.get('shop_category')
                if chosen not in SHOP_CATEGORIES:
                    raise ValueError("Choose a valid shop category")
                if data.get('previous_category') != category:
                    raise ValueError("Shop category changed elsewhere. Reload Settings before saving.")
                if data.get('move_products') is not True:
                    raise ValueError("Confirm moving all existing products to this category")
                con.execute("UPDATE users SET shop_category=? WHERE id=?", (chosen, user['id']))
                con.execute("UPDATE products SET category=? WHERE seller_id=?", (chosen, user['id']))
                category = chosen
            count = con.execute("SELECT COUNT(*) AS total FROM products WHERE seller_id=?", (user['id'],)).fetchone()['total']
        send_json(self, 200, {'shop_category': category, 'categories': SHOP_CATEGORIES, 'product_count': count})

    def require_product_category(self, con, seller_id, category):
        # Keep the owner lock when category settings move existing products.
        suffix = " FOR UPDATE" if USE_POSTGRES else ""
        row = con.execute("SELECT shop_category FROM users WHERE id=?" + suffix, (seller_id,)).fetchone()
        if not row:
            raise ValueError("Shop not found")
        if not isinstance(category, str) or category not in SHOP_CATEGORIES:
            raise ValueError("Choose a valid product category")

    def seller_availability(self, data=None):
        user = self.require_user("seller")
        with connect() as con:
            row = con.execute("SELECT shop_open, shop_category FROM users WHERE id=?", (user['id'],)).fetchone()
            food = con.execute("SELECT id FROM products WHERE seller_id=? AND LOWER(TRIM(category)) IN ('food','street food','meals','drinks','makanan','makanan jalanan','hidangan','minuman') LIMIT 1", (user['id'],)).fetchone()
            eligible = (row['shop_category'] in ('Food', 'Street Food', 'Meals', 'Drinks') if row['shop_category'] else bool(food)) or not bool(row['shop_open'])
            if data is not None:
                if type(data.get('is_open')) is not bool:
                    raise ValueError("is_open must be true or false")
                if not eligible:
                    raise ValueError("Open/closed controls are for food and drink shops")
                con.execute("UPDATE users SET shop_open=? WHERE id=?", (int(data['is_open']), user['id']))
            opened = data['is_open'] if data is not None else bool(row['shop_open'])
        send_json(self, 200, {'is_open': opened, 'eligible': eligible})

    def require_shop_open(self, con, product):
        # Serialize closing against creation of new orders on PostgreSQL.
        suffix = " FOR UPDATE" if USE_POSTGRES else ""
        seller = con.execute("SELECT shop_open FROM users WHERE id=?" + suffix, (product['seller_id'],)).fetchone()
        if seller and not seller['shop_open']:
            raise ValueError("Shop is closed. Please order when the seller reopens.")

    def get_products(self, query):
        category = query.get("category", [""])[0]
        sql = "SELECT * FROM products"
        params = []
        filters = []
        user = self.current_user()
        if user and user["role"] == "seller":
            filters.append("seller_id = ?")
            params.append(user["id"])
        if category:
            filters.append("category = ?")
            params.append(category)
        if filters:
            sql += " WHERE " + " AND ".join(filters)
        sql += " ORDER BY created_at DESC, id DESC"
        with connect() as con:
            rows = [row_to_dict(row) for row in con.execute(sql, params)]
            sellers = {r['id']: bool(r['shop_open']) for r in con.execute("SELECT id, shop_open FROM users")}
            ratings = {r['product_id']: dict(r) for r in con.execute('SELECT product_id, AVG(rating) AS rating, COUNT(*) AS review_count FROM reviews GROUP BY product_id')}
        for row in rows:
            rating = ratings.get(row['id'], {})
            row['rating'] = round(float(rating.get('rating') or 0), 1)
            row['review_count'] = rating.get('review_count', 0)
            row['shop_open'] = sellers.get(row['seller_id'], True)
            row['pooling_eligible'] = delivery.pooling_eligible(row)
            row["images"] = json.loads(row.get("images") or "[]")
            row["variants"] = json.loads(row.get("variants") or "[]")
        send_json(self, 200, {"products": rows})

    def create_product(self, data):
        user = self.current_user()
        if not user or user["role"] not in ("seller", "admin"):
            raise PermissionError("Seller or admin login is required to create products")
        if user['role'] == 'seller':
            with connect() as con:
                shop_type = con.execute('SELECT store_type FROM users WHERE id=?', (user['id'],)).fetchone()['store_type']
            if shop_type:
                raw_minimum = float(data.get('minimum_order') or 1)
                if not math.isfinite(raw_minimum) or not raw_minimum.is_integer() or isinstance(data.get('minimum_order'), bool):
                    raise ValueError('Minimum order must be a whole number')
                data = {**data, 'selling_mode': shop_type,
                        'minimum_order': max({'retail': 1, 'bulk': 10, 'factory': 500}[shop_type],
                                             int(raw_minimum))}
        required = ["name", "shop", "category", "price", "stock", "condition", "price_mode", "weight_kg"]
        for key in required:
            if key not in data:
                raise ValueError(f"Missing {key}")
        self.validate_product(data)
        images = data.get("images") or ([data.get("image_url")] if data.get("image_url") else [])
        variants = data.get("variants") or []
        seller_id = user["id"] if user and user["role"] == "seller" else int(data.get("seller_id", 1))
        shop = user.get("shop_name") or user.get("name") if user and user["role"] == "seller" else data["shop"]
        with connect() as con:
            self.require_product_category(con, seller_id, data['category'])
            cur = con.execute(
                """
                INSERT INTO products
                (seller_id, name, shop, category, price, stock, condition, price_mode, description, warranty, variants, images, image_url, shipping_type, weight_kg, created_at, selling_mode, minimum_order, storage_class)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    seller_id,
                    data["name"],
                    shop,
                    data["category"],
                    float(data["price"]),
                    int(data["stock"]),
                    data["condition"],
                    data["price_mode"],
                    data.get("description", ""),
                    data.get("warranty", ""),
                    json.dumps(variants),
                    json.dumps(images),
                    images[0] if images else data.get("image_url", ""),
                    data.get("shipping_type", "Lalamove Regular"),
                    float(data.get("weight_kg", 0.5)),
                    now(),
                    data.get("selling_mode", "retail"),
                    int(data.get("minimum_order", 1)),
                    data.get("storage_class", "unknown"),
                ),
            )
        send_json(self, 201, {"id": cur.lastrowid})

    def validate_product(self, data):
        if data.get('storage_class', 'unknown') not in ('unknown', 'shelf_stable', 'canned_drink', 'perishable'):
            raise ValueError('Invalid storage classification')
        mode = data.get('selling_mode', 'retail')
        if mode not in ('retail', 'bulk', 'factory'):
            raise ValueError('Choose retail, bulk or factory direct selling')
        raw = data.get('minimum_order', 1)
        try:
            minimum = float(raw)
            if isinstance(raw, bool) or not math.isfinite(minimum) or not minimum.is_integer() or minimum < 1 or minimum > 2147483647:
                raise ValueError()
        except (TypeError, ValueError, OverflowError):
            raise ValueError('Minimum order must be a positive whole number') from None
        if mode == 'bulk' and minimum < 10:
            raise ValueError('Bulk minimum order must be at least 10 units')
        if mode == 'factory' and minimum < 500:
            raise ValueError('Factory Direct minimum order must be at least 500 units')
        if mode == 'retail' and minimum != 1:
            raise ValueError('Retail minimum order must be 1')
        for key in ("name", "category"):
            if key in data and not str(data[key]).strip():
                raise ValueError(f"{key} is required")
        for key in ("price", "stock", "weight_kg"):
            if key in data:
                number = float(data[key])
                pickup = data.get('shipping_type') == 'In-Store Pickup'
                if not math.isfinite(number) or number < 0 or (key == "weight_kg" and number == 0 and not pickup) or (key == "stock" and not number.is_integer()):
                    raise ValueError(f"Invalid {key}")
        if "condition" in data and data["condition"] not in ("New", "Used"):
            raise ValueError("Invalid condition")
        if "price_mode" in data and data["price_mode"] not in ("Fixed", "Negotiable"):
            raise ValueError("Invalid price mode")

    def product_by_id(self, method, path, data):
        product_id = int(path.rsplit("/", 1)[-1])
        user = self.current_user()
        if method in ("PUT", "DELETE") and (not user or user["role"] not in ("seller", "admin")):
            raise PermissionError("Seller or admin login is required to manage products")
        with connect() as con:
            product = con.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            if not product:
                raise ValueError("Product not found")
            if user and user["role"] == "seller" and int(product["seller_id"]) != int(user["id"]):
                raise PermissionError("Seller cannot manage another seller product")
            if method == "DELETE":
                if con.execute("SELECT id FROM orders WHERE product_id=? LIMIT 1", (product_id,)).fetchone():
                    raise ValueError("Products with order history cannot be deleted. Set stock to zero instead.")
                for table in ("cart_items", "wishlist", "reviews", "messages"):
                    con.execute(f"DELETE FROM {table} WHERE product_id=?", (product_id,))
                con.execute("DELETE FROM branch_prices WHERE product_id = ?", (product_id,))
                con.execute("DELETE FROM products WHERE id = ?", (product_id,))
                send_json(self, 200, {"ok": True})
                return
            allowed = ["name", "shop", "category", "price", "stock", "condition", "price_mode", "description", "warranty", "shipping_type", "weight_kg", "selling_mode", "minimum_order", "storage_class"]
            self.validate_product({**dict(product), **data})
            if "category" in data:
                self.require_product_category(con, product['seller_id'], data['category'])
            updates = {key: data[key] for key in allowed if key in data}
            if "variants" in data:
                updates["variants"] = json.dumps(data["variants"])
            if "images" in data:
                updates["images"] = json.dumps(data["images"])
                updates["image_url"] = data["images"][0] if data["images"] else ""
            if not updates:
                raise ValueError("No fields to update")
            sql = ", ".join([f"{key} = ?" for key in updates])
            con.execute(f"UPDATE products SET {sql} WHERE id = ?", [*updates.values(), product_id])
        send_json(self, 200, {"ok": True})

    def create_simple(self, table, data, defaults):
        payload = {**defaults, **data, "created_at": now()}
        for protected_key in ("buyer_id", "seller_id"):
            if protected_key in defaults:
                payload[protected_key] = defaults[protected_key]
        keys = list(payload.keys())
        placeholders = ", ".join(["?"] * len(keys))
        with connect() as con:
            cur = con.execute(f"INSERT INTO {table} ({', '.join(keys)}) VALUES ({placeholders})", [payload[key] for key in keys])
        send_json(self, 201, {"id": cur.lastrowid})

    def create_message(self, data):
        user = self.require_user()
        with connect() as con:
            message_id = chat.send(con, user, data, now(), create_notification)
        send_json(self, 201, {"id": message_id, "ok": True})

    def create_review(self, data):
        user = self.require_user('buyer')
        product_id = int(data.get("product_id") or 0)
        rating = int(data.get("rating") or 0)
        title = str(data.get("title", "")).strip()
        body = str(data.get("body", "")).strip()
        if not product_id:
            raise ValueError("Product is required")
        if rating < 1 or rating > 5:
            raise ValueError("Rating must be between 1 and 5")
        if not title or not body:
            raise ValueError("Review title and body are required")
        buyer_name = user['name']
        with connect() as con:
            product = con.execute("SELECT id, seller_id, name FROM products WHERE id = ?", (product_id,)).fetchone()
            if not product:
                raise ValueError("Product not found")
            seller_id = int(product["seller_id"] or data.get("seller_id") or 1)
            cur = con.execute(
                "INSERT INTO reviews (product_id, seller_id, buyer_id, buyer_name, rating, title, body, seller_reply, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, '', ?)",
                (product_id, seller_id, user['id'], buyer_name, rating, title, body, now()),
            )
            avg = con.execute("SELECT COALESCE(AVG(rating), 0) AS rating FROM reviews WHERE product_id = ?", (product_id,)).fetchone()
            con.execute("UPDATE products SET rating = ? WHERE id = ?", (round(as_float(avg["rating"]), 1), product_id))
            create_notification(con, "seller", seller_id, f"New review for {product['name']}", f"{rating} stars: {title}", "review", "reviews.html")
            notify_admins(con, "New product review", f"{product['name']}: {rating} stars - {title}", "review", "products.html")
        send_json(self, 201, {"id": cur.lastrowid, "ok": True})

    def reply_review(self, data):
        user = self.require_user("seller")
        review_id = int(data.get("review_id") or 0)
        reply = str(data.get("seller_reply", "")).strip()
        if not review_id:
            raise ValueError("Review id is required")
        if not reply:
            raise ValueError("Seller reply is required")
        with connect() as con:
            review = con.execute(
                """
                SELECT reviews.*, products.seller_id, products.name AS product_name
                FROM reviews LEFT JOIN products ON products.id = reviews.product_id
                WHERE reviews.id = ?
                """,
                (review_id,),
            ).fetchone()
            if not review:
                raise ValueError("Review not found")
            if int(review["seller_id"] or 0) != int(user["id"]):
                raise PermissionError("Seller cannot reply to another seller review")
            con.execute("UPDATE reviews SET seller_reply = ? WHERE id = ?", (reply, review_id))
            matches = con.execute("SELECT id FROM users WHERE role = 'buyer' AND name = ? LIMIT 2", (review["buyer_name"],)).fetchall()
            buyer = matches[0] if len(matches) == 1 else None
            if buyer:
                create_notification(con, "buyer", buyer["id"], f"Seller replied to your review", reply, "review", "reviews.html")
            notify_admins(con, "Seller replied to review", f"{review['product_name']}: {reply}", "review", "products.html")
        send_json(self, 200, {"ok": True, "seller_reply": reply})

    def create_campaign(self, data):
        user = self.require_user("seller")
        seller_id = user["id"]
        payload = {
            "seller_id": seller_id,
            "name": data.get("name", "").strip(),
            "type": data.get("type", "voucher"),
            "value": data.get("value", "").strip(),
            "status": data.get("status", "active"),
            "created_at": now(),
        }
        if not payload["name"]:
            raise ValueError("Campaign name is required")
        if not payload["value"]:
            raise ValueError("Campaign value is required")
        if payload["type"] not in ("voucher", "bundle_deal", "flash_sale"):
            raise ValueError("This campaign type is not available yet")
        raw_value = payload["value"].rstrip("%")
        if not re.fullmatch(r"\d+(\.\d{1,2})?", raw_value) or float(raw_value) <= 0:
            raise ValueError("Enter a positive discount amount or percentage")
        if payload["value"].endswith("%") and float(raw_value) > 100:
            raise ValueError("Percentage cannot exceed 100")
        payload["status"] = "active"
        with connect() as con:
            cur = con.execute(
                "INSERT INTO campaigns (seller_id, name, type, value, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (payload["seller_id"], payload["name"], payload["type"], payload["value"], payload["status"], payload["created_at"]),
            )
        send_json(self, 201, {"id": cur.lastrowid, "ok": True})

    def signup(self, data):
        from buyer_address import registration_address
        data = dict(data)
        data['email'] = str(data.get('email', '')).strip().lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", data['email']):
            raise ValueError('Valid email is required')
        if len(str(data.get('password', ''))) < 8:
            raise ValueError('Password must be at least 8 characters')
        required = ["role", "name", "email", "password"]
        for key in required:
            if key not in data:
                raise ValueError(f"Missing {key}")
        role = data["role"]
        if role not in ("buyer", "seller"):
            raise ValueError("Signup role must be buyer or seller")
        if not data.get("phone", "").strip():
            raise ValueError("Phone number is required")
        if role == 'buyer':
            data['address'] = registration_address(data)
        if role in ("buyer", "seller"):
            email_otp_token = data.get("email_otp_token", "")
            if not verify_email_otp_token(data["email"], email_otp_token, f"{role}_signup"):
                raise PermissionError("Email OTP verification required")
        if role == "seller":
            seller_shops.store_type(data.get('store_type', 'retail'))
            if data.get("shop_category") not in SHOP_CATEGORIES:
                raise ValueError("Choose a valid shop category")
            seller_required = {
                "shop_name": "Shop name is required",
                "identity_type": "Identity type is required",
                "identity_number": "Identity number is required",
                "bank_name": "Bank name is required",
                "bank_account_name": "Bank account name is required",
                "bank_account_number": "Bank account number is required",
            }
            for key, message in seller_required.items():
                if not data.get(key, "").strip():
                    raise ValueError(message)
        seller_status = "pending" if role == "seller" else "not_applicable"
        with connect() as con:
            cur = con.execute(
                """
                INSERT INTO users (
                    role, name, phone, email, password, address, shop_name,
                    identity_type, identity_number, business_type, ssm_number,
                    ssm_document_url, business_verification_status, business_verification_submitted_at,
                    bank_name, bank_account_name, bank_account_number,
                    status, seller_status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', ?, ?)
                """,
                (
                    role,
                    data["name"],
                    data.get("phone", ""),
                    data["email"],
                    hash_password(data["password"]),
                    data.get("address", ""),
                    data.get("shop_name", ""),
                    data.get("identity_type", ""),
                    data.get("identity_number", ""),
                    data.get("business_type", ""),
                    data.get("ssm_number", ""),
                    data.get("ssm_document_url", ""),
                    "pending_review" if data.get("ssm_number", "").strip() or data.get("ssm_document_url", "").strip() else "not_submitted",
                    now() if data.get("ssm_number", "").strip() or data.get("ssm_document_url", "").strip() else 0,
                    data.get("bank_name", ""),
                    data.get("bank_account_name", ""),
                    data.get("bank_account_number", ""),
                    seller_status,
                    now(),
                ),
            )
            if role == "seller":
                con.execute("UPDATE users SET shop_category=?,store_type=? WHERE id=?", (data['shop_category'], data.get('store_type', 'retail'), cur.lastrowid))
                queue_seller_emails(con, cur.lastrowid, data)
        user = {"id": cur.lastrowid, "role": role, "name": data["name"], "phone": data.get("phone", ""), "email": data["email"], "address": data.get("address", ""), "shop_name": data.get("shop_name", ""), "status": "active", "seller_status": seller_status}
        user['shop_category'] = data['shop_category'] if role == 'seller' else ''
        send_json(self, 201, {"token": make_token(user), "user": user})

    def request_buyer_password_reset(self, data):
        email = str(data.get("email", "")).strip().lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise ValueError("Valid email is required")
        if not RESEND_API_KEY:
            return send_json(self, 503, {"error": "Password reset email is temporarily unavailable. Please try again later."})
        message = "If an active account matches this email, a reset link will arrive shortly."
        with connect() as con:
            user = con.execute("SELECT id FROM users WHERE LOWER(email)=? AND role IN ('buyer','seller') AND status='active'", (email,)).fetchone()
            recent = con.execute("SELECT id FROM email_otps WHERE email=? AND purpose='buyer_password_reset' AND created_at>?", (email, now()-60)).fetchone()
            if not user or recent:
                return send_json(self, 200, {"ok": True, "message": message})
            token = secrets.token_urlsafe(32)
            cur = con.execute("INSERT INTO email_otps (email, code_hash, purpose, verified, attempts, expires_at, created_at) VALUES (?, ?, 'buyer_password_reset', 0, 0, ?, ?)", (email, hash_otp_code(email, token), now()+1800, now()))
            reset_id = cur.lastrowid
        link = BUYER_APP_URL.rstrip('/') + '/password-reset.html#' + urllib.parse.urlencode({"email": email, "token": token})
        if data.get("mode") == "seller":
            link += "&mode=seller"
        try:
            send_email(email, "Reset your PasarMalam password", f'<p>A password reset was requested for your PasarMalam account.</p><p><a href="{escape(link, quote=True)}">Reset password</a></p><p>This link expires in 30 minutes and can only be used once. If you did not request this, ignore this email.</p>')
        except Exception:
            with connect() as con:
                con.execute("DELETE FROM email_otps WHERE id=?", (reset_id,))
            return send_json(self, 503, {"error": "Password reset email could not be sent. Please try again later."})
        send_json(self, 200, {"ok": True, "message": message})

    def confirm_buyer_password_reset(self, data):
        email = str(data.get("email", "")).strip().lower()
        token = str(data.get("token", ""))
        password = str(data.get("new_password", ""))
        if len(password) < 8:
            raise ValueError("New password must be at least 8 characters")
        if not token or len(token) > 200:
            raise PermissionError("Invalid or expired reset link. Request a new link.")
        with connect() as con:
            row = con.execute("SELECT id FROM email_otps WHERE email=? AND code_hash=? AND purpose='buyer_password_reset' AND verified=0 AND expires_at>?", (email, hash_otp_code(email, token), now())).fetchone()
            user = con.execute("SELECT id FROM users WHERE LOWER(email)=? AND role IN ('buyer','seller') AND status='active'", (email,)).fetchone()
            if not row or not user:
                raise PermissionError("Invalid or expired reset link. Request a new link.")
            # Claim the single-use link inside the same transaction as the password change.
            claim = con.execute("UPDATE email_otps SET verified=1 WHERE id=? AND verified=0", (row['id'],))
            if claim.rowcount != 1:
                raise PermissionError("This reset link has already been used.")
            con.execute("UPDATE users SET password=? WHERE id=?", (hash_password(password), user['id']))
            con.execute("UPDATE email_otps SET verified=1 WHERE email=? AND purpose='buyer_password_reset'", (email,))
        send_json(self, 200, {"ok": True, "message": "Password updated. Sign in with your new password."})

    def send_email_otp(self, data):
        email = data.get("email", "").strip().lower()
        purpose = data.get("purpose", "buyer_signup")
        if purpose not in ("buyer_signup", "seller_signup"):
            raise ValueError("Invalid verification purpose")
        if not email or "@" not in email:
            raise ValueError("Valid email is required")
        if not RESEND_API_KEY:
            raise PermissionError("Email OTP is not enabled. Set RESEND_API_KEY in Render.")
        code = f"{secrets.randbelow(1_000_000):06d}"
        with connect() as con:
            con.execute(
                "INSERT INTO email_otps (email, code_hash, purpose, verified, attempts, expires_at, created_at) VALUES (?, ?, ?, 0, 0, ?, ?)",
                (email, hash_otp_code(email, code), purpose, now() + 10 * 60, now()),
            )
        send_email(
            email,
            "PasarMalam verification code",
            f"<p>Your PasarMalam verification code is:</p><h2>{code}</h2><p>This code expires in 10 minutes.</p>",
        )
        send_json(self, 200, {"ok": True, "message": "OTP sent to email"})

    def verify_email_otp(self, data):
        email = data.get("email", "").strip().lower()
        code = data.get("code", "").strip()
        purpose = data.get("purpose", "buyer_signup")
        if purpose not in ("buyer_signup", "seller_signup"):
            raise ValueError("Invalid verification purpose")
        if not email or not code:
            raise ValueError("Email and OTP code are required")
        expected_hash = hash_otp_code(email, code)
        with connect() as con:
            row = con.execute(
                "SELECT * FROM email_otps WHERE email = ? AND purpose = ? ORDER BY created_at DESC, id DESC LIMIT 1",
                (email, purpose),
            ).fetchone()
            if not row:
                raise PermissionError("OTP not found")
            otp = row_to_dict(row)
            if otp["expires_at"] < now():
                raise PermissionError("OTP expired")
            if int(otp.get("attempts") or 0) >= 5:
                raise PermissionError("Too many OTP attempts")
            if not hmac.compare_digest(otp["code_hash"], expected_hash):
                con.execute("UPDATE email_otps SET attempts = attempts + 1 WHERE id = ?", (otp["id"],))
                raise PermissionError("Invalid OTP")
            con.execute("UPDATE email_otps SET verified = 1 WHERE id = ?", (otp["id"],))
        token = make_email_otp_token(email, purpose)
        send_json(self, 200, {"ok": True, "email_otp_token": token})

    def login(self, data):
        with connect() as con:
            row = con.execute("SELECT * FROM users WHERE LOWER(email) = ? AND shop_owner_id=0", (str(data.get("email", "")).strip().lower(),)).fetchone()
        if not row:
            send_json(self, 401, {"error": "Invalid login"})
            return
        user = row_to_dict(row)
        if not verify_password(data.get("password", ""), user["password"]):
            send_json(self, 401, {"error": "Invalid login"})
            return
        if user.get("status") != "active":
            send_json(self, 403, {"error": "Account is suspended"})
            return
        if data.get('role') == 'buyer' and user['role'] in ('buyer', 'seller'):
            user['role'] = 'buyer'
        if user.get("role") == "seller" and user.get("seller_status") != "approved":
            send_json(self, 403, {"error": "Seller account is waiting for admin approval"})
            return
        if not user["password"].startswith("pbkdf2_sha256$"):
            user['password'] = hash_password(data.get('password', ''))
            with connect() as con:
                con.execute("UPDATE users SET password = ? WHERE id = ?", (user['password'], user["id"]))
        if user['role'] == 'admin':
            challenge = admin_mfa.challenge(connect, user, AUTH_SECRET)
            if challenge:
                send_json(self, 200, {'mfa_required': True, 'challenge': challenge, 'expires_in': 300})
                return
        user.pop("password", None)
        send_json(self, 200, {"token": make_token(user), "user": user})

    def admin_mfa_status(self):
        user = self.require_user('admin')
        state = admin_mfa.state(connect, user['id'])
        state['configured'] = state['configured'] and len(AUTH_SECRET) >= 32 and AUTH_SECRET != 'pasarmalam-dev-secret-change-me'
        send_json(self, 200, state)


    def setup_admin_mfa(self, data):
        user = self.require_user('admin')
        if len(AUTH_SECRET) < 32 or AUTH_SECRET == 'pasarmalam-dev-secret-change-me':
            raise PermissionError('Configure a strong production AUTH_SECRET before enabling admin 2FA')
        with connect() as con:
            row = con.execute('SELECT password FROM users WHERE id=?', (user['id'],)).fetchone()
        if not verify_password(str(data.get('current_password', '')), row['password']):
            raise PermissionError('Current password is incorrect')
        send_json(self, 200, admin_mfa.start(connect, user['id'], user['email']))


    def confirm_admin_mfa(self, data):
        user = self.require_user('admin')
        result = admin_mfa.confirm(connect, user['id'], data.get('code', ''))
        send_json(self, 200, {'enabled': True, 'recovery_codes': result['recovery_codes'],
                              'token': make_token(user, mfa_version=result['version'])})


    def verify_admin_mfa(self, data):
        result = admin_mfa.verify(connect, data.get('challenge', ''), data.get('code', ''), AUTH_SECRET)
        with connect() as con:
            user = row_to_dict(con.execute('SELECT * FROM users WHERE id=?', (result['user_id'],)).fetchone())
        user.pop('password', None)
        send_json(self, 200, {'token': make_token(user, mfa_version=result['version']), 'user': user})


    def get_buyer_profile(self):
        user = self.require_user('buyer')
        send_json(self, 200, {'user': {key: user.get(key, '') for key in ('id', 'role', 'name', 'email', 'phone', 'address', 'delivery_location')}})

    def maps_config(self):
        # This is a public browser key, restricted by HTTP referrer and API in Google Cloud.
        user = self.require_user()
        if user['role'] not in ('buyer', 'seller'):
            raise PermissionError('Buyer or seller login required')
        send_json(self, 200, {'browser_key': os.environ.get('GOOGLE_MAPS_BROWSER_KEY', ''), 'country': 'my'})

    def switch_role(self, data):
        user = self.require_user()
        mode = data.get('role')
        if user['role'] not in ('buyer', 'seller') or mode not in ('buyer', 'seller'):
            raise PermissionError('Buyer or seller account required')
        with connect() as con:
            row = row_to_dict(con.execute('SELECT * FROM users WHERE id=?', (seller_shops.account_id(user),)).fetchone())
        if mode == 'seller' and (row['role'] != 'seller' or row['seller_status'] != 'approved'):
            send_json(self, 200, {'onboarding_required': True, 'seller_status': row['seller_status']})
            return
        row.pop('password', None)
        row['role'] = mode
        send_json(self, 200, {'user': row, 'token': make_token(row)})

    def seller_onboarding(self, data=None):
        user = self.require_user('buyer')
        fields = ('name', 'email', 'phone', 'address', 'shop_name', 'shop_category',
                  'store_type',
                  'identity_type', 'identity_number', 'business_type', 'ssm_number',
                  'bank_name', 'bank_account_name', 'bank_account_number')
        with connect() as con:
            row = row_to_dict(con.execute('SELECT * FROM users WHERE id=?', (user['id'],)).fetchone())
            if data is not None and row['role'] == 'buyer':
                values = {key: str(row.get(key) or '').strip() for key in fields}
                # Email/password are retained from the authenticated account.
                for key in fields:
                    if key != 'email' and key in data:
                        values[key] = str(data[key] or '').strip()
                required = [key for key in fields if key not in ('business_type', 'ssm_number')]
                if any(not values[key] for key in required):
                    raise ValueError('Complete all required seller profile fields')
                if values['shop_category'] not in SHOP_CATEGORIES:
                    raise ValueError('Choose a valid shop category')
                seller_shops.store_type(values['store_type'])
                if values['identity_type'] not in ('MyKad', 'Passport', 'Business Owner ID'):
                    raise ValueError('Choose MyKad or Passport')
                keys = [key for key in fields if key != 'email']
                result = con.execute("UPDATE users SET role='seller', seller_status='pending', " +
                                     ', '.join(key+'=?' for key in keys) + " WHERE id=? AND role='buyer'",
                                     [values[key] for key in keys] + [user['id']])
                if result.rowcount == 1:
                    if values['ssm_number']:
                        con.execute("UPDATE users SET business_verification_status='pending_review', business_verification_submitted_at=? WHERE id=?", (now(), user['id']))
                    queue_seller_emails(con, user['id'], values)
                    create_notification(con, 'buyer', user['id'], 'Seller profile complete',
                                        'Your seller profile is complete and pending approval. You can continue shopping.',
                                        'seller', 'become-seller.html')
                row = row_to_dict(con.execute('SELECT * FROM users WHERE id=?', (user['id'],)).fetchone())
        send_json(self, 200, {'profile': {key: row.get(key, '') for key in fields},
                             'seller_status': row['seller_status'], 'categories': SHOP_CATEGORIES})

    def update_profile(self, data):
        user = self.require_user()
        if user['role'] == 'buyer' and 'address_fields' in data:
            from buyer_address import registration_address
            data = {**data, 'address': registration_address(data)}
        allowed = {"name", "phone", "address", "shop_name"}
        seller_allowed = {"identity_type", "identity_number", "business_type", "ssm_number", "ssm_document_url", "bank_name", "bank_account_name", "bank_account_number", "store_type"}
        if 'store_type' in data:
            seller_shops.store_type(data['store_type'])
        if user["role"] == "seller":
            allowed |= seller_allowed
        updates = {key: str(data[key]) for key in allowed if key in data}
        if 'delivery_location' in data:
            from buyer_address import saved_location
            updates['delivery_location'] = saved_location(data['delivery_location'], updates.get('address', user.get('address', '')))
        elif 'address' in updates and updates['address'] != user.get('address'):
            updates['delivery_location'] = ''
        if user["role"] != "seller":
            updates.pop("shop_name", None)
        elif any(key in updates for key in ("business_type", "ssm_number", "ssm_document_url")):
            updates["business_verification_status"] = "pending_review" if updates.get("ssm_number") or updates.get("ssm_document_url") else "not_submitted"
            updates["business_verification_submitted_at"] = now() if updates["business_verification_status"] == "pending_review" else 0
        if not updates:
            raise ValueError("No profile fields to update")
        sql = ", ".join([f"{key} = ?" for key in updates])
        with connect() as con:
            con.execute(f"UPDATE users SET {sql} WHERE id = ?", [*updates.values(), user["id"]])
            if user["role"] == "seller" and "shop_name" in updates:
                con.execute("UPDATE products SET shop=? WHERE seller_id=?",
                            (updates["shop_name"], user["id"]))
            row = row_to_dict(con.execute("SELECT id, role, name, phone, email, address, delivery_location, shop_name, shop_category, identity_type, identity_number, business_type, ssm_number, ssm_document_url, business_verification_status, business_verification_submitted_at, bank_name, bank_account_name, bank_account_number, status, seller_status FROM users WHERE id = ?", (user["id"],)).fetchone())
        row['role'] = user['role']
        row['email'] = user['email']
        row['account_id'] = seller_shops.account_id(user)
        send_json(self, 200, {"ok": True, "user": row, "token": make_token(row, mfa_version=user.get('_admin_mfa_version'))})

    def change_password(self, data):
        user = self.require_user()
        user['id'] = seller_shops.account_id(user)
        current = data.get("current_password", "")
        new_password = data.get("new_password", "")
        if len(new_password) < 8:
            raise ValueError("New password must be at least 8 characters")
        with connect() as con:
            row = con.execute("SELECT password FROM users WHERE id = ?", (user["id"],)).fetchone()
            if not row or not verify_password(current, row["password"]):
                raise PermissionError("Current password is incorrect")
            con.execute("UPDATE users SET password = ? WHERE id = ?", (hash_password(new_password), user["id"]))
        send_json(self, 200, {"ok": True})

    def reset_admin_password(self, data):
        reset_code = data.get("reset_code", "")
        reset_token = data.get("reset_token", "")
        if reset_token:
            email_from_token = verify_admin_reset_token(reset_token)
            if not email_from_token:
                raise PermissionError("Invalid or expired reset link")
            email = email_from_token
        else:
            if not ADMIN_RESET_CODE:
                raise PermissionError("Admin reset mode is not enabled")
            if not hmac.compare_digest(reset_code, ADMIN_RESET_CODE):
                raise PermissionError("Invalid reset code")
            email = data.get("email", "admin@pasarmalam.my")
        new_password = data.get("new_password", "")
        if len(new_password) < 8:
            raise ValueError("New password must be at least 8 characters")
        with connect() as con:
            row = con.execute("SELECT id, role FROM users WHERE email = ?", (email,)).fetchone()
            if not row or row["role"] != "admin":
                raise PermissionError("Admin account not found")
            con.execute("UPDATE users SET password = ?, status = 'active' WHERE id = ?", (hash_password(new_password), row["id"]))
        send_json(self, 200, {"ok": True})

    def send_admin_reset_email(self, data):
        email = str(data.get("email") or "").strip().lower()
        if not email or "@" not in email:
            raise ValueError("Enter your registered admin email")
        if not RESEND_API_KEY:
            raise PermissionError("Email reset is not enabled. Set RESEND_API_KEY in Render.")
        message = "If this email belongs to an admin account, a reset link has been sent. Check your inbox and spam folder."
        with connect() as con:
            row = con.execute("SELECT id, role, email FROM users WHERE LOWER(email) = ?", (email,)).fetchone()
            if not row or row["role"] != "admin":
                return send_json(self, 200, {"ok": True, "message": message})
        email = row["email"]
        token = make_admin_reset_token(email)
        reset_url = f"{ADMIN_APP_URL.rstrip('/')}/reset-admin.html?token={urllib.parse.quote(token)}&email={urllib.parse.quote(email)}"
        send_email(
            email,
            "PasarMalam admin password reset",
            f"<p>Use this link to reset the PasarMalam admin password:</p><p><a href=\"{reset_url}\">{reset_url}</a></p><p>This link expires in 1 hour.</p>",
        )
        send_json(self, 200, {"ok": True, "message": message})

    def get_cart(self, query):
        user = self.current_user()
        buyer_id = user["id"] if user and user["role"] == "buyer" else 1
        with connect() as con:
            rows = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT cart_items.*, products.name, products.price, products.shop, products.image_url, products.stock, products.category, products.selling_mode, products.minimum_order
                    FROM cart_items JOIN products ON products.id = cart_items.product_id
                    WHERE cart_items.buyer_id = ?
                    ORDER BY cart_items.created_at DESC
                    """,
                    (buyer_id,),
                )
            ]
        send_json(self, 200, {"cart": rows})

    def cart_route(self, method, data):
        user = self.require_user("buyer")
        buyer_id = int(user["id"])
        with connect() as con:
            if method == "DELETE":
                item_id = int(data.get("id") or data.get("cart_item_id") or 0)
                if not item_id:
                    raise ValueError("Cart item id is required")
                con.execute("DELETE FROM cart_items WHERE id = ? AND buyer_id = ?", (item_id, buyer_id))
                send_json(self, 200, {"ok": True})
                return
            product_id = int(data.get("product_id") or 0)
            if not product_id:
                raise ValueError("Product is required")
            product = con.execute("SELECT id, stock, seller_id, selling_mode, minimum_order FROM products WHERE id = ?", (product_id,)).fetchone()
            if not product:
                raise ValueError("Product not found")
            minimum = max({'bulk': 10, 'factory': 500}.get(product['selling_mode'], 1), int(product['minimum_order']))
            self.require_shop_open(con, product)
            stock = int(product["stock"] or 0)
            if stock < 1:
                raise ValueError("Out of stock")
            raw_quantity = data.get("quantity", 1)
            try:
                number = float(raw_quantity)
                if isinstance(raw_quantity, bool) or not math.isfinite(number) or not number.is_integer():
                    raise ValueError()
                quantity = int(number)
            except (TypeError, ValueError, OverflowError):
                raise ValueError('Quantity must be a whole number') from None
            if quantity < 1:
                raise ValueError("Quantity must be at least 1")
            if quantity > stock:
                raise ValueError(f"Only {product['stock']} item(s) available")
            variant = str(data.get("variant", "") or "")
            existing = con.execute(
                "SELECT id, quantity FROM cart_items WHERE buyer_id = ? AND product_id = ? AND variant = ?",
                (buyer_id, product_id, variant),
            ).fetchone()
            if method == "PUT":
                if quantity < minimum:
                    raise ValueError(f"Minimum order is {minimum} units")
                item_id = int(data.get("id") or data.get("cart_item_id") or (existing["id"] if existing else 0))
                if not item_id:
                    raise ValueError("Cart item id is required")
                owned = con.execute('SELECT id FROM cart_items WHERE id=? AND buyer_id=? AND product_id=?', (item_id, buyer_id, product_id)).fetchone()
                if not owned:
                    raise ValueError('Cart item not found for this product')
                con.execute("UPDATE cart_items SET quantity = ?, variant = ? WHERE id = ? AND buyer_id = ?", (quantity, variant, item_id, buyer_id))
                send_json(self, 200, {"ok": True, "id": item_id, "quantity": quantity})
                return
            if existing:
                quantity = min(int(existing["quantity"] or 0) + quantity, stock)
                if quantity < minimum:
                    raise ValueError(f"Minimum order is {minimum} units")
                con.execute("UPDATE cart_items SET quantity = ? WHERE id = ? AND buyer_id = ?", (quantity, existing["id"], buyer_id))
                send_json(self, 200, {"ok": True, "id": existing["id"], "quantity": quantity})
                return
            if quantity < minimum:
                raise ValueError(f"Minimum order is {minimum} units")
            cur = con.execute(
                "INSERT INTO cart_items (buyer_id, product_id, quantity, variant, created_at) VALUES (?, ?, ?, ?, ?)",
                (buyer_id, product_id, quantity, variant, now()),
            )
        send_json(self, 201, {"ok": True, "id": cur.lastrowid, "quantity": quantity})

    def get_wishlist(self):
        user = self.require_user('buyer')
        buyer_id = user['id']
        with connect() as con:
            rows = [row_to_dict(row) for row in con.execute("SELECT * FROM wishlist WHERE buyer_id = ? ORDER BY created_at DESC, id DESC", (buyer_id,))]
        send_json(self, 200, {"wishlist": rows})

    def get_notifications(self):
        user = self.require_user()
        role = user["role"] if user else (parse_qs(urlparse(self.path).query).get("role") or ["buyer"])[0]
        user_id = int(user["id"]) if user else int((parse_qs(urlparse(self.path).query).get("user_id") or ["1"])[0] or 1)
        if role not in ("buyer", "seller", "admin"):
            role = "buyer"
        with connect() as con:
            if role == "admin":
                rows = [
                    row_to_dict(row)
                    for row in con.execute(
                        "SELECT * FROM notifications WHERE role = 'admin' OR user_id = ? ORDER BY created_at DESC, id DESC LIMIT 100",
                        (user_id,),
                    )
                ]
            else:
                rows = [
                    row_to_dict(row)
                    for row in con.execute(
                        "SELECT * FROM notifications WHERE role = ? AND (user_id = 0 OR user_id = ?) ORDER BY created_at DESC, id DESC LIMIT 100",
                        (role, user_id),
                    )
                ]
        unread = sum(1 for row in rows if not int(row.get("read_at") or 0))
        send_json(self, 200, {"notifications": rows, "unread": unread})

    def mark_notifications_read(self, data):
        user = self.require_user()
        role = user["role"] if user else data.get("role", "buyer")
        user_id = int(user["id"]) if user else int(data.get("user_id", 1) or 1)
        with connect() as con:
            if data.get("notification_id"):
                con.execute("UPDATE notifications SET read_at = ? WHERE id = ? AND role = ? AND (user_id = 0 OR user_id = ?)", (now(), int(data["notification_id"]), role, user_id))
            elif role == "admin":
                con.execute("UPDATE notifications SET read_at = ? WHERE role = 'admin' OR user_id = ?", (now(), user_id))
            else:
                con.execute("UPDATE notifications SET read_at = ? WHERE role = ? AND (user_id = 0 OR user_id = ?)", (now(), role, user_id))
        send_json(self, 200, {"ok": True})

    def get_support_tickets(self):
        user = self.current_user()
        with connect() as con:
            if user and user["role"] == "admin":
                rows = [row_to_dict(row) for row in con.execute("SELECT * FROM support_tickets ORDER BY updated_at DESC, created_at DESC, id DESC LIMIT 200")]
            elif user:
                rows = [row_to_dict(row) for row in con.execute("SELECT * FROM support_tickets WHERE user_id = ? ORDER BY updated_at DESC, created_at DESC, id DESC", (user["id"],))]
            else:
                rows = []
        send_json(self, 200, {"tickets": rows})

    def account_deletion_status(self):
        user = self.require_user()
        user['id'] = seller_shops.account_id(user)
        if user['role'] not in ('buyer', 'seller'):
            raise PermissionError('Buyer or seller account required')
        with connect() as con:
            row = con.execute('SELECT * FROM account_deletion_requests WHERE user_id=?', (user['id'],)).fetchone()
        send_json(self, 200, {'request': account_deletion.public(row) if row else None})

    def request_account_deletion(self, data):
        user = self.current_user()
        if not user:
            # Suspended/pending sellers must still be able to request deletion.
            with connect() as con:
                row = con.execute('SELECT * FROM users WHERE LOWER(email)=?',
                                  (str(data.get('email', '')).strip().lower(),)).fetchone()
            if not row or not verify_password(str(data.get('password', '')), row['password']):
                raise PermissionError('Sign in or enter your registered email and password')
            user = dict(row)
        if user['role'] not in ('buyer', 'seller'):
            raise PermissionError('Buyer or seller account required')
        if data.get('confirm') is not True:
            raise ValueError('Confirm deletion of the entire buyer and seller account')
        with connect() as con:
            owner_id = seller_shops.account_id(user)
            user = dict(con.execute('SELECT * FROM users WHERE id=?', (owner_id,)).fetchone())
            # Queue every store for the existing audited erasure workflow.
            for shop in con.execute('SELECT * FROM users WHERE shop_owner_id=?', (owner_id,)).fetchall():
                account_deletion.submit(con, dict(shop), now())
            row = account_deletion.submit(con, user, now())
            # Do not duplicate admin notifications on network retries.
            target = 'tickets.html#account-deletions'
            title = f"Account deletion request #{row['id']}"
            if not con.execute('SELECT id FROM notifications WHERE role=? AND title=? AND target_url=?', ('admin', title, target)).fetchone():
                notify_admins(con, title, 'Verified request. Complete within 30 days; review the deletion queue.', 'privacy', target)
        send_json(self, 200, {'ok': True, 'request': account_deletion.public(row)})

    def admin_account_deletions(self, data=None):
        admin = self.require_user('admin')
        with connect() as con:
            if data and data.get('action') == 'preview':
                request = con.execute('SELECT user_id FROM account_deletion_requests WHERE id=?', (int(data.get('id') or 0),)).fetchone()
                if not request:
                    raise ValueError('Deletion request not found')
                return send_json(self, 200, {'preview': account_deletion.preview(con, request['user_id'])})
            if data and data.get('action') == 'purge':
                account_deletion.purge(con, admin, data, now(), USE_POSTGRES)
            elif data is not None:
                account_deletion.update(con, admin, data, now())
            account_deletion.expire_identity(con, now())
            rows = [dict(r) for r in con.execute('SELECT * FROM account_deletion_requests ORDER BY completed_at, due_at, id')]
            for row in rows:
                cleanup = con.execute('SELECT inventory,retention_until,retention_reason FROM deletion_cleanup WHERE request_id=?', (row['id'],)).fetchone()
                if cleanup:
                    row['cleanup'] = {**dict(cleanup), 'inventory': json.loads(cleanup['inventory'])}
        send_json(self, 200, {'requests': rows})

    def create_support_ticket(self, data):
        user = self.current_user()
        role = user["role"] if user and user.get("role") in ("buyer", "seller") else data.get("role", "buyer")
        if role not in ("buyer", "seller"):
            role = "buyer"
        name = (user["name"] if user else data.get("name", "")).strip() or "PasarMalam User"
        email = (user.get("email", "") if user else data.get("email", "")).strip()
        subject = data.get("subject", "").strip()
        message = data.get("message", "").strip()
        if not subject:
            raise ValueError("Ticket subject is required")
        if not message:
            raise ValueError("Ticket message is required")
        category = data.get("category", "General").strip() or "General"
        priority = data.get("priority", "normal").strip() or "normal"
        if priority not in ("low", "normal", "high", "urgent"):
            priority = "normal"
        with connect() as con:
            values = (int(user["id"]) if user else 0, role, name, email, category, subject, message, priority, now(), now())
            if USE_POSTGRES:
                cur = con.execute(
                    """
                    INSERT INTO support_tickets (user_id, role, name, email, category, subject, message, status, priority, updated_at, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, 'open', ?, ?, ?) RETURNING id
                    """,
                    values,
                )
                ticket_id = cur.fetchone()["id"]
            else:
                cur = con.execute(
                    """
                    INSERT INTO support_tickets (user_id, role, name, email, category, subject, message, status, priority, updated_at, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, 'open', ?, ?, ?)
                    """,
                    values,
                )
                ticket_id = cur.lastrowid
            notify_admins(con, f"Support ticket #{ticket_id}", f"{role}: {subject}", "support", "tickets.html")
            if user:
                create_notification(con, role, user["id"], f"Support ticket #{ticket_id} opened", subject, "support", "support.html")
        send_json(self, 201, {"ok": True, "id": ticket_id})

    def get_orders(self):
        user = self.require_user()
        with connect() as con:
            if user and user["role"] == "buyer":
                rows = [row_to_dict(row) for row in con.execute("SELECT * FROM orders WHERE buyer_id = ? ORDER BY created_at DESC, id DESC", (user["id"],))]
                rows = [row for row in rows if not self.is_sample_buyer_record(row)]
            elif user and user["role"] == "seller":
                rows = [
                    row_to_dict(row)
                    for row in con.execute(
                        """
                        SELECT orders.*
                        FROM orders JOIN products ON products.id = orders.product_id
                        WHERE products.seller_id = ?
                        ORDER BY orders.created_at DESC, orders.id DESC
                        """,
                        (user["id"],),
                    )
                ]
            else:
                rows = [row_to_dict(row) for row in con.execute("SELECT * FROM orders ORDER BY created_at DESC, id DESC")]
        send_json(self, 200, {"orders": rows})

    def is_sample_buyer_record(self, row):
        text = " ".join(str(row.get(key, "") or "") for key in (
            "id",
            "order_id",
            "buyer_name",
            "address",
            "payment_review_note",
            "tracking_no",
            "reason",
            "request_type",
        ))
        record_id = int(row.get("order_id") or row.get("id") or 0)
        return record_id <= 45 or bool(re.search(
            r"test|demo|cloudinary|postgres|auth seller|automated|buyer bad|seller test|bad product|should-fail|notification",
            text,
            re.I,
        ))

    def get_returns(self):
        user = self.require_user()
        with connect() as con:
            if user and user["role"] == "buyer":
                rows = [row_to_dict(row) for row in con.execute("SELECT * FROM returns WHERE buyer_id = ? ORDER BY created_at DESC, id DESC", (user["id"],))]
                rows = [row for row in rows if not self.is_sample_buyer_record(row)]
            elif user and user["role"] == "seller":
                rows = [
                    row_to_dict(row)
                    for row in con.execute(
                        """
                        SELECT returns.*
                        FROM returns
                        JOIN orders ON orders.id = returns.order_id
                        JOIN products ON products.id = orders.product_id
                        WHERE products.seller_id = ?
                        ORDER BY returns.created_at DESC, returns.id DESC
                        """,
                        (user["id"],),
                    )
                ]
            else:
                rows = [row_to_dict(row) for row in con.execute("SELECT * FROM returns ORDER BY created_at DESC, id DESC")]
        send_json(self, 200, {"returns": rows})

    def get_wallet(self):
        user = self.require_user()
        if user["role"] not in ("seller", "admin"):
            raise PermissionError("Seller or admin access required")
        with connect() as con:
            sync_wallet_settlements(con)
            if user and user["role"] == "seller":
                rows = [
                    row_to_dict(row)
                    for row in con.execute(
                        """
                        SELECT wallet.*, users.shop_name, users.name AS seller_name, users.identity_type, users.identity_number,
                               users.bank_name, users.bank_account_name, users.bank_account_number,
                               orders.order_status, orders.payment_status, orders.escrow_status
                        FROM wallet
                        LEFT JOIN users ON users.id = wallet.seller_id
                        LEFT JOIN orders ON orders.id = wallet.order_id
                        WHERE wallet.seller_id = ? AND wallet.order_id > 0
                        ORDER BY wallet.created_at DESC, wallet.id DESC
                        """,
                        (user["id"],),
                    )
                ]
            elif user and user["role"] == "admin":
                rows = wallet_rows(con)
            else:
                rows = [row_to_dict(row) for row in con.execute("SELECT * FROM wallet WHERE order_id > 0 ORDER BY created_at DESC, id DESC")]
        for row in rows:
            ready, reason = payout_readiness({
                "name": row.get("seller_name", ""),
                "identity_type": row.get("identity_type", ""),
                "identity_number": row.get("identity_number", ""),
                "bank_name": row.get("bank_name", ""),
                "bank_account_name": row.get("bank_account_name", ""),
                "bank_account_number": row.get("bank_account_number", ""),
            })
            row["payout_ready"] = ready
            row["payout_ready_note"] = reason
        summary = wallet_summary(rows)
        send_json(self, 200, {"wallet": rows, "summary": summary})

    def create_return(self, data, user):
        buyer_id = user["id"] if user and user["role"] == "buyer" else 1
        buyer_name = user["name"] if user else "Buyer"
        order_id = int(data["order_id"])
        with connect() as con:
            order = con.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            if not order:
                raise ValueError("Order not found")
            if user and user["role"] == "buyer" and int(order["buyer_id"]) != int(user["id"]):
                raise PermissionError("Buyer cannot return another buyer order")
            if order["payment_status"] != "paid":
                raise ValueError("Only paid orders can request return/refund")
            if order["order_status"] not in ("delivered", "completed"):
                raise ValueError("Return/refund opens after delivery")
            deadline = int(order["return_deadline_at"] or 0)
            if deadline and now() > deadline:
                raise ValueError("Return/refund deadline has passed")
            con.execute(
                """
                INSERT INTO returns
                (buyer_id, order_id, buyer_name, reason, request_type, status, evidence_url, seller_response, dispute_status, created_at)
                VALUES (?, ?, ?, ?, ?, 'requested', ?, '', 'open', ?)
                """,
                (buyer_id, order_id, buyer_name, data.get("reason", ""), data.get("request_type", "Return/Refund"), data.get("evidence_url", ""), now()),
            )
            con.execute("UPDATE orders SET escrow_status = 'dispute_hold' WHERE id = ?", (order_id,))
            ctx = order_context(con, order_id)
            if ctx:
                create_notification(con, "buyer", buyer_id, f"Return request submitted for PM-{order_id}", "Your request is waiting for seller/admin review.", "return", "returns.html")
                create_notification(con, "seller", ctx["seller_id"], f"Return request for PM-{order_id}", data.get("reason", "Buyer requested return/refund."), "return", "returns.html")
                notify_admins(con, f"Return request PM-{order_id}", f"Buyer reason: {data.get('reason', '')}", "return", "returns.html")
        send_json(self, 201, {"ok": True})

    def seller_respond_return(self, data):
        user = self.require_user("seller")
        return_id = int(data["return_id"])
        response = data.get("seller_response", "").strip()
        if not response:
            raise ValueError("Seller response is required")
        with connect() as con:
            row = con.execute(
                """
                SELECT returns.id, returns.status, returns.dispute_status
                FROM returns
                JOIN orders ON orders.id = returns.order_id
                JOIN products ON products.id = orders.product_id
                WHERE returns.id = ? AND products.seller_id = ?
                """,
                (return_id, user["id"]),
            ).fetchone()
            if not row:
                raise PermissionError("Seller cannot respond to another seller return")
            if row["status"] == "refunded" or row["dispute_status"] == "closed":
                raise ValueError("This return is closed; seller responses are locked")
            con.execute(
                "UPDATE returns SET seller_response = ?, dispute_status = 'seller_responded' WHERE id = ?",
                (response, return_id),
            )
            row = con.execute("SELECT order_id, buyer_id FROM returns WHERE id = ?", (return_id,)).fetchone()
            if row:
                create_notification(con, "buyer", row["buyer_id"], f"Seller responded to return PM-{row['order_id']}", response, "return", "returns.html")
                notify_admins(con, f"Seller responded to return #{return_id}", response, "return", "returns.html")
        send_json(self, 200, {"ok": True, "seller_response": response, "dispute_status": "seller_responded"})

    def checkout(self, data):
        user = self.require_user("buyer")
        transfer = data.get("payment_method") == "Bank Transfer"
        arrival = data.get("payment_method") == "Pay on Arrival" and data.get("logistics_method") == "PM Express"
        if not transfer and not arrival and (data.get("payment_method") != "Cash Pickup" or delivery.METHODS.get(data.get("logistics_method")) != "pickup"):
            raise ValueError("Use the payment gateway for delivery orders. Cash payment is for pickup only.")
        buyer_id = user["id"]
        buyer_name = user["name"]
        with connect() as con:
            if (transfer or arrival) and not USE_POSTGRES:
                con.execute('BEGIN IMMEDIATE')
            if arrival and USE_POSTGRES:
                con.execute('SELECT id FROM users WHERE id=? FOR UPDATE', (buyer_id,)).fetchone()
            product, qty, address, payment_method, buyer_phone = self.validate_checkout_payload(con, data, user)
            if transfer and product['selling_mode'] not in ('bulk', 'factory'):
                raise ValueError('Bank transfer is available for bulk listings and Factory Direct only')
            if product['selling_mode'] in ('bulk', 'factory') and not transfer:
                raise ValueError('All bulk orders and Factory Direct orders require direct bank transfer to TANITOOLUWA VENTURES at Public Bank')
            fee, delivery_details = delivery.consume(con, user, product, qty, data)
            if arrival:
                cod = cod_policy.eligibility(con, user, product, data, float(product['price']) * qty + fee)
                if not cod['eligible']:
                    raise ValueError(cod['reason'])
            subtotal = float(product["price"]) * qty
            discount, voucher_code = campaign_discount(con, product["seller_id"], data.get("voucher_code", ""), subtotal)
            if voucher_code and str(data.get("voucher_code", "")).strip() and str(voucher_code).lower() != str(data.get("voucher_code", "")).strip().lower():
                voucher_code = data.get("voucher_code", "")
            total = max(subtotal + fee - discount, 0)
            tracking = "" if arrival or transfer else f"PM{now()}{product['id']}"
            awb = "" if arrival or transfer else f"AWB-{tracking}-{data.get('logistics_method', product['shipping_type']).replace(' ', '-')}"
            payment_status = "unpaid"
            order_status = "placed" if arrival else "pending_payment"
            escrow_status = "pending"
            payment_proof_url = "" if transfer else data.get("payment_proof_url", "")
            payment_reference = "" if transfer else data.get("payment_reference", "")
            if voucher_code:
                payment_reference = f"{payment_reference} Voucher:{voucher_code} Discount:{discount}".strip()
            cur = con.execute(
                """
                INSERT INTO orders
                (buyer_id, buyer_name, product_id, quantity, variant, address, total, logistics_method, logistics_fee, payment_method, payment_status, payment_reference, payment_url, payment_proof_url, order_status, escrow_status, tracking_no, awb_label, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (buyer_id, buyer_name, product["id"], qty, data.get("variant", ""), address, total, data.get("logistics_method", product["shipping_type"]), fee, payment_method, payment_status, payment_reference, data.get("payment_url", ""), payment_proof_url, order_status, escrow_status, tracking, awb, now()),
            )
            self.attach_delivery(con, cur.lastrowid, delivery_details)
            # Preserve the purchased order type and agreed wholesale rate after listing edits.
            con.execute("UPDATE orders SET order_type=?, agreed_commission_rate=? WHERE id=?",
                        (product['selling_mode'], 3.0 if product['selling_mode'] == 'factory' else 5.0 if transfer else None, cur.lastrowid))
            if transfer:
                prefix = 'FACTORY' if product['selling_mode'] == 'factory' else 'BULK'
                payment_reference = f"PM-{prefix}-{cur.lastrowid}-{secrets.token_hex(3).upper()}"
                con.execute("UPDATE orders SET payment_reference=?, payment_url='' WHERE id=?", (payment_reference, cur.lastrowid))
                create_notification(con, 'buyer', buyer_id, f'Bank transfer order PM-{cur.lastrowid}',
                                    'Awaiting Public Bank transfer and admin confirmation.', 'payment', f'bank-transfer.html?id={cur.lastrowid}')
                notify_admins(con, f'{prefix.title()} transfer order PM-{cur.lastrowid}',
                              f'{payment_reference}: RM{total:.2f}. Confirm receipt in Public Bank before approving.', 'payment', 'payments.html')
            if arrival:
                create_notification(con, "seller", product["seller_id"], f"PM Express order PM-{cur.lastrowid}",
                                    "Pay on Arrival order received. Prepare for a PM rider; payment has not been collected.", "order", "orders.html")
            if payment_status == "paid":
                if USE_POSTGRES:
                    con.execute("UPDATE products SET stock = GREATEST(stock - ?, 0), sold = sold + ? WHERE id = ?", (qty, qty, product["id"]))
                else:
                    con.execute("UPDATE products SET stock = MAX(stock - ?, 0), sold = sold + ? WHERE id = ?", (qty, qty, product["id"]))
        send_json(self, 201, {"id": cur.lastrowid, "total": total, "discount": discount, "voucher_code": voucher_code, "tracking_no": tracking, "escrow_status": escrow_status, "payment_status": payment_status, "payment_reference": payment_reference})

    def bank_transfer_details(self, query):
        user = self.require_user('buyer')
        order_id = int((query.get('order_id') or ['0'])[0])
        with connect() as con:
            order = con.execute("SELECT id, total, payment_reference, payment_status, order_status, payment_review_note, order_type FROM orders WHERE id=? AND buyer_id=? AND payment_method='Bank Transfer'", (order_id, user['id'])).fetchone()
            if not order:
                raise PermissionError('Bank transfer order not found')
        send_json(self, 200, {'order': dict(order), 'bank': {'name': 'Public Bank Berhad', 'account_name': 'TANITOOLUWA VENTURES', 'account_number': '3248827222'}})

    def bank_transfer_notify(self, data):
        user = self.require_user('buyer')
        order_id = int(data.get('order_id') or 0)
        reference = str(data.get('sender_reference') or '').strip()
        if not reference or len(reference) > 160:
            raise ValueError('Enter your bank transaction reference (up to 160 characters)')
        with connect() as con:
            if not USE_POSTGRES:
                con.execute('BEGIN IMMEDIATE')
            order = con.execute("SELECT * FROM orders WHERE id=? AND buyer_id=? AND payment_method='Bank Transfer'" + (' FOR UPDATE' if USE_POSTGRES else ''), (order_id, user['id'])).fetchone()
            if not order:
                raise PermissionError('Bank transfer order not found')
            if order['order_status'] != 'pending_payment' or order['payment_status'] == 'paid':
                raise ValueError('This order is closed for payment submissions')
            con.execute("UPDATE orders SET payment_status='pending_review', payment_review_note=?, status_updated_at=? WHERE id=?", ('Buyer supplied reference (unverified): ' + reference, now(), order_id))
            notify_admins(con, f'Check Public Bank deposit for PM-{order_id}',
                          f"{order['payment_reference']}: RM{order['total']:.2f}. Buyer reference: {reference}. Verify the bank deposit before approval.", 'payment', 'payments.html')
        send_json(self, 200, {'ok': True, 'payment_status': 'pending_review'})

    def validate_checkout_payload(self, con, data, user):
        if not user or user.get("role") != "buyer":
            raise PermissionError("Buyer login is required before checkout")
        if not data.get("product_id"):
            raise ValueError("Product is required")
        product = con.execute("SELECT * FROM products WHERE id = ?" + (" FOR UPDATE" if USE_POSTGRES else ""), (int(data["product_id"]),)).fetchone()
        if not product:
            raise ValueError("Product not found")
        self.require_shop_open(con, product)
        selected = branches.resolve(con, product, data.get('branch_id'), USE_POSTGRES)
        if selected:
            product = {**dict(product), 'price': selected['price']}
        if data.get('expected_unit_price') is not None:
            try:
                expected = Decimal(str(data['expected_unit_price']))
                if not expected.is_finite() or expected != Decimal(str(product['price'])):
                    raise ValueError()
            except (InvalidOperation, ValueError):
                raise ValueError('Product or branch price changed. Refresh checkout before paying.') from None
        raw_qty = data.get("quantity", 1)
        try:
            number = float(raw_qty)
            if isinstance(raw_qty, bool) or not math.isfinite(number) or not number.is_integer():
                raise ValueError()
            qty = int(number)
        except (TypeError, ValueError, OverflowError):
            raise ValueError("Quantity must be a whole number") from None
        if qty < 1:
            raise ValueError("Quantity must be at least 1")
        minimum = max({'bulk': 10, 'factory': 500}.get(product['selling_mode'], 1), int(product['minimum_order']))
        if qty < minimum:
            raise ValueError(f"Minimum order is {minimum} units")
        reserved = con.execute("""SELECT COALESCE(SUM(quantity),0) AS qty FROM orders
            WHERE product_id=? AND ((payment_method='Pay on Arrival' AND logistics_method='PM Express' AND payment_status='unpaid')
            OR (payment_method='Bank Transfer' AND payment_status<>'paid')) AND order_status<>'cancelled'""", (product['id'],)).fetchone()['qty']
        available = max(0, int(product['stock'] or 0) - int(reserved))
        if qty > available:
            raise ValueError(f"Only {available} item(s) available")
        address = str(data.get("address") or user.get("address") or "").strip()
        if not address:
            raise ValueError("Delivery address is required")
        buyer_phone = str(data.get("buyer_phone") or user.get("phone") or "").strip()
        if not buyer_phone:
            raise ValueError("Buyer phone number is required")
        payment_method = str(data.get("payment_method") or "").strip()
        if not payment_method:
            raise ValueError("Payment method is required")
        return product, qty, address, payment_method, buyer_phone

    def create_toyyibpay_payment(self, data):
        return send_json(self, 503, {'error': 'Legacy ToyyibPay payments are disabled. Use the configured Billplz checkout.'})

    def payment_options(self):
        try:
            key, collection, _ = billplz_profile(new_bill=True)
            available = bool(key and collection)
            card = available and bool(BILLPLZ_CARD_API_KEY and BILLPLZ_CARD_COLLECTION_ID)
        except ValueError:
            available, card = False, False
        send_json(self, 200, {'online': {'available': available, 'card': card}})


    def create_billplz_payment(self, data):
        profile_key, profile_collection, _ = billplz_profile(new_bill=True)
        if not profile_key or not profile_collection:
            raise PermissionError("Set BILLPLZ_API_KEY and BILLPLZ_COLLECTION_ID in Render before accepting Billplz payments.")
        user = self.require_user("buyer")
        buyer_id = user["id"]
        buyer_name = user["name"]
        buyer_email = data.get("buyer_email") or user.get("email", "")
        with connect() as con:
            product, qty, address, payment_method, buyer_phone = self.validate_checkout_payload(con, data, user)
            if product['selling_mode'] in ('bulk', 'factory'):
                raise ValueError('Bulk orders must use the Public Bank transfer checkout, not Billplz; this also applies to Factory Direct')
            fee, delivery_details = delivery.consume(con, user, product, qty, data)
            subtotal = float(product["price"]) * qty
            discount, voucher_code = campaign_discount(con, product["seller_id"], data.get("voucher_code", ""), subtotal)
            total = max(subtotal + fee - discount, 0)
            tracking = f"PM{now()}{product['id']}"
            awb = f"AWB-{tracking}-{data.get('logistics_method', product['shipping_type']).replace(' ', '-')}"
            cur = con.execute(
                """
                INSERT INTO orders
                (buyer_id, buyer_name, product_id, quantity, variant, address, total, logistics_method, logistics_fee, payment_method, payment_status, payment_reference, payment_url, order_status, escrow_status, tracking_no, awb_label, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Billplz', 'unpaid', '', '', 'pending_payment', 'pending', ?, ?, ?)
                """,
                (buyer_id, buyer_name, product["id"], qty, data.get("variant", ""), address, total, data.get("logistics_method", product["shipping_type"]), fee, tracking, awb, now()),
            )
            order_id = cur.lastrowid
            self.attach_delivery(con, order_id, delivery_details)

        payload = {
            "collection_id": profile_collection,
            "email": buyer_email,
            "mobile": buyer_phone,
            "name": buyer_name,
            "amount": str(int(round(total * 100))),
            "description": clean_toyyib_text(f"PasarMalam Order {order_id}", 200),
            "callback_url": f"{PUBLIC_BASE_URL}/api/payments/billplz/callback",
            "redirect_url": f"{BUYER_APP_URL}/payment.html?provider=billplz",
            "reference_1_label": "Order ID",
            "reference_1": str(order_id),
        }
        response = post_billplz("/api/v3/bills", payload, api_key=profile_key)
        bill_id = response.get("id", "")
        checkout_url = response.get("url", "")
        if not bill_id or not checkout_url:
            raise ValueError(f"Billplz did not return payment URL: {response}")
        with connect() as con:
            con.execute("UPDATE orders SET payment_reference = ?, payment_url = ? WHERE id = ?", (bill_id, checkout_url, order_id))
            con.execute(
                "INSERT INTO payments (order_id, provider, bill_code, amount, status, checkout_url, raw_response, created_at, updated_at) VALUES (?, 'Billplz', ?, ?, 'pending', ?, ?, ?, ?)",
                (order_id, bill_id, total, checkout_url, json.dumps(response), now(), now()),
            )
        send_json(self, 201, {"ok": True, "order_id": order_id, "bill_code": bill_id, "checkout_url": checkout_url, "total": total, "discount": discount, "voucher_code": voucher_code})

    def toyyibpay_callback(self, data):
        return send_json(self, 503, {'error': 'Legacy ToyyibPay payments are disabled. Use the configured Billplz checkout.'})

    def toyyibpay_return(self, query):
        return send_json(self, 503, {'error': 'Legacy ToyyibPay payments are disabled. Use the configured Billplz checkout.'})

    def toyyibpay_status(self, query):
        return send_json(self, 503, {'error': 'Legacy ToyyibPay payments are disabled. Use the configured Billplz checkout.'})

    def resolve_payment_order_id(self, external_order_id="", bill_code=""):
        try:
            order_id = int(str(external_order_id or "0") or "0")
        except ValueError:
            order_id = 0
        if order_id:
            return order_id
        if not bill_code:
            return 0
        with connect() as con:
            order = con.execute("SELECT order_id FROM payments WHERE bill_code = ? ORDER BY id DESC LIMIT 1", (bill_code,)).fetchone()
        return int(order["order_id"]) if order else 0

    def apply_payment_status(self, order_id, status, bill_code, refno, raw):
        label = payment_status_label(status)
        order_status = "placed" if label == "paid" else "pending_payment"
        escrow_status = "holding" if label == "paid" else "pending"
        with connect() as con:
            if not USE_POSTGRES:
                con.execute('BEGIN IMMEDIATE')
            order = con.execute("SELECT * FROM orders WHERE id = ?" + (' FOR UPDATE' if USE_POSTGRES else ''), (order_id,)).fetchone()
            if not order:
                raise ValueError("Order not found")
            if con.execute('SELECT id FROM redacted_orders WHERE id=?', (order_id,)).fetchone():
                # Late callbacks must not restore deleted personal data or reopen escrow.
                if label != order['payment_status']:
                    notify_admins(con, f'Financial review required for PM-{order_id}',
                                  'Gateway status changed after account-data erasure. Review the provider; no personal payload was retained.',
                                  'payment', 'payments.html')
                return
            was_paid = order["payment_status"] == "paid"
            if was_paid or order['order_status'] in ('cancelled', 'completed'):
                if label == 'paid' and not was_paid:
                    notify_admins(con, f'Late payment review for PM-{order_id}',
                                  'Gateway reports a payment on a closed order. Review and refund or reconcile manually; fulfilment was not reopened.', 'payment', 'payments.html')
                return
            con.execute("UPDATE orders SET payment_status = ?, order_status = ?, escrow_status = ?, payment_reference = ?, status_updated_at = ? WHERE id = ?", (label, order_status, escrow_status, bill_code or order["payment_reference"], now(), order_id))
            con.execute("UPDATE payments SET status = ?, bill_code = ?, raw_response = ?, updated_at = ? WHERE order_id = ?", (label, bill_code, json.dumps(raw), now(), order_id))
            if label == "paid" and not was_paid:
                qty = int(order["quantity"])
                if USE_POSTGRES:
                    con.execute("UPDATE products SET stock = GREATEST(stock - ?, 0), sold = sold + ? WHERE id = ?", (qty, qty, order["product_id"]))
                else:
                    con.execute("UPDATE products SET stock = MAX(stock - ?, 0), sold = sold + ? WHERE id = ?", (qty, qty, order["product_id"]))
                ctx = order_context(con, order_id)
                if ctx:
                    create_notification(con, "buyer", ctx["buyer_id"], f"Payment received for PM-{order_id}", "Your payment is confirmed. The seller can now prepare your order.", "payment", f"orders.html")
                    create_notification(con, "seller", ctx["seller_id"], f"New paid order PM-{order_id}", f"Prepare {ctx.get('product_name') or 'the item'} for the buyer.", "order", f"orders.html")
                    notify_admins(con, f"Paid order PM-{order_id}", f"Bill payment confirmed for RM{as_float(ctx['total']):.2f}.", "payment", "orders.html")

    def billplz_callback(self, data):
        bill_id = str(data.get("id", data.get("billplz[id]", "")))
        with connect() as con:
            payment = con.execute("SELECT raw_response FROM payments WHERE provider='Billplz' AND bill_code=?", (bill_id,)).fetchone()
        if not payment:
            raise ValueError('Bill does not match the order')
        _, _, signature_key = billplz_profile(payment['raw_response'])
        if signature_key:
            if not verify_billplz_signature(data, signature_key):
                raise PermissionError("Invalid Billplz callback signature")
        self.verify_billplz_bill(bill_id)
        send_json(self, 200, {"ok": True})

    def verify_billplz_bill(self, bill_id, user=None, requested_order_id=0):
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', str(bill_id)):
            raise ValueError('Invalid bill reference')
        with connect() as con:
            row = con.execute("SELECT o.*,p.raw_response AS gateway_response FROM payments p JOIN orders o ON o.id=p.order_id WHERE p.provider='Billplz' AND p.bill_code=?", (bill_id,)).fetchone()
        if not row or (requested_order_id and int(row['id']) != int(requested_order_id)):
            raise ValueError('Bill does not match the order')
        if user and user['role'] != 'admin' and (user['role'] != 'buyer' or row['buyer_id'] != user['id']):
            raise PermissionError('This payment belongs to another account')
        profile_key, profile_collection, _ = billplz_profile(row['gateway_response'])
        if not profile_key or not profile_collection:
            raise ValueError('Payment verification is temporarily unavailable')
        result = get_billplz('/api/v3/bills/' + urllib.parse.quote(bill_id), api_key=profile_key)
        expected = (Decimal(str(row['total'])) * 100).quantize(Decimal('1'))
        if str(result.get('id')) != bill_id or str(result.get('collection_id')) != profile_collection:
            raise ValueError('Provider bill identity does not match')
        if Decimal(str(result.get('amount', -1))) != expected:
            raise ValueError('Provider bill amount does not match the order')
        paid = result.get('paid') is True or str(result.get('paid')).lower() == 'true'
        if paid and Decimal(str(result.get('paid_amount', -1))) != expected:
            raise ValueError('Provider paid amount does not match the order')
        safe = {k: result.get(k) for k in ('id', 'collection_id', 'paid', 'state', 'amount', 'paid_amount')}
        self.apply_payment_status(row['id'], '1' if paid else '2', bill_id, '', safe)
        return row['id'], safe

    def billplz_return(self, query):
        bill_id = (query.get("billplz[id]") or query.get("id") or [""])[0]
        order_id, result = self.verify_billplz_bill(bill_id)
        send_json(self, 200, {"ok": True, "order_id": order_id, "status": "paid" if result['paid'] is True or str(result['paid']).lower() == 'true' else 'pending'})

    def billplz_status(self, query):
        user = self.require_user()
        bill_id = (query.get("billplz[id]") or query.get("id") or query.get("billcode") or [""])[0]
        requested_id = int((query.get('order_id') or ['0'])[0] or 0)
        if not bill_id:
            with connect() as con:
                payment = con.execute("SELECT bill_code FROM payments WHERE order_id=? AND provider='Billplz' ORDER BY id DESC LIMIT 1", (requested_id,)).fetchone()
            bill_id = payment['bill_code'] if payment else ''
        order_id, raw = self.verify_billplz_bill(bill_id, user, requested_id)
        with connect() as con:
            order = con.execute("SELECT id, payment_status, order_status, escrow_status, payment_reference, payment_url FROM orders WHERE id = ?", (order_id,)).fetchone()
        if not order:
            raise ValueError("Order not found")
        send_json(self, 200, {"ok": True, "order": row_to_dict(order), "gateway": raw})

    def update_order_status(self, data):
        user = self.current_user()
        if not user or user["role"] not in ("seller", "admin"):
            raise PermissionError("Seller or admin login is required to update order status")
        if user["role"] == "seller":
            if data.get("order_status") == "completed":
                raise PermissionError("Order completion and escrow release require platform approval")
            data = {key: value for key, value in data.items() if key not in
                    ("escrow_status", "return_window_days", "escrow_release_days", "awb_label")}
        aliases = {
            "placed": "to_pack",
            "paid": "to_pack",
            "packed": "to_pack",
            "to_pack": "to_pack",
            "shipped": "shipped",
            "delivered": "delivered",
            "completed": "completed",
            "cancelled": "cancelled",
        }
        status = aliases.get(str(data["order_status"]).strip().lower())
        if not status:
            raise ValueError("Invalid order status")
        status_now = now()
        return_window_days = int(data.get("return_window_days", 15))
        escrow_release_days = int(data.get("escrow_release_days", 15))
        delivered_at = 0
        completed_at = 0
        return_deadline_at = 0
        escrow_release_at = 0
        escrow = data.get("escrow_status", "holding")
        if status == "delivered":
            delivered_at = status_now
            return_deadline_at = status_now + return_window_days * 86400
            escrow_release_at = status_now + escrow_release_days * 86400
            escrow = "holding"
        elif status == "completed":
            completed_at = status_now
            escrow = "released"
        elif status == "cancelled":
            escrow = "cancelled"
        with connect() as con:
            order = con.execute("SELECT * FROM orders WHERE id = ?", (int(data["order_id"]),)).fetchone()
            if not order:
                raise ValueError("Order not found")
            arrival = order["payment_method"] == "Pay on Arrival" and order["logistics_method"] == "PM Express" and order["payment_status"] == "unpaid"
            if order["payment_status"] != "paid" and status != "cancelled" and not (arrival and status in ("to_pack", "shipped", "delivered")):
                raise ValueError("Only paid orders can move to fulfillment")
            if arrival and status != "cancelled":
                escrow = "pending"
            if user["role"] == "seller":
                current = aliases.get(order["order_status"], "to_pack")
                allowed = {"to_pack": {"to_pack", "shipped", "cancelled"},
                           "shipped": {"shipped", "delivered"}, "delivered": {"delivered"}}
                if status not in allowed.get(current, set()):
                    raise ValueError("This order cannot move to the requested status")
                escrow = order["escrow_status"] or "holding"
                if status == "cancelled":
                    escrow = "cancelled"
            if user and user["role"] == "seller":
                row = con.execute(
                    """
                    SELECT orders.id
                    FROM orders JOIN products ON products.id = orders.product_id
                    WHERE orders.id = ? AND products.seller_id = ?
                    """,
                    (int(data["order_id"]), user["id"]),
                ).fetchone()
                if not row:
                    raise PermissionError("Seller cannot update another seller order")
            delivered_at = int(order["delivered_at"] or 0) or delivered_at
            completed_at = int(order["completed_at"] or 0) or completed_at
            return_deadline_at = int(order["return_deadline_at"] or 0) or return_deadline_at
            escrow_release_at = int(order["escrow_release_at"] or 0) or escrow_release_at
            tracking_no = data.get("tracking_no", order["tracking_no"] or "")
            awb_label = data.get("awb_label", order["awb_label"] or "")
            con.execute(
                "UPDATE orders SET order_status = ?, escrow_status = ?, status_updated_at = ?, delivered_at = ?, completed_at = ?, return_deadline_at = ?, escrow_release_at = ?, tracking_no = ?, awb_label = ? WHERE id = ?",
                (status, escrow, status_now, delivered_at, completed_at, return_deadline_at, escrow_release_at, tracking_no, awb_label, int(data["order_id"])),
            )
            sync_wallet_settlements(con)
            updated = con.execute("SELECT id, order_status, escrow_status, tracking_no, awb_label, return_deadline_at, escrow_release_at FROM orders WHERE id = ?", (int(data["order_id"]),)).fetchone()
            ctx = order_context(con, int(data["order_id"]))
            if ctx:
                create_notification(con, "buyer", ctx["buyer_id"], f"Order PM-{ctx['id']} {status}", f"Tracking: {tracking_no or 'not added yet'}.", "order", "orders.html")
                if status == "delivered":
                    notify_admins(con, f"Order PM-{ctx['id']} delivered", "Return/refund window and escrow countdown are now active.", "order", "orders.html")
                elif status == "completed":
                    notify_admins(con, f"Order PM-{ctx['id']} completed", "Seller settlement can be reviewed.", "wallet", "wallet.html")
        send_json(self, 200, {"ok": True, "order": row_to_dict(updated)})

    def awb(self, data):
        user = self.require_user("seller")
        with connect() as con:
            order = con.execute("SELECT o.payment_status, o.order_status, p.seller_id FROM orders o JOIN products p ON p.id=o.product_id WHERE o.id=?", (int(data.get("order_id", 0)),)).fetchone()
            if not order or (user["role"] != "admin" and order["seller_id"] != user["id"]):
                raise PermissionError("Order does not belong to this shop")
            if order["payment_status"] != "paid" or order["order_status"] == "cancelled":
                raise ValueError("Only paid, non-cancelled orders can have a shipping label")
        send_json(self, 503, {"error": "Courier label generation is not connected. Arrange delivery with the courier and enter its real tracking reference in the order. No courier has been booked."})

    def get_logistics_rates(self):
        rows = [
            {"method": "In-Store Pickup", "fee": 0, "eta": "Tonight", "tracking": False, "provider": "Seller"},
            {"method": "Lalamove Instant", "fee": None, "eta": "Live quote at checkout", "tracking": True, "provider": "Lalamove"},
            {"method": "Lalamove Scheduled", "fee": None, "eta": "Live quote at checkout", "tracking": True, "provider": "Lalamove"},
        ]
        send_json(self, 200, {"rates": rows})

    def public_settings(self):
        allowed = ("payment_bank_name", "payment_account_name", "payment_account_number", "payment_support_phone", "payment_duitnow_note", "payment_tng_note")
        with connect() as con:
            rows = [row_to_dict(row) for row in con.execute("SELECT key, value FROM admin_settings WHERE key IN (?, ?, ?, ?, ?, ?)", allowed)]
        send_json(self, 200, {"settings": {row["key"]: row["value"] for row in rows}})

    def get_metrics(self):
        seller = self.require_user("seller")
        with connect() as con:
            orders = con.execute("SELECT COUNT(*) AS c, COALESCE(SUM(CASE WHEN o.payment_status='paid' AND o.order_status<>'cancelled' THEN o.total ELSE 0 END),0) AS total FROM orders o JOIN products p ON p.id=o.product_id WHERE p.seller_id=?", (seller["id"],)).fetchone()
            reviews = con.execute("SELECT COALESCE(AVG(rating),0) AS rating FROM reviews WHERE seller_id=?", (seller["id"],)).fetchone()
            products = con.execute("SELECT COUNT(*) AS c FROM products WHERE seller_id=?", (seller["id"],)).fetchone()
        send_json(
            self,
            200,
            {
                "live_products": products["c"],
                "orders": orders["c"],
                "sales": round(as_float(orders["total"]), 2),
                "response_rate": None,
                "late_shipment_rate": None,
                "cancellation_rate": None,
                "rating": round(as_float(reviews["rating"]), 1),
            },
        )

    def admin_users(self):
        self.require_user("admin")
        with connect() as con:
            rows = [row_to_dict(row) for row in con.execute("SELECT id, role, name, phone, email, address, shop_name, identity_type, identity_number, business_type, ssm_number, ssm_document_url, business_verification_status, business_verification_submitted_at, bank_name, bank_account_name, bank_account_number, status, seller_status, created_at FROM users ORDER BY created_at DESC, id DESC")]
        send_json(self, 200, {"users": rows})

    def admin_sellers(self):
        self.require_user("admin")
        with connect() as con:
            rows = [row_to_dict(row) for row in con.execute("SELECT id, role, name, phone, email, address, shop_name, identity_type, identity_number, business_type, ssm_number, ssm_document_url, business_verification_status, business_verification_submitted_at, bank_name, bank_account_name, bank_account_number, status, seller_status, created_at FROM users WHERE role = 'seller' ORDER BY created_at DESC, id DESC")]
        send_json(self, 200, {"sellers": rows})

    def admin_products(self):
        self.require_user("admin")
        with connect() as con:
            rows = [row_to_dict(row) for row in con.execute("SELECT * FROM products ORDER BY created_at DESC, id DESC")]
        for row in rows:
            row["images"] = json.loads(row.get("images") or "[]")
            row["variants"] = json.loads(row.get("variants") or "[]")
        send_json(self, 200, {"products": rows})

    def admin_orders(self):
        self.require_user("admin")
        with connect() as con:
            rows = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT orders.*, products.name AS product_name, products.shop AS seller_shop, products.seller_id
                    FROM orders JOIN products ON products.id = orders.product_id
                    ORDER BY orders.created_at DESC, orders.id DESC
                    """
                )
            ]
        send_json(self, 200, {"orders": rows})

    def admin_payments(self):
        self.require_user("admin")
        with connect() as con:
            rows = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT orders.id AS order_id, orders.buyer_name, orders.total, orders.payment_method,
                           orders.payment_status, orders.payment_reference, orders.payment_url,
                           orders.payment_proof_url, orders.payment_review_note, orders.payment_reviewed_at,
                           orders.order_status, orders.escrow_status, orders.created_at,
                           products.name AS product_name, products.shop AS seller_shop,
                           payments.provider, payments.bill_code, payments.amount AS gateway_amount,
                           payments.status AS gateway_status, payments.checkout_url,
                           payments.created_at AS payment_created_at, payments.updated_at AS payment_updated_at
                    FROM orders
                    JOIN products ON products.id = orders.product_id
                    LEFT JOIN payments ON payments.order_id = orders.id
                    ORDER BY orders.created_at DESC, orders.id DESC
                    LIMIT 200
                    """
                )
            ]
        summary = {"paid": 0, "unpaid": 0, "pending_review": 0, "rejected": 0, "pending_payment": 0, "mismatch": 0}
        for row in rows:
            status = row.get("payment_status") or "unpaid"
            summary[status] = summary.get(status, 0) + 1
            issues = []
            if status == "paid" and row.get("order_status") == "pending_payment":
                issues.append("paid order still pending")
            if row.get("gateway_status") and row.get("gateway_status") != status:
                issues.append("gateway/order status mismatch")
            if status == "paid" and row.get("escrow_status") in ("pending", ""):
                issues.append("paid order escrow not holding")
            row["reconciliation_issues"] = issues
            if issues:
                summary["mismatch"] += 1
        send_json(self, 200, {"payments": rows, "summary": summary})

    def admin_returns(self):
        self.require_user("admin")
        with connect() as con:
            rows = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT returns.*, orders.product_id, products.name AS product_name, products.shop AS seller_shop
                    FROM returns
                    LEFT JOIN orders ON orders.id = returns.order_id
                    LEFT JOIN products ON products.id = orders.product_id
                    ORDER BY returns.created_at DESC, returns.id DESC
                    """
                )
            ]
        send_json(self, 200, {"returns": rows})

    def admin_metrics(self):
        self.require_user("admin")
        with connect() as con:
            users = con.execute("SELECT COUNT(*) AS c FROM users").fetchone()
            sellers = con.execute("SELECT COUNT(*) AS c FROM users WHERE role = 'seller'").fetchone()
            buyers = con.execute("SELECT COUNT(*) AS c FROM users WHERE role = 'buyer'").fetchone()
            products = con.execute("SELECT COUNT(*) AS c FROM products").fetchone()
            orders = con.execute("SELECT COUNT(*) AS c, COALESCE(SUM(total),0) AS total FROM orders").fetchone()
            returns = con.execute("SELECT COUNT(*) AS c FROM returns").fetchone()
            campaigns = con.execute("SELECT COUNT(*) AS c FROM campaigns").fetchone()
        send_json(
            self,
            200,
            {
                "users": users["c"],
                "buyers": buyers["c"],
                "sellers": sellers["c"],
                "products": products["c"],
                "orders": orders["c"],
                "sales": round(as_float(orders["total"]), 2),
                "returns": returns["c"],
                "campaigns": campaigns["c"],
            },
        )

    def admin_analytics(self):
        self.require_user("admin")
        with connect() as con:
            order_status = [row_to_dict(row) for row in con.execute("SELECT order_status, COUNT(*) AS count, COALESCE(SUM(total),0) AS sales FROM orders GROUP BY order_status ORDER BY count DESC")]
            product_categories = [row_to_dict(row) for row in con.execute("SELECT category, COUNT(*) AS count, COALESCE(SUM(sold),0) AS sold FROM products GROUP BY category ORDER BY count DESC")]
            seller_rank = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT products.seller_id, products.shop, COUNT(orders.id) AS orders, COALESCE(SUM(orders.total),0) AS sales
                    FROM products LEFT JOIN orders ON orders.product_id = products.id
                    GROUP BY products.seller_id, products.shop
                    ORDER BY sales DESC, orders DESC
                    LIMIT 10
                    """
                )
            ]
            return_rate = con.execute("SELECT COUNT(*) AS returns FROM returns").fetchone()
            orders = con.execute("SELECT COUNT(*) AS orders FROM orders").fetchone()
        send_json(self, 200, {"order_status": order_status, "product_categories": product_categories, "seller_rank": seller_rank, "return_rate": round((return_rate["returns"] / max(orders["orders"], 1)) * 100, 1)})

    def admin_risk(self):
        self.require_user("admin")
        cutoff = now() - (24 * 60 * 60)
        with connect() as con:
            high_value_orders = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT orders.id, orders.buyer_name, orders.total, orders.payment_status, orders.order_status,
                           orders.escrow_status, orders.created_at, products.name AS product_name, products.shop AS seller_shop
                    FROM orders JOIN products ON products.id = orders.product_id
                    WHERE orders.total >= 500
                    ORDER BY orders.total DESC, orders.created_at DESC
                    LIMIT 50
                    """
                )
            ]
            old_pending_payments = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT orders.id, orders.buyer_name, orders.total, orders.payment_method, orders.payment_status,
                           orders.order_status, orders.created_at, products.name AS product_name, products.shop AS seller_shop
                    FROM orders JOIN products ON products.id = orders.product_id
                    WHERE orders.payment_status IN ('unpaid', 'pending_review') AND orders.created_at < ?
                    ORDER BY orders.created_at ASC
                    LIMIT 50
                    """,
                    (cutoff,),
                )
            ]
            payment_mismatches = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT orders.id, orders.total, orders.payment_status, orders.order_status, orders.escrow_status,
                           payments.provider, payments.status AS gateway_status, payments.bill_code,
                           products.name AS product_name, products.shop AS seller_shop
                    FROM orders
                    JOIN products ON products.id = orders.product_id
                    LEFT JOIN payments ON payments.order_id = orders.id
                    WHERE (payments.status IS NOT NULL AND payments.status != orders.payment_status)
                       OR (orders.payment_status = 'paid' AND orders.order_status = 'pending_payment')
                       OR (orders.payment_status = 'paid' AND orders.escrow_status IN ('pending', ''))
                    ORDER BY orders.created_at DESC
                    LIMIT 50
                    """
                )
            ]
            open_disputes = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT returns.id, returns.order_id, returns.buyer_name, returns.reason, returns.status,
                           returns.dispute_status, returns.created_at, products.name AS product_name, products.shop AS seller_shop
                    FROM returns
                    LEFT JOIN orders ON orders.id = returns.order_id
                    LEFT JOIN products ON products.id = orders.product_id
                    WHERE returns.dispute_status != 'closed'
                    ORDER BY returns.created_at DESC
                    LIMIT 50
                    """
                )
            ]
            payout_blocks = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT wallet.id, wallet.order_id, wallet.seller_id, wallet.seller_earning, wallet.status,
                           wallet.note, users.shop_name, users.name AS seller_name, orders.escrow_status
                    FROM wallet
                    LEFT JOIN users ON users.id = wallet.seller_id
                    LEFT JOIN orders ON orders.id = wallet.order_id
                    WHERE wallet.status = 'held' OR orders.escrow_status IN ('dispute_hold', 'refund_approved', 'refunded', 'cancelled')
                    ORDER BY wallet.created_at DESC
                    LIMIT 50
                    """
                )
            ]
            account_flags = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT id, role, name, email, phone, status, seller_status, business_verification_status, shop_name
                    FROM users
                    WHERE status != 'active' OR seller_status IN ('pending', 'rejected')
                    ORDER BY created_at DESC, id DESC
                    LIMIT 50
                    """
                )
            ]
            product_flags = [
                row_to_dict(row)
                for row in con.execute(
                    """
                    SELECT id, name, shop, category, stock, moderation_status, created_at
                    FROM products
                    WHERE moderation_status != 'approved' OR stock <= 1
                    ORDER BY created_at DESC, id DESC
                    LIMIT 50
                    """
                )
            ]
        summary = {
            "high_value_orders": len(high_value_orders),
            "old_pending_payments": len(old_pending_payments),
            "payment_mismatches": len(payment_mismatches),
            "open_disputes": len(open_disputes),
            "payout_blocks": len(payout_blocks),
            "account_flags": len(account_flags),
            "product_flags": len(product_flags),
        }
        send_json(self, 200, {
            "summary": summary,
            "high_value_orders": high_value_orders,
            "old_pending_payments": old_pending_payments,
            "payment_mismatches": payment_mismatches,
            "open_disputes": open_disputes,
            "payout_blocks": payout_blocks,
            "account_flags": account_flags,
            "product_flags": product_flags,
        })

    def admin_tickets(self):
        self.require_user("admin")
        with connect() as con:
            tickets = [row_to_dict(row) for row in con.execute("SELECT * FROM support_tickets ORDER BY updated_at DESC, created_at DESC, id DESC LIMIT 100")]
            messages = [row_to_dict(row) for row in con.execute("SELECT * FROM messages ORDER BY created_at DESC, id DESC LIMIT 100")]
            returns = [row_to_dict(row) for row in con.execute("SELECT * FROM returns WHERE dispute_status != 'closed' ORDER BY created_at DESC, id DESC LIMIT 100")]
        send_json(self, 200, {"tickets": tickets, "messages": messages, "open_disputes": returns})

    def admin_logistics(self):
        self.require_user("admin")
        rates = [
            {"method": "In-Store Pickup", "fee": 0, "eta": "Tonight", "tracking": False, "enabled": True, "provider": "Seller"},
            {"method": "Lalamove Instant", "fee": 8.9, "eta": "Same day / ASAP", "tracking": True, "enabled": True, "provider": "Lalamove"},
            {"method": "Lalamove Regular", "fee": 4.9, "eta": "Scheduled / regular", "tracking": True, "enabled": True, "provider": "Lalamove"},
        ]
        send_json(self, 200, {"rates": rates, "awb_prefix": "PM-LALA", "mass_shipping": True, "return_shipping_review": True})

    def admin_settings(self):
        self.require_user("admin")
        with connect() as con:
            rows = [row_to_dict(row) for row in con.execute("SELECT * FROM admin_settings ORDER BY key")]
        send_json(self, 200, {"settings": rows})

    def admin_audit(self):
        self.require_user("admin")
        with connect() as con:
            rows = [row_to_dict(row) for row in con.execute("SELECT * FROM audit_logs ORDER BY created_at DESC, id DESC LIMIT 200")]
        send_json(self, 200, {"audit": rows})

    def audit(self, action, target_type="", target_id=0, note=""):
        user = self.current_user() or {"id": 0}
        with connect() as con:
            con.execute(
                "INSERT INTO audit_logs (actor_id, action, target_type, target_id, note, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (int(user.get("id", 0)), action, target_type, int(target_id or 0), note, now()),
            )

    def admin_delete_user(self, data):
        admin = self.require_user("admin")
        user_id = int(data["user_id"])
        with connect() as con:
            # Serialize related writes while checking dependencies and deleting.
            if USE_POSTGRES:
                con.execute("LOCK TABLE users, products, orders, returns, wallet, campaigns, reviews, cart_items, wishlist, notifications, support_tickets, seller_email_queue, email_otps IN SHARE ROW EXCLUSIVE MODE")
            account = con.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
            if not account:
                raise ValueError("Account not found")
            if account["role"] == "admin" or user_id == admin["id"]:
                raise ValueError("Administrator accounts cannot be deleted")
            if con.execute('SELECT id FROM users WHERE shop_owner_id=? LIMIT 1', (user_id,)).fetchone():
                raise ValueError('This account owns additional shops. Use the account deletion review for all shops first.')
            if data.get("confirm_email") != account["email"]:
                raise ValueError("Type the account email exactly to confirm deletion")
            for table, column in (("products", "seller_id"), ("orders", "buyer_id"), ("returns", "buyer_id"), ("wallet", "seller_id"), ("campaigns", "seller_id"), ("reviews", "seller_id")):
                if con.execute(f"SELECT id FROM {table} WHERE {column} = ? LIMIT 1", (user_id,)).fetchone():
                    raise ValueError("This account has linked listings or transaction records. Suspend it instead; deletion requires a separate data review.")
            for table, column in (("cart_items", "buyer_id"), ("wishlist", "buyer_id"), ("notifications", "user_id"), ("support_tickets", "user_id"), ("seller_email_queue", "user_id")):
                con.execute(f"DELETE FROM {table} WHERE {column} = ?", (user_id,))
            con.execute("DELETE FROM email_otps WHERE email = ?", (account["email"],))
            con.execute("DELETE FROM branch_prices WHERE branch_id IN (SELECT id FROM shop_branches WHERE seller_id=?)", (user_id,))
            con.execute("DELETE FROM shop_branches WHERE seller_id=?", (user_id,))
            con.execute("DELETE FROM users WHERE id = ?", (user_id,))
            con.execute("INSERT INTO audit_logs (actor_id, action, target_type, target_id, note, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                        (admin["id"], "user_deleted", "user", user_id, "Account deleted after explicit admin confirmation", now()))
        send_json(self, 200, {"ok": True, "deleted_user_id": user_id})

    def admin_update_user_status(self, data):
        admin = self.require_user("admin")
        status = data.get("status", "active")
        seller_status = data.get("seller_status", "pending")
        if status not in ("active", "suspended") or seller_status not in ("pending", "approved", "rejected", "not_applicable"):
            raise ValueError("Invalid account or seller status")
        with connect() as con:
            lock = " FOR UPDATE" if USE_POSTGRES else ""
            account = con.execute("SELECT * FROM users WHERE id = ?" + lock, (int(data["user_id"]),)).fetchone()
            if not account:
                raise ValueError("Account not found")
            if account["role"] == "admin":
                raise ValueError("Administrator account status cannot be changed here")
            if seller_status == "approved" and account["role"] != "seller":
                raise ValueError("Only seller accounts can be approved")
            changed = account["seller_status"] != seller_status
            reason = str(data.get("reason", "")).strip()[:2000]
            if account["role"] == "seller" and changed and seller_status == "rejected" and not reason:
                raise ValueError("Please give a reason for rejecting this seller")
            if account["role"] == "seller" and changed and seller_status == "approved" and status != "active":
                raise ValueError("An approved seller must have an active account")
            con.execute(
                "UPDATE users SET status = ?, seller_status = ? WHERE id = ?",
                (data.get("status", "active"), data.get("seller_status", "pending"), int(data["user_id"])),
            )
            if account["role"] == "seller" and changed and seller_status in ("approved", "rejected"):
                approved = seller_status == "approved"
                message = ("Your seller application has been approved. You can now sign in and manage your shop."
                           if approved else "Your seller application has been rejected.")
                html = f"<p>Hello {escape(account['name'])},</p><p>{message}</p>"
                if reason:
                    html += f"<p>Admin note: {escape(reason)}</p>"
                html += ('<p><a href="https://www.pasarmalamapp.com/seller/login.html">Seller sign in</a></p>' if approved
                         else '<p>For questions, contact pasahmallam@gmail.com.</p>')
                html += "<p>PasarMalam</p>"
                con.execute("INSERT INTO seller_email_queue (user_id, kind, recipient, subject, html, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                            (int(data["user_id"]), "decision-" + secrets.token_hex(12), account["email"],
                             f"PasarMalam seller application {seller_status}", html, now()))
                create_notification(con, "seller", int(data["user_id"]), f"Seller application {seller_status}", message, "seller", "index.html")
                create_notification(con, "buyer", int(data["user_id"]), f"Seller application {seller_status}", message, "seller", "become-seller.html")
                con.execute("UPDATE notifications SET read_at = ? WHERE role = 'admin' AND title = ? AND target_url = 'sellers.html' AND read_at = 0",
                            (now(), f"New seller application #{data['user_id']}"))
            if changed or account["status"] != status:
                con.execute("INSERT INTO audit_logs (actor_id, action, target_type, target_id, note, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                            (admin["id"], "user_status_update", "user", int(data["user_id"]), f"{status} / {seller_status}: {reason}", now()))
        send_json(self, 200, {"ok": True, "status": status, "seller_status": seller_status, "decision_email_queued": account["role"] == "seller" and changed and seller_status in ("approved", "rejected")})

    def admin_update_business_verification(self, data):
        self.require_user("admin")
        status = data.get("business_verification_status", "pending_review")
        if status not in ("not_submitted", "pending_review", "verified", "rejected"):
            raise ValueError("Invalid business verification status")
        with connect() as con:
            con.execute(
                "UPDATE users SET business_verification_status = ? WHERE id = ? AND role = 'seller'",
                (status, int(data["user_id"])),
            )
        self.audit("business_verification_update", "user", data["user_id"], status)
        send_json(self, 200, {"ok": True})

    def admin_update_product_status(self, data):
        self.require_user("admin")
        with connect() as con:
            con.execute("UPDATE products SET moderation_status = ? WHERE id = ?", (data.get("moderation_status", "approved"), int(data["product_id"])))
        self.audit("product_moderation_update", "product", data["product_id"], data.get("moderation_status", "approved"))
        send_json(self, 200, {"ok": True})

    def admin_update_payment_status(self, data):
        self.require_user("admin")
        order_id = int(data["order_id"])
        decision = data.get("payment_status", "paid")
        if decision not in ("paid", "rejected"):
            raise ValueError("payment_status must be paid or rejected")
        order_status = "placed" if decision == "paid" else "pending_payment"
        escrow_status = "holding" if decision == "paid" else "pending"
        note = data.get("note", "Admin payment review")
        with connect() as con:
            if not USE_POSTGRES:
                con.execute('BEGIN IMMEDIATE')
            order = con.execute("SELECT * FROM orders WHERE id = ?" + (' FOR UPDATE' if USE_POSTGRES else ''), (order_id,)).fetchone()
            if not order:
                raise ValueError("Order not found")
            was_paid = order["payment_status"] == "paid"
            if order['payment_method'] == 'Bank Transfer':
                if order['order_status'] in ('cancelled', 'completed') or was_paid:
                    raise ValueError('This bank transfer payment is already closed')
                if decision == 'paid':
                    if data.get('bank_confirmed') is not True or not str(data.get('settlement_reference') or '').strip():
                        raise ValueError('Confirm the deposit in Public Bank and enter its transaction reference')
                    stock = con.execute('SELECT stock FROM products WHERE id=?' + (' FOR UPDATE' if USE_POSTGRES else ''), (order['product_id'],)).fetchone()
                    if not stock or int(stock['stock']) < int(order['quantity']):
                        raise ValueError('Insufficient stock. Reconcile the deposit before fulfilment')
                    note = 'Public Bank deposit confirmed: ' + str(data['settlement_reference']).strip()[:160]
            if order["payment_method"] == "Pay on Arrival" and order["logistics_method"] == "PM Express":
                if order["order_status"] == "cancelled":
                    raise ValueError("A cancelled PM Express order cannot be marked paid")
                if decision != "paid":
                    raise ValueError("Cancel the PM Express order if cash was not collected")
                order_status = order["order_status"]
            con.execute(
                "UPDATE orders SET payment_status = ?, order_status = ?, escrow_status = ?, payment_review_note = ?, payment_reviewed_at = ?, status_updated_at = ? WHERE id = ?",
                (decision, order_status, escrow_status, note, now(), now(), order_id),
            )
            if decision == "paid" and not was_paid:
                qty = int(order["quantity"])
                if USE_POSTGRES:
                    con.execute("UPDATE products SET stock = GREATEST(stock - ?, 0), sold = sold + ? WHERE id = ?", (qty, qty, order["product_id"]))
                else:
                    con.execute("UPDATE products SET stock = MAX(stock - ?, 0), sold = sold + ? WHERE id = ?", (qty, qty, order["product_id"]))
                if order['payment_method'] == 'Bank Transfer':
                    ctx = order_context(con, order_id)
                    if ctx:
                        create_notification(con, 'buyer', ctx['buyer_id'], f'Payment confirmed PM-{order_id}', 'Public Bank deposit confirmed. Your order can now be prepared.', 'payment', 'orders.html')
                        create_notification(con, 'seller', ctx['seller_id'], f'Paid bulk order PM-{order_id}', 'Payment confirmed by admin. Prepare the order.', 'order', 'orders.html')
                        notify_admins(con, f'Bulk payment confirmed PM-{order_id}',
                                      'Public Bank deposit confirmed. Arrange the selected delivery or pickup; no payment needs collecting on arrival.', 'logistics', 'orders.html')
        self.audit("manual_payment_review", "order", order_id, f"{decision}: {note}")
        send_json(self, 200, {"ok": True, "payment_status": decision, "order_status": order_status, "escrow_status": escrow_status})

    def admin_cancel_pending_payment(self, data):
        self.require_user("admin")
        order_id = int(data["order_id"])
        note = data.get("note", "Admin cancelled stale unpaid order")
        with connect() as con:
            if not USE_POSTGRES:
                con.execute('BEGIN IMMEDIATE')
            order = con.execute("SELECT * FROM orders WHERE id = ?" + (' FOR UPDATE' if USE_POSTGRES else ''), (order_id,)).fetchone()
            if not order:
                raise ValueError("Order not found")
            if order["payment_status"] == "paid":
                raise ValueError("Paid orders cannot be cancelled from payment reconciliation")
            con.execute(
                "UPDATE orders SET payment_status = 'rejected', order_status = 'cancelled', escrow_status = 'cancelled', payment_review_note = ?, payment_reviewed_at = ?, status_updated_at = ? WHERE id = ?",
                (note, now(), now(), order_id),
            )
            con.execute("UPDATE payments SET status = 'cancelled', updated_at = ? WHERE order_id = ?", (now(), order_id))
            ctx = order_context(con, order_id)
            if ctx:
                create_notification(con, "buyer", ctx["buyer_id"], f"Order PM-{order_id} cancelled", "Payment was not completed before admin review.", "payment", "orders.html")
                create_notification(con, "seller", ctx["seller_id"], f"Order PM-{order_id} cancelled", "The unpaid order was cancelled. Do not fulfill this order.", "order", "orders.html")
        self.audit("manual_payment_review", "order", order_id, f"cancelled: {note}")
        send_json(self, 200, {"ok": True, "payment_status": "rejected", "order_status": "cancelled", "escrow_status": "cancelled"})

    def admin_update_payout_status(self, data):
        self.require_user("admin")
        wallet_id = int(data["wallet_id"])
        status = data.get("status", "approved")
        if status not in ("pending", "approved", "paid_out", "held", "rejected"):
            raise ValueError("Invalid payout status")
        note = data.get("note", "")
        with connect() as con:
            sync_wallet_settlements(con)
            row = con.execute("SELECT * FROM wallet WHERE id = ?", (wallet_id,)).fetchone()
            if not row:
                raise ValueError("Wallet record not found")
            order = con.execute("SELECT escrow_status FROM orders WHERE id = ?", (int(row["order_id"] or 0),)).fetchone()
            blocked = ("dispute_hold", "refund_approved", "refunded", "cancelled")
            if order and order["escrow_status"] in blocked and status in ("approved", "paid_out"):
                raise ValueError(f"Payout blocked because order escrow is {order['escrow_status']}")
            seller = con.execute("SELECT name, identity_type, identity_number, bank_name, bank_account_name, bank_account_number FROM users WHERE id = ?", (int(row["seller_id"] or 0),)).fetchone()
            ready, ready_note = payout_readiness(row_to_dict(seller) if seller else {})
            if status in ("approved", "paid_out") and not ready:
                raise ValueError(f"Payout blocked: {ready_note}")
            reviewed_at = now() if status in ("approved", "paid_out", "held", "rejected") else 0
            final_note = note or row["note"] or f"Payout {status}"
            if "payout_paid_at" in data:
                payout_paid_at = int(data.get("payout_paid_at") or 0)
            else:
                payout_paid_at = now() if status == "paid_out" else int(row["payout_paid_at"] or 0)
            con.execute(
                "UPDATE wallet SET status = ?, reviewed_at = ?, payout_proof_url = ?, payout_reference = ?, payout_paid_at = ?, note = ? WHERE id = ?",
                (
                    status,
                    reviewed_at,
                    data.get("payout_proof_url", row["payout_proof_url"] or ""),
                    data.get("payout_reference", row["payout_reference"] or ""),
                    payout_paid_at,
                    final_note,
                    wallet_id,
                ),
            )
            create_notification(con, "seller", row["seller_id"], f"Payout {status}", final_note, "wallet", "wallet.html")
        self.audit("payout_status_update", "wallet", wallet_id, status)
        send_json(self, 200, {"ok": True, "status": status})

    def admin_update_return_status(self, data):
        self.require_user("admin")
        with connect() as con:
            row = con.execute("SELECT * FROM returns WHERE id = ?", (int(data["return_id"]),)).fetchone()
            order_id = int(row["order_id"]) if row else 0
            ctx = order_context(con, order_id) if order_id else None
            return_status = data.get("status", "requested")
            dispute_status = data.get("dispute_status", "open")
            if return_status not in ("requested", "reviewing", "approved", "rejected", "refunded"):
                raise ValueError("Invalid return status")
            con.execute(
                "UPDATE returns SET status = ?, dispute_status = ?, seller_response = ? WHERE id = ?",
                (return_status, dispute_status, data.get("seller_response", ""), int(data["return_id"])),
            )
            if ctx:
                escrow = "refund_approved" if return_status == "approved" else ("refund_rejected" if return_status == "rejected" else ("refunded" if return_status == "refunded" else "dispute_hold"))
                con.execute("UPDATE orders SET escrow_status = ?, status_updated_at = ? WHERE id = ?", (escrow, now(), order_id))
                if return_status in ("approved", "refunded"):
                    hold_note = "Seller payout held because order was refunded" if return_status == "refunded" else "Seller payout held because return is approved"
                    con.execute(
                        "UPDATE wallet SET status = 'held', note = ?, reviewed_at = ? WHERE order_id = ? AND type = 'settlement' AND status IN ('pending', 'approved', 'held')",
                        (hold_note, now(), order_id),
                    )
                create_notification(con, "buyer", ctx["buyer_id"], f"Return PM-{order_id} {return_status}", f"Admin decision: {return_status}.", "return", "returns.html")
                create_notification(con, "seller", ctx["seller_id"], f"Return PM-{order_id} {return_status}", f"Admin decision: {return_status}.", "return", "returns.html")
                notify_admins(con, f"Return #{data['return_id']} updated", f"Status: {return_status}, dispute: {dispute_status}.", "return", "returns.html")
        self.audit("return_dispute_update", "return", data["return_id"], f"{data.get('status')} / {data.get('dispute_status')}")
        send_json(self, 200, {"ok": True})

    def admin_update_support_ticket(self, data):
        self.require_user("admin")
        ticket_id = int(data["ticket_id"])
        status = data.get("status", "open")
        if status not in ("open", "in_progress", "waiting_user", "resolved", "closed"):
            raise ValueError("Invalid ticket status")
        response = data.get("admin_response", "")
        with connect() as con:
            row = con.execute("SELECT * FROM support_tickets WHERE id = ?", (ticket_id,)).fetchone()
            if not row:
                raise ValueError("Support ticket not found")
            con.execute(
                "UPDATE support_tickets SET status = ?, admin_response = ?, updated_at = ? WHERE id = ?",
                (status, response, now(), ticket_id),
            )
            if int(row["user_id"] or 0):
                create_notification(con, row["role"], row["user_id"], f"Support ticket #{ticket_id} {status}", response or "Admin updated your support ticket.", "support", "support.html")
        self.audit("support_ticket_update", "support", ticket_id, status)
        send_json(self, 200, {"ok": True, "status": status})

    def admin_update_settings(self, data):
        self.require_user("admin")
        updates = data.get("settings", {})
        with connect() as con:
            for key, value in updates.items():
                row = con.execute("SELECT key FROM admin_settings WHERE key = ?", (key,)).fetchone()
                if row:
                    con.execute("UPDATE admin_settings SET value = ?, updated_at = ? WHERE key = ?", (str(value), now(), key))
                else:
                    con.execute("INSERT INTO admin_settings (key, value, updated_at) VALUES (?, ?, ?)", (key, str(value), now()))
        self.audit("settings_update", "settings", 0, ", ".join(sorted(updates.keys())))
        send_json(self, 200, {"ok": True})


def shipping_fee(method, weight):
    fees = {
        "In-Store Pickup": 0,
        "Lalamove Regular": 4.9,
        "Lalamove Instant": 8.9,
        "Standard Rider": 4.9,
        "Express Rider": 8.9,
        "Bulky Item": 12.9,
        "Seller Own Fleet": 6.9,
    }
    return fees.get(method, 4.9) + max(float(weight) - 1, 0) * 1.5


def campaign_discount(con, seller_id, code, subtotal):
    if not code:
        return 0.0, ""
    row = con.execute(
        "SELECT * FROM campaigns WHERE seller_id = ? AND status = 'active' AND LOWER(name) = LOWER(?) ORDER BY id DESC LIMIT 1",
        (int(seller_id or 0), str(code).strip()),
    ).fetchone()
    if not row:
        raise ValueError("Voucher not found or inactive")
    if row["type"] not in ("voucher", "flash_sale", "bundle_deal", "free_shipping"):
        raise ValueError("Campaign type cannot be applied at checkout")
    value = str(row["value"] or "").strip()
    discount = 0.0
    if row["type"] == "free_shipping":
        return 0.0, row["name"]
    # Keep the discount and minimum spend separate in legacy campaign text.
    match = re.fullmatch(r"(?:RM\s*)?(\d+(?:\.\d{1,2})?)\s*(%)?\s*(?:off)?(?:\s+(?:above|over|minimum|min)\s*(?:RM\s*)?(\d+(?:\.\d{1,2})?))?", value, re.I)
    if not match:
        raise ValueError("Voucher value is invalid. Please contact the seller")
    amount = float(match.group(1))
    minimum = float(match.group(3) or 0)
    if amount <= 0 or (match.group(2) and amount > 100):
        raise ValueError("Voucher value is invalid. Please contact the seller")
    if subtotal < minimum:
        raise ValueError(f"Minimum purchase for this voucher is RM{minimum:.2f}")
    discount = subtotal * amount / 100 if match.group(2) else amount
    return round(min(discount, subtotal), 2), row["name"]


def commission_rate_for_seller(seller):
    seller = seller or {}
    seller_age_days = max((now() - int(seller.get("created_at") or now())) / 86400, 0)
    if seller_age_days <= 30:
        return 3.0
    if seller.get("business_verification_status") == "verified":
        return 4.0
    return 5.0


def normalize_name(value):
    return " ".join("".join(char.lower() if char.isalnum() else " " for char in str(value or "")).split())


def bank_name_matches_identity(seller):
    account_name = normalize_name(seller.get("bank_account_name"))
    identity_name = normalize_name(seller.get("name"))
    if not account_name or not identity_name:
        return False
    return account_name == identity_name or account_name in identity_name or identity_name in account_name


def payout_readiness(seller):
    missing = []
    if not str(seller.get("identity_type") or "").strip():
        missing.append("identity type")
    if not str(seller.get("identity_number") or "").strip():
        missing.append("identity number")
    if not str(seller.get("bank_name") or "").strip():
        missing.append("bank name")
    if not str(seller.get("bank_account_name") or "").strip():
        missing.append("bank account holder name")
    if not str(seller.get("bank_account_number") or "").strip():
        missing.append("bank account number")
    if missing:
        return False, "Missing " + ", ".join(missing)
    if not bank_name_matches_identity(seller):
        return False, "Bank account holder name must match seller identity name"
    return True, "Ready for payout"


def sync_wallet_settlements(con):
    blocked_escrows = ("dispute_hold", "refund_approved", "refund_rejected", "refunded", "cancelled")
    con.execute(
        """
        UPDATE wallet
        SET status = 'held',
            note = (
                SELECT CASE orders.escrow_status
                    WHEN 'refunded' THEN 'Seller payout held because order was refunded'
                    WHEN 'refund_approved' THEN 'Seller payout held because return is approved'
                    WHEN 'refund_rejected' THEN 'Seller payout held while refund rejection is reviewed'
                    WHEN 'cancelled' THEN 'Seller payout held because order was cancelled'
                    ELSE 'Payout held because order is in refund/dispute flow'
                END
                FROM orders
                WHERE orders.id = wallet.order_id
            ),
            reviewed_at = ?
        WHERE type = 'settlement'
          AND order_id IN (SELECT id FROM orders WHERE escrow_status IN (?, ?, ?, ?, ?))
          AND status IN ('pending', 'approved', 'held')
        """,
        (now(), *blocked_escrows),
    )
    rows = [
        row_to_dict(row)
        for row in con.execute(
            """
            SELECT orders.*, products.seller_id, products.selling_mode
            FROM orders JOIN products ON products.id = orders.product_id
            WHERE orders.payment_status = 'paid'
              AND orders.order_status IN ('delivered', 'completed')
              AND orders.escrow_status NOT IN (?, ?, ?, ?, ?)
            ORDER BY orders.created_at DESC, orders.id DESC
            """,
            blocked_escrows,
        )
    ]
    for order in rows:
        existing = con.execute("SELECT id FROM wallet WHERE order_id = ? AND type = 'settlement'", (order["id"],)).fetchone()
        if existing:
            continue
        seller = con.execute("SELECT * FROM users WHERE id = ?", (order["seller_id"],)).fetchone()
        seller = row_to_dict(seller) if seller else {"created_at": now(), "business_verification_status": "not_submitted"}
        rate = order.get('agreed_commission_rate')
        if rate is None:
            rate = 5.0 if order['payment_method'] == 'Bank Transfer' or order['selling_mode'] == 'bulk' else commission_rate_for_seller(seller)
        gross = round(as_float(order["total"]), 2)
        details = json.loads(order.get("delivery_data") or '{}')
        if details.get('charges', {}).get('version') == 1:
            gross = round(max(gross - as_float(order["logistics_fee"]), 0), 2)
        commission = round(gross * rate / 100, 2)
        earning = round(gross - commission, 2)
        con.execute(
            """
            INSERT INTO wallet
            (seller_id, order_id, type, amount, gross_amount, commission_rate, commission_amount, seller_earning, status, note, created_at)
            VALUES (?, ?, 'settlement', ?, ?, ?, ?, ?, 'pending', ?, ?)
            """,
            (order["seller_id"], order["id"], earning, gross, rate, commission, earning, f"Order PM-{order['id']} completed; payout pending admin approval", now()),
        )


def wallet_rows(con):
    sync_wallet_settlements(con)
    return [
        row_to_dict(row)
        for row in con.execute(
            """
            SELECT wallet.*, users.shop_name, users.name AS seller_name, users.email AS seller_email,
                   users.identity_type, users.identity_number, users.bank_name, users.bank_account_name, users.bank_account_number,
                   orders.order_status, orders.payment_status, orders.escrow_status
            FROM wallet
            LEFT JOIN users ON users.id = wallet.seller_id
            LEFT JOIN orders ON orders.id = wallet.order_id
            WHERE wallet.order_id > 0
            ORDER BY wallet.created_at DESC, wallet.id DESC
            """
        )
    ]


def wallet_summary(rows):
    summary = {"gross": 0, "commission": 0, "seller_earning": 0, "pending": 0, "approved": 0, "paid_out": 0, "held": 0}
    for row in rows:
        summary["gross"] += as_float(row.get("gross_amount") or 0)
        summary["commission"] += as_float(row.get("commission_amount") or 0)
        summary["seller_earning"] += as_float(row.get("seller_earning") or row.get("amount") or 0)
        status = row.get("status") or "pending"
        if status in summary:
            summary[status] += as_float(row.get("seller_earning") or row.get("amount") or 0)
    return {key: round(value, 2) for key, value in summary.items()}


def clean_toyyib_text(value, limit):
    allowed = []
    for char in str(value or ""):
        if char.isalnum() or char in (" ", "_"):
            allowed.append(char)
    text = "".join(allowed).strip() or "PasarMalam"
    return text[:limit]


def payment_status_label(status):
    status = str(status)
    if status == "1":
        return "paid"
    if status == "3":
        return "failed"
    return "pending"


def post_toyyibpay(path, payload):
    body = urllib.parse.urlencode(payload).encode("utf-8")
    request = urllib.request.Request(
        TOYYIBPAY_BASE_URL + path,
        data=body,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json,text/plain,*/*",
            "User-Agent": "PasarMalam/1.0 (+https://pasarmalam-backend.onrender.com)",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        raw = response.read().decode("utf-8")
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        cleaned = " ".join(raw.split())[:500]
        raise ValueError(f"ToyyibPay returned non-JSON response: {cleaned}") from exc


def billplz_profile(raw_response=None, new_bill=False):
    original = (BILLPLZ_API_KEY, BILLPLZ_COLLECTION_ID, BILLPLZ_X_SIGNATURE_KEY)
    card = (BILLPLZ_CARD_API_KEY, BILLPLZ_CARD_COLLECTION_ID, BILLPLZ_CARD_X_SIGNATURE_KEY)
    if new_bill:
        if bool(card[0]) != bool(card[1]):
            raise ValueError('Card checkout configuration is incomplete')
        if card[0] and card[1]:
            if not card[2]:
                raise ValueError('Card callback signature configuration is required')
            return card
        raise ValueError('Public Bank checkout is not configured; legacy collections cannot accept new orders')
    stored = json.loads(raw_response or '{}').get('collection_id')
    # Old bills keep using their original account after new checkout is migrated.
    if stored and stored == card[1] and card[0] and card[1]:
        return card
    if not stored or stored == original[1]:
        return original
    raise ValueError('Payment account for this bill is not configured')


def billplz_auth_header(api_key=None):
    key = BILLPLZ_API_KEY if api_key is None else api_key
    token = base64.b64encode(f"{key}:".encode("utf-8")).decode("ascii")
    return f"Basic {token}"


def post_billplz(path, payload, api_key=None):
    body = urllib.parse.urlencode(payload).encode("utf-8")
    request = urllib.request.Request(
        BILLPLZ_BASE_URL + path,
        data=body,
        headers={
            "Authorization": billplz_auth_header(api_key),
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "User-Agent": "PasarMalam/1.0 (+https://pasarmalam-backend.onrender.com)",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        raw = response.read().decode("utf-8")
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        cleaned = " ".join(raw.split())[:500]
        raise ValueError(f"Billplz returned non-JSON response: {cleaned}") from exc


def get_billplz(path, api_key=None):
    request = urllib.request.Request(
        BILLPLZ_BASE_URL + path,
        headers={
            "Authorization": billplz_auth_header(api_key),
            "Accept": "application/json",
            "User-Agent": "PasarMalam/1.0 (+https://pasarmalam-backend.onrender.com)",
        },
        method="GET",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        raw = response.read().decode("utf-8")
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        cleaned = " ".join(raw.split())[:500]
        raise ValueError(f"Billplz returned non-JSON response: {cleaned}") from exc


def verify_billplz_signature(data, key):
    source = []
    for raw_key, value in data.items():
        if raw_key in ("x_signature", "billplz[x_signature]"):
            continue
        normalized = raw_key
        if normalized.startswith("billplz[") and normalized.endswith("]"):
            normalized = "billplz" + normalized[8:-1]
        value = '' if value is None else str(value).lower() if isinstance(value, bool) else str(value)
        source.append(f"{normalized}{value}")
    text = "|".join(sorted(source, key=str.lower))
    expected = hmac.new(key.encode("utf-8"), text.encode("utf-8"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, str(data.get("x_signature", data.get('billplz[x_signature]', ''))))


def make_admin_reset_token(email):
    payload = {"email": email, "exp": now() + 60 * 60}
    body = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8")).decode("ascii")
    sig = hmac.new(AUTH_SECRET.encode("utf-8"), body.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


def verify_admin_reset_token(token):
    if not token or "." not in token:
        return ""
    body, sig = token.rsplit(".", 1)
    expected = hmac.new(AUTH_SECRET.encode("utf-8"), body.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, sig):
        return ""
    try:
        payload = json.loads(base64.urlsafe_b64decode(body.encode("ascii")).decode("utf-8"))
    except Exception:
        return ""
    if payload.get("exp", 0) < now():
        return ""
    return payload.get("email", "")


def hash_otp_code(email, code):
    return hmac.new(AUTH_SECRET.encode("utf-8"), f"{email}:{code}".encode("utf-8"), hashlib.sha256).hexdigest()


def make_email_otp_token(email, purpose):
    payload = {"email": email, "purpose": purpose, "exp": now() + 15 * 60}
    body = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8")).decode("ascii")
    sig = hmac.new(AUTH_SECRET.encode("utf-8"), body.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


def verify_email_otp_token(email, token, purpose="buyer_signup"):
    if not token or "." not in token:
        return False
    body, sig = token.rsplit(".", 1)
    expected = hmac.new(AUTH_SECRET.encode("utf-8"), body.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, sig):
        return False
    try:
        payload = json.loads(base64.urlsafe_b64decode(body.encode("ascii")).decode("utf-8"))
    except Exception:
        return False
    return payload.get("email") == email and payload.get("purpose") == purpose and payload.get("exp", 0) >= now()


def send_email(to_email, subject, html, idempotency_key=None):
    if to_email.endswith('@shops.invalid'):
        with connect() as con:
            owner = con.execute('SELECT owner.email FROM users shop JOIN users owner ON owner.id=shop.shop_owner_id WHERE shop.email=?', (to_email,)).fetchone()
        if not owner:
            raise ValueError('Shop owner email unavailable')
        to_email = owner['email']
    payload = {
        "from": RESEND_FROM_EMAIL,
        "to": [to_email],
        "subject": subject,
        "html": html,
    }
    request = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {RESEND_API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "PasarMalam/1.0",
        },
        method="POST",
    )
    if idempotency_key:
        request.add_header("Idempotency-Key", idempotency_key)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        raise ValueError(f"Email provider error: {raw}") from exc
    return json.loads(raw)


if __name__ == "__main__":
    init_db()
    threading.Thread(target=seller_email_worker, daemon=True).start()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"PasarMalam API running on http://localhost:{PORT}")
    server.serve_forever()
