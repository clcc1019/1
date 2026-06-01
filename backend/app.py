#!/usr/bin/env python3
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
            created_at TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT DEFAULT "",
            price REAL NOT NULL,
            image TEXT DEFAULT "",
            qr_code TEXT DEFAULT "",
            stock INTEGER DEFAULT 0,
            created_at TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            discount REAL DEFAULT 0,
            coupon_code TEXT DEFAULT "",
            status TEXT DEFAULT "paid",
            created_at TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS rebates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_user_id INTEGER NOT NULL,
            to_user_id INTEGER NOT NULL,
            order_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            rebate_type TEXT DEFAULT "percentage",
            created_at TEXT DEFAULT ''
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
            created_at TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS user_coupons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            coupon_id INTEGER NOT NULL,
            used INTEGER DEFAULT 0,
            claimed_at TEXT DEFAULT ''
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
            created_at TEXT DEFAULT ''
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
    # Auto-set created_at via triggers (fix SQLite compatibility)
    db.executescript("""
        CREATE TRIGGER IF NOT EXISTS trg_users_created_at
            AFTER INSERT ON users BEGIN
            UPDATE users SET created_at = datetime('now','localtime') WHERE created_at = '';
        END;
        CREATE TRIGGER IF NOT EXISTS trg_products_created_at
            AFTER INSERT ON products BEGIN
            UPDATE products SET created_at = datetime('now','localtime') WHERE created_at = '';
        END;
        CREATE TRIGGER IF NOT EXISTS trg_orders_created_at
            AFTER INSERT ON orders BEGIN
            UPDATE orders SET created_at = datetime('now','localtime') WHERE created_at = '';
        END;
        CREATE TRIGGER IF NOT EXISTS trg_rebates_created_at
            AFTER INSERT ON rebates BEGIN
            UPDATE rebates SET created_at = datetime('now','localtime') WHERE created_at = '';
        END;
        CREATE TRIGGER IF NOT EXISTS trg_coupons_created_at
            AFTER INSERT ON coupons BEGIN
            UPDATE coupons SET created_at = datetime('now','localtime') WHERE created_at = '';
        END;
        CREATE TRIGGER IF NOT EXISTS trg_user_coupons_claimed_at
            AFTER INSERT ON user_coupons BEGIN
            UPDATE user_coupons SET claimed_at = datetime('now','localtime') WHERE claimed_at = '';
        END;
        CREATE TRIGGER IF NOT EXISTS trg_balance_logs_created_at
            AFTER INSERT ON balance_logs BEGIN
            UPDATE balance_logs SET created_at = datetime('now','localtime') WHERE created_at = '';
        END;
    """)
    db.commit()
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


class APIHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.end_headers()

    def get_user(self):
        token = self.headers.get("Authorization", "").replace("Bearer ", "")
        return get_user_from_token(token)

    def require_login(self):
        user = self.get_user()
        if not user:
            json_response(self, {"ok": False, "msg": "请先登录"}, 401)
            return None
        return user

    def require_admin(self):
        user = self.require_login()
        if not user: return None
        if not user.get("is_admin"):
            json_response(self, {"ok": False, "msg": "无管理员权限"}, 403)
            return None
        return user

    def do_GET(self):
        path, params = parse_path(self.path)
        try:
            self._route_get(path, params)
        except Exception as e:
            json_response(self, {"ok": False, "msg": str(e)}, 500)

    def do_POST(self):
        path, params = parse_path(self.path)
        try:
            self._route_post(path, params)
        except Exception as e:
            json_response(self, {"ok": False, "msg": str(e)}, 500)

    def do_PUT(self):
        path, params = parse_path(self.path)
        try:
            self._route_put(path, params)
        except Exception as e:
            json_response(self, {"ok": False, "msg": str(e)}, 500)

    def do_DELETE(self):
        path, params = parse_path(self.path)
        try:
            self._route_delete(path, params)
        except Exception as e:
            json_response(self, {"ok": False, "msg": str(e)}, 500)

    def _serve_static(self, subpath):
        filepath = os.path.normpath(os.path.join(STATIC_DIR, subpath.lstrip("/")))
        if not filepath.startswith(STATIC_DIR):
            self.send_error(404)
            return False
        if os.path.isfile(filepath):
            ext = os.path.splitext(filepath)[1]
            ct = EXT_MAP.get(ext, "application/octet-stream")
            with open(filepath, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", ct + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return True
        return False

    def _route_get(self, path, params):
        if path in ("/", "/index.html"):
            return self._serve_static("index.html")
        if path.startswith("/static/"):
            return self._serve_static(path[len("/static/"):])

        # Common API
        if path == "/api/me":
            user = self.require_login()
            if user: json_response(self, {"ok": True, "user": user})

        elif path == "/api/products":
            user = self.require_login()
            if not user: return
            db = get_db()
            rows = db.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
            db.close()
            json_response(self, {"ok": True, "products": [dict(r) for r in rows]})

        elif path == "/api/orders":
            user = self.require_login()
            if not user: return
            db = get_db()
            rows = db.execute("""
                SELECT o.*, p.name as product_name
                FROM orders o LEFT JOIN products p ON o.product_id=p.id
                WHERE o.user_id=? ORDER BY o.id DESC
            """, (user["id"],)).fetchall()
            db.close()
            json_response(self, {"ok": True, "orders": [dict(r) for r in rows]})

        elif path == "/api/rebates":
            user = self.require_login()
            if not user: return
            db = get_db()
            rows = db.execute("""
                SELECT r.*, u1.phone as from_phone, u2.phone as to_phone
                FROM rebates r
                LEFT JOIN users u1 ON r.from_user_id=u1.id
                LEFT JOIN users u2 ON r.to_user_id=u2.id
                WHERE r.to_user_id=? OR r.from_user_id=?
                ORDER BY r.id DESC
            """, (user["id"], user["id"])).fetchall()
            db.close()
            json_response(self, {"ok": True, "rebates": [dict(r) for r in rows]})

        elif path == "/api/invitees":
            user = self.require_login()
            if not user: return
            db = get_db()
            rows = db.execute(
                "SELECT id,phone,nickname,created_at FROM users WHERE invited_by=?",
                (user["invitation_code"],)
            ).fetchall()
            db.close()
            json_response(self, {"ok": True, "invitees": [dict(r) for r in rows]})

        elif path == "/api/my-stats":
            user = self.require_login()
            if not user: return
            db = get_db()
            total_bought = db.execute(
                "SELECT COALESCE(SUM(amount),0) as t FROM orders WHERE user_id=? AND status='paid'",
                (user["id"],)
            ).fetchone()["t"]
            total_rebate = db.execute(
                "SELECT COALESCE(SUM(amount),0) as t FROM rebates WHERE to_user_id=?",
                (user["id"],)
            ).fetchone()["t"]
            invitee_count = db.execute(
                "SELECT COUNT(*) as c FROM users WHERE invited_by=?",
                (user["invitation_code"],)
            ).fetchone()["c"]
            db.close()
            json_response(self, {"ok": True, "stats": {
                "total_bought": total_bought,
                "total_rebate": total_rebate,
                "balance": user.get("balance", 0),
                "invitee_count": invitee_count,
                "invitation_code": user["invitation_code"]
            }})

        elif path == "/api/coupons/available":
            user = self.require_login()
            if not user: return
            db = get_db()
            rows = db.execute("""
                SELECT c.*, CASE WHEN uc.id IS NOT NULL THEN 1 ELSE 0 END as claimed
                FROM coupons c
                LEFT JOIN user_coupons uc ON c.id=uc.coupon_id AND uc.user_id=?
                WHERE c.is_active=1
                ORDER BY c.id DESC
            """, (user["id"],)).fetchall()
            db.close()
            json_response(self, {"ok": True, "coupons": [dict(r) for r in rows]})

        elif path == "/api/my-coupons":
            user = self.require_login()
            if not user: return
            db = get_db()
            rows = db.execute("""
                SELECT c.*, uc.used, uc.id as user_coupon_id
                FROM user_coupons uc JOIN coupons c ON uc.coupon_id=c.id
                WHERE uc.user_id=? ORDER BY uc.id DESC
            """, (user["id"],)).fetchall()
            db.close()
            json_response(self, {"ok": True, "coupons": [dict(r) for r in rows]})

        # Admin API
        elif path == "/api/admin/users":
            user = self.require_admin()
            if not user: return
            db = get_db()
            rows = db.execute("SELECT * FROM users ORDER BY id DESC").fetchall()
            db.close()
            json_response(self, {"ok": True, "users": [dict(r) for r in rows]})

        elif path == "/api/admin/products":
            user = self.require_admin()
            if not user: return
            db = get_db()
            rows = db.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
            db.close()
            json_response(self, {"ok": True, "products": [dict(r) for r in rows]})

        elif path == "/api/admin/orders":
            user = self.require_admin()
            if not user: return
            db = get_db()
            rows = db.execute("""
                SELECT o.*, p.name as product_name, u.phone as user_phone
                FROM orders o
                LEFT JOIN products p ON o.product_id=p.id
                LEFT JOIN users u ON o.user_id=u.id
                ORDER BY o.id DESC
            """).fetchall()
            db.close()
            json_response(self, {"ok": True, "orders": [dict(r) for r in rows]})

        elif path == "/api/admin/rebates":
            user = self.require_admin()
            if not user: return
            db = get_db()
            rows = db.execute("""
                SELECT r.*, u1.phone as from_phone, u2.phone as to_phone
                FROM rebates r
                LEFT JOIN users u1 ON r.from_user_id=u1.id
                LEFT JOIN users u2 ON r.to_user_id=u2.id
                ORDER BY r.id DESC
            """).fetchall()
            db.close()
            json_response(self, {"ok": True, "rebates": [dict(r) for r in rows]})

        elif path == "/api/admin/settings":
            user = self.require_admin()
            if not user: return
            db = get_db()
            rows = db.execute("SELECT * FROM settings").fetchall()
            db.close()
            json_response(self, {"ok": True, "settings": {r["key"]: r["value"] for r in rows}})

        elif path == "/api/admin/coupons":
            user = self.require_admin()
            if not user: return
            db = get_db()
            rows = db.execute("SELECT * FROM coupons ORDER BY id DESC").fetchall()
            db.close()
            json_response(self, {"ok": True, "coupons": [dict(r) for r in rows]})

        elif path == "/api/admin/rebate-tiers":
            user = self.require_admin()
            if not user: return
            db = get_db()
            rows = db.execute("SELECT * FROM rebate_tiers ORDER BY min_amount ASC").fetchall()
            db.close()
            json_response(self, {"ok": True, "tiers": [dict(r) for r in rows]})

        elif path == "/api/admin/balance-logs":
            user = self.require_admin()
            if not user: return
            db = get_db()
            rows = db.execute("""
                SELECT bl.*, u.phone as user_phone
                FROM balance_logs bl LEFT JOIN users u ON bl.user_id=u.id
                ORDER BY bl.id DESC
            """).fetchall()
            db.close()
            json_response(self, {"ok": True, "logs": [dict(r) for r in rows]})

        elif path.startswith("/api/admin/products/") and path.endswith("/qrcode"):
            user = self.require_admin()
            if not user: return
            pid = int(path.split("/")[4])
            db = get_db()
            product = db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
            if not product:
                db.close()
                return json_response(self, {"ok": False, "msg": "商品不存在"})
            product = dict(product)
            qr_data = "PRODUCT:{}|NAME:{}|PRICE:{}".format(product["id"], product["name"], product["price"])
            db.close()
            json_response(self, {"ok": True, "product": product, "qr_data": qr_data,
                                "qr_url": "https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=" + qr_data})
        else:
            json_response(self, {"ok": False, "msg": "Not found"}, 404)


    def _route_post(self, path, params):
        data = read_body(self)

        if path == "/api/register":
            phone = (data.get("phone") or "").strip()
            password = (data.get("password") or "").strip()
            nickname = (data.get("nickname") or "").strip() or phone
            invited_by = (data.get("invited_by") or "").strip().upper()
            if not phone or not password:
                return json_response(self, {"ok": False, "msg": "手机号和密码不能为空"})
            if len(password) < 6:
                return json_response(self, {"ok": False, "msg": "密码至少6位"})
            db = get_db()
            if db.execute("SELECT id FROM users WHERE phone=?", (phone,)).fetchone():
                db.close()
                return json_response(self, {"ok": False, "msg": "该手机号已注册"})
            if invited_by:
                inviter = db.execute("SELECT * FROM users WHERE invitation_code=? AND is_admin=0", (invited_by,)).fetchone()
                if not inviter:
                    db.close()
                    return json_response(self, {"ok": False, "msg": "邀请码不存在"})
                max_inv = db.execute("SELECT value FROM settings WHERE key='max_invitees'").fetchone()
                if max_inv:
                    max_count = int(max_inv["value"])
                    if max_count > 0:
                        cnt = db.execute("SELECT COUNT(*) as c FROM users WHERE invited_by=?", (invited_by,)).fetchone()["c"]
                        if cnt >= max_count:
                            db.close()
                            return json_response(self, {"ok": False, "msg": "该用户邀请人数已达上限"})
            code = gen_invite_code(phone)
            db.execute("INSERT INTO users(phone,password_hash,nickname,invitation_code,invited_by) VALUES(?,?,?,?,?)",
                       (phone, hash_pw(password), nickname, code, invited_by or None))
            db.commit()
            user = db.execute("SELECT * FROM users WHERE phone=?", (phone,)).fetchone()
            db.close()
            json_response(self, {"ok": True, "user": dict(user)})

        elif path == "/api/login":
            phone = (data.get("phone") or "").strip()
            password = (data.get("password") or "").strip()
            if not phone or not password:
                return json_response(self, {"ok": False, "msg": "手机号和密码不能为空"})
            db = get_db()
            user = db.execute("SELECT * FROM users WHERE phone=?", (phone,)).fetchone()
            db.close()
            if not user or user["password_hash"] != hash_pw(password):
                return json_response(self, {"ok": False, "msg": "手机号或密码错误"})
            json_response(self, {"ok": True, "user": dict(user)})

        elif path == "/api/orders":
            user = self.require_login()
            if not user: return
            product_id = data.get("product_id")
            coupon_code = (data.get("coupon_code") or "").strip().upper()
            db = get_db()
            product = db.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
            if not product:
                db.close()
                return json_response(self, {"ok": False, "msg": "商品不存在"})
            if product["stock"] <= 0:
                db.close()
                return json_response(self, {"ok": False, "msg": "商品库存不足"})
            amount = product["price"]
            discount = 0.0

            if coupon_code:
                coupon = db.execute("SELECT * FROM coupons WHERE code=? AND is_active=1", (coupon_code,)).fetchone()
                if not coupon:
                    db.close()
                    return json_response(self, {"ok": False, "msg": "优惠券不存在或已失效"})
                if coupon["expiry_date"] and coupon["expiry_date"] < datetime.now().strftime("%Y-%m-%d"):
                    db.close()
                    return json_response(self, {"ok": False, "msg": "优惠券已过期"})
                if coupon["usage_limit"] > 0 and coupon["used_count"] >= coupon["usage_limit"]:
                    db.close()
                    return json_response(self, {"ok": False, "msg": "优惠券已被领完"})
                if coupon["min_purchase"] > 0 and amount < coupon["min_purchase"]:
                    db.close()
                    return json_response(self, {"ok": False, "msg": "未达到最低消费 ¥{}".format(coupon["min_purchase"])})
                uc = db.execute("SELECT * FROM user_coupons WHERE user_id=? AND coupon_id=? AND used=0",
                               (user["id"], coupon["id"])).fetchone()
                if not uc:
                    db.close()
                    return json_response(self, {"ok": False, "msg": "你还没有领取该优惠券"})
                if coupon["discount_type"] == "percentage":
                    discount = round(amount * coupon["discount_value"] / 100.0, 2)
                else:
                    discount = min(coupon["discount_value"], amount)
                db.execute("UPDATE coupons SET used_count=used_count+1 WHERE id=?", (coupon["id"],))
                db.execute("UPDATE user_coupons SET used=1 WHERE id=?", (uc["id"],))

            final_amount = round(amount - discount, 2)
            user_balance = user.get("balance", 0)
            if user_balance < final_amount:
                db.close()
                return json_response(self, {"ok": False, "msg": "余额不足，当前余额 ¥{}，需支付 ¥{}".format(user_balance, final_amount)})

            db.execute("UPDATE users SET balance=balance-? WHERE id=?", (final_amount, user["id"]))
            db.execute("INSERT INTO orders(user_id,product_id,amount,discount,coupon_code) VALUES(?,?,?,?,?)",
                       (user["id"], product_id, final_amount, discount, coupon_code))
            db.execute("UPDATE products SET stock=stock-1 WHERE id=?", (product_id,))
            db.execute("INSERT INTO balance_logs(user_id,amount,type,reason) VALUES(?,?,?,?)",
                       (user["id"], -final_amount, "purchase", "购买: " + product["name"]))

            # Rebate
            ib = user.get("invited_by")
            if ib:
                inviter = db.execute("SELECT * FROM users WHERE invitation_code=? AND is_admin=0", (ib,)).fetchone()
                if inviter:
                    rate_row = db.execute("SELECT value FROM settings WHERE key='rebate_rate'").fetchone()
                    mode_row = db.execute("SELECT value FROM settings WHERE key='rebate_mode'").fetchone()
                    fixed_row = db.execute("SELECT value FROM settings WHERE key='fixed_rebate'").fetchone()
                    rate = float(rate_row["value"]) / 100.0 if rate_row else 0.1
                    mode = mode_row["value"] if mode_row else "percentage"
                    rebate_amount = 0.0
                    if mode == "fixed":
                        rebate_amount = float(fixed_row["value"]) if fixed_row else 5.0
                    elif mode == "tiered":
                        tiers = db.execute("SELECT * FROM rebate_tiers ORDER BY min_amount DESC").fetchall()
                        for t in tiers:
                            if amount >= t["min_amount"]:
                                rebate_amount = round(amount * t["rate"], 2)
                                break
                        if rebate_amount == 0:
                            rebate_amount = round(amount * rate, 2)
                    else:
                        rebate_amount = round(amount * rate, 2)

                    if rebate_amount > 0:
                        oid = db.execute("SELECT last_insert_rowid()").fetchone()[0]
                        db.execute("INSERT INTO rebates(from_user_id,to_user_id,order_id,amount,rebate_type) VALUES(?,?,?,?,?)",
                                   (user["id"], inviter["id"], oid, rebate_amount, mode))
                        db.execute("UPDATE users SET balance=balance+? WHERE id=?", (rebate_amount, inviter["id"]))
                        db.execute("INSERT INTO balance_logs(user_id,amount,type,reason) VALUES(?,?,?,?)",
                                   (inviter["id"], rebate_amount, "rebate", "返利来自: " + user["phone"]))

            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "购买成功，实付 ¥{}".format(final_amount)})

        elif path == "/api/coupons/claim":
            user = self.require_login()
            if not user: return
            coupon_id = data.get("coupon_id")
            db = get_db()
            coupon = db.execute("SELECT * FROM coupons WHERE id=? AND is_active=1", (coupon_id,)).fetchone()
            if not coupon:
                db.close()
                return json_response(self, {"ok": False, "msg": "优惠券不存在"})
            if coupon["usage_limit"] > 0 and coupon["used_count"] >= coupon["usage_limit"]:
                db.close()
                return json_response(self, {"ok": False, "msg": "优惠券已被领完"})
            if db.execute("SELECT id FROM user_coupons WHERE user_id=? AND coupon_id=?", (user["id"], coupon_id)).fetchone():
                db.close()
                return json_response(self, {"ok": False, "msg": "你已经领取过该优惠券"})
            db.execute("INSERT INTO user_coupons(user_id,coupon_id) VALUES(?,?)", (user["id"], coupon_id))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "领取成功"})

        elif path == "/api/admin/users":
            user = self.require_admin()
            if not user: return
            phone = (data.get("phone") or "").strip()
            password = (data.get("password") or "").strip()
            nickname = data.get("nickname", phone)
            if not phone or not password:
                return json_response(self, {"ok": False, "msg": "手机号和密码不能为空"})
            db = get_db()
            if db.execute("SELECT id FROM users WHERE phone=?", (phone,)).fetchone():
                db.close()
                return json_response(self, {"ok": False, "msg": "手机号已存在"})
            code = gen_invite_code(phone)
            db.execute("INSERT INTO users(phone,password_hash,nickname,invitation_code,invited_by) VALUES(?,?,?,?,?)",
                       (phone, hash_pw(password), nickname, code, None))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "添加成功"})

        elif path == "/api/admin/products":
            user = self.require_admin()
            if not user: return
            name = (data.get("name") or "").strip()
            if not name:
                return json_response(self, {"ok": False, "msg": "商品名称不能为空"})
            db = get_db()
            db.execute("INSERT INTO products(name,description,price,image,qr_code,stock) VALUES(?,?,?,?,?,?)",
                       (name, data.get("description", ""), float(data.get("price", 0)),
                        data.get("image", ""), data.get("qr_code", ""), int(data.get("stock", 0))))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "添加成功"})

        elif path == "/api/admin/coupons":
            user = self.require_admin()
            if not user: return
            code = (data.get("code") or "").strip().upper()
            if not code:
                return json_response(self, {"ok": False, "msg": "优惠券代码不能为空"})
            db = get_db()
            if db.execute("SELECT id FROM coupons WHERE code=?", (code,)).fetchone():
                db.close()
                return json_response(self, {"ok": False, "msg": "优惠券代码已存在"})
            db.execute("""
                INSERT INTO coupons(code,discount_type,discount_value,min_purchase,usage_limit,expiry_date)
                VALUES(?,?,?,?,?,?)
            """, (code, data.get("discount_type", "percentage"), float(data.get("discount_value", 0)),
                  float(data.get("min_purchase", 0)), int(data.get("usage_limit", 0)),
                  data.get("expiry_date") or None))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "创建成功"})

        elif path == "/api/admin/coupons/grant":
            user = self.require_admin()
            if not user: return
            coupon_id = data.get("coupon_id")
            user_ids = data.get("user_ids", [])
            if not coupon_id or not user_ids:
                return json_response(self, {"ok": False, "msg": "参数错误"})
            db = get_db()
            count = 0
            for uid in user_ids:
                if not db.execute("SELECT id FROM user_coupons WHERE user_id=? AND coupon_id=?", (uid, coupon_id)).fetchone():
                    db.execute("INSERT INTO user_coupons(user_id,coupon_id) VALUES(?,?)", (uid, coupon_id))
                    count += 1
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "已发放给 {} 位用户".format(count)})

        elif path == "/api/admin/rebate-tiers":
            user = self.require_admin()
            if not user: return
            db = get_db()
            db.execute("INSERT INTO rebate_tiers(min_amount,rate) VALUES(?,?)",
                       (float(data.get("min_amount", 0)), float(data.get("rate", 0))))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "添加成功"})
        else:
            json_response(self, {"ok": False, "msg": "Not found"}, 404)

    def _route_put(self, path, params):
        data = read_body(self)

        if path.startswith("/api/admin/coupons/") and path.endswith("/toggle"):
            user = self.require_admin()
            if not user: return
            cid = int(path.split("/")[4])
            db = get_db()
            coupon = db.execute("SELECT * FROM coupons WHERE id=?", (cid,)).fetchone()
            if not coupon:
                db.close()
                return json_response(self, {"ok": False, "msg": "优惠券不存在"})
            db.execute("UPDATE coupons SET is_active=? WHERE id=?", (0 if coupon["is_active"] else 1, cid))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "状态已更新"})

        elif path.startswith("/api/admin/users/") and path.endswith("/balance"):
            user = self.require_admin()
            if not user: return
            uid = int(path.split("/")[4])
            amount = float(data.get("amount", 0))
            reason = (data.get("reason") or "").strip()
            if amount <= 0:
                return json_response(self, {"ok": False, "msg": "金额必须大于0"})
            db = get_db()
            db.execute("UPDATE users SET balance=balance+? WHERE id=?", (amount, uid))
            db.execute("INSERT INTO balance_logs(user_id,amount,type,reason) VALUES(?,?,?,?)",
                       (uid, amount, "admin_add", reason or "管理员充值"))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "充值成功，金额 ¥{}".format(amount)})

        elif path.startswith("/api/admin/users/") and path.endswith("/password"):
            user = self.require_admin()
            if not user: return
            uid = int(path.split("/")[4])
            new_pw = data.get("password", "123456")
            db = get_db()
            db.execute("UPDATE users SET password_hash=? WHERE id=?", (hash_pw(new_pw), uid))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "密码已重置"})

        elif path.startswith("/api/admin/users/") and "/password" not in path and "/balance" not in path:
            user = self.require_admin()
            if not user: return
            uid = int(path.split("/")[4])
            new_phone = (data.get("phone") or "").strip()
            new_nickname = (data.get("nickname") or "").strip()
            if not new_phone:
                return json_response(self, {"ok": False, "msg": "手机号不能为空"})
            db = get_db()
            existing = db.execute("SELECT id FROM users WHERE phone=? AND id!=?", (new_phone, uid)).fetchone()
            if existing:
                db.close()
                return json_response(self, {"ok": False, "msg": "该手机号已被其他用户使用"})
            old_user = db.execute("SELECT phone FROM users WHERE id=?", (uid,)).fetchone()
            if old_user and old_user["phone"] != new_phone:
                new_code = gen_invite_code(new_phone)
                db.execute("UPDATE users SET phone=?, nickname=?, invitation_code=? WHERE id=?",
                          (new_phone, new_nickname or new_phone, new_code, uid))
            else:
                db.execute("UPDATE users SET phone=?, nickname=? WHERE id=?",
                          (new_phone, new_nickname or new_phone, uid))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "更新成功"})

        elif path.startswith("/api/admin/products/"):
            user = self.require_admin()
            if not user: return
            pid = int(path.split("/")[4])
            db = get_db()
            db.execute("UPDATE products SET name=?,description=?,price=?,image=?,qr_code=?,stock=? WHERE id=?",
                       (data.get("name"), data.get("description"), float(data.get("price", 0)),
                        data.get("image"), data.get("qr_code", ""), int(data.get("stock", 0)), pid))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "更新成功"})

        elif path == "/api/admin/settings":
            user = self.require_admin()
            if not user: return
            db = get_db()
            for k, v in data.items():
                db.execute("INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)", (k, str(v)))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "设置已更新"})
        else:
            json_response(self, {"ok": False, "msg": "Not found"}, 404)

    def _route_delete(self, path, params):
        if path.startswith("/api/admin/coupons/") and "/toggle" not in path:
            user = self.require_admin()
            if not user: return
            cid = int(path.split("/")[4])
            db = get_db()
            db.execute("DELETE FROM user_coupons WHERE coupon_id=?", (cid,))
            db.execute("DELETE FROM coupons WHERE id=?", (cid,))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "删除成功"})

        elif path.startswith("/api/admin/rebate-tiers/"):
            user = self.require_admin()
            if not user: return
            tid = int(path.split("/")[4])
            db = get_db()
            db.execute("DELETE FROM rebate_tiers WHERE id=?", (tid,))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "删除成功"})

        elif path.startswith("/api/admin/users/"):
            user = self.require_admin()
            if not user: return
            uid = int(path.split("/")[4])
            if uid == user["id"]:
                return json_response(self, {"ok": False, "msg": "不能删除自己"})
            db = get_db()
            db.execute("DELETE FROM balance_logs WHERE user_id=?", (uid,))
            db.execute("DELETE FROM user_coupons WHERE user_id=?", (uid,))
            db.execute("DELETE FROM rebates WHERE from_user_id=? OR to_user_id=?", (uid, uid))
            db.execute("DELETE FROM orders WHERE user_id=?", (uid,))
            db.execute("DELETE FROM users WHERE id=?", (uid,))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "删除成功"})

        elif path.startswith("/api/admin/products/"):
            user = self.require_admin()
            if not user: return
            pid = int(path.split("/")[4])
            db = get_db()
            db.execute("DELETE FROM products WHERE id=?", (pid,))
            db.commit()
            db.close()
            json_response(self, {"ok": True, "msg": "删除成功"})
        else:
            json_response(self, {"ok": False, "msg": "Not found"}, 404)

    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    init_db()
    server = HTTPServer((HOST, PORT), APIHandler)
    print("Backend running on http://{}:{}".format(HOST, PORT))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
        print("Server stopped.")



