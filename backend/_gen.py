#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os

TARGET = r"C:\Users\13703\Desktop\购物系统\backend\app.py"

part1 = r'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""购物返利系统 - 后端 (纯标准库)"""

import os, sys, hashlib, secrets, json, sqlite3
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
DB_PATH = os.path.join(BASE_DIR, "shop.db")
HOST = "0.0.0.0"
PORT = 5000

EXT_MAP = {
    ".html": "text/html", ".css": "text/css", ".js": "application/javascript",
    ".jsx": "application/javascript", ".png": "image/png", ".svg": "image/svg+xml",
    ".jpg": "image/jpeg", ".gif": "image/gif",
}

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA foreign_keys=ON")
    return db

def init_db():
    db = sqlite3.connect(DB_PATH)
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            nickname TEXT DEFAULT "",
            balance REAL DEFAULT 0,
            invitation_code TEXT UNIQUE NOT NULL,
            invited_by TEXT DEFAULT NULL,
            is_admin INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime("now","localtime"))
        );
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT DEFAULT "",
            price REAL NOT NULL,
            image TEXT DEFAULT "",
            qr_code TEXT DEFAULT "",
            stock INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime("now","localtime"))
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            discount REAL DEFAULT 0,
            coupon_code TEXT DEFAULT "",
            status TEXT DEFAULT "paid",
            created_at TEXT DEFAULT (datetime("now","localtime"))
        );
        CREATE TABLE IF NOT EXISTS rebates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_user_id INTEGER NOT NULL,
            to_user_id INTEGER NOT NULL,
            order_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            rebate_type TEXT DEFAULT "percentage",
            created_at TEXT DEFAULT (datetime("now","localtime"))
        );
        CREATE TABLE IF NOT EXISTS coupons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            discount_type TEXT DEFAULT "percentage",
            discount_value REAL NOT NULL,
            min_purchase REAL DEFAULT 0,
            usage_limit INTEGER DEFAULT 0,
            used_count INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 1,
            expiry_date TEXT DEFAULT NULL,
            created_at TEXT DEFAULT (datetime("now","localtime"))
        );
        CREATE TABLE IF NOT EXISTS user_coupons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            coupon_id INTEGER NOT NULL,
            used INTEGER DEFAULT 0,
            claimed_at TEXT DEFAULT (datetime("now","localtime"))
        );
        CREATE TABLE IF NOT EXISTS rebate_tiers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            min_amount REAL NOT NULL,
            rate REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS balance_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            type TEXT DEFAULT "admin_add",
            reason TEXT DEFAULT "",
            created_at TEXT DEFAULT (datetime("now","localtime"))
        );
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
    """)
    db.commit()
    # Add missing columns
    for tbl, col, typ in [
        ("users", "balance", "REAL DEFAULT 0"),
        ("orders", "discount", "REAL DEFAULT 0"),
        ("orders", "coupon_code", 'TEXT DEFAULT ""'),
        ("products", "qr_code", 'TEXT DEFAULT ""'),
        ("rebates", "rebate_type", 'TEXT DEFAULT "percentage"'),
    ]:
        existing = {r["name"] for r in db.execute("PRAGMA table_info({})".format(tbl)).fetchall()}
        if col not in existing:
            db.execute("ALTER TABLE {} ADD COLUMN {} {}".format(tbl, col, typ))
    # Default settings
    for k, v in {"rebate_rate": "10", "rebate_mode": "percentage", "fixed_rebate": "5", "max_invitees": "0"}.items():
        if not db.execute("SELECT value FROM settings WHERE key=?", (k,)).fetchone():
            db.execute("INSERT INTO settings(key,value) VALUES(?,?)", (k, v))
    # Default admin
    if not db.execute("SELECT id FROM users WHERE is_admin=1").fetchone():
        code = secrets.token_hex(4).upper()
        pw = hashlib.sha256("admin123".encode()).hexdigest()
        db.execute("INSERT INTO users(phone,password_hash,nickname,invitation_code,is_admin) VALUES(?,?,?,?,1)",
                   ("admin", pw, "管理员", code))
    db.commit()
    db.close()

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def gen_invite_code(phone):
    base = phone[-4:]
    db = get_db()
    rows = db.execute("SELECT invitation_code FROM users WHERE invitation_code LIKE ?", (base + "%",)).fetchall()
    db.close()
    codes = {r["invitation_code"] for r in rows}
    if base not in codes:
        return base
    i = 1
    while True:
        code = "{}-{}".format(base, i)
        if code not in codes:
            return code
        i += 1

def get_user_from_token(token):
    if not token: return None
    try:
        uid = int(token)
        db = get_db()
        row = db.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
        db.close()
        return dict(row) if row else None
    except:
        return None

def json_response(handler, data, status=200):
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
    handler.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)

def read_body(handler):
    length = int(handler.headers.get("Content-Length", 0))
    if length == 0: return {}
    return json.loads(handler.rfile.read(length).decode("utf-8"))

def parse_path(path):
    p = urlparse(path)
    return p.path, parse_qs(p.query)
'''

with open(TARGET, "w", encoding="utf-8") as f:
    f.write(part1)
print("Part 1 written:", len(part1), "bytes")
