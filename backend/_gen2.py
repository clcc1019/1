#!/usr/bin/env python3
# -*- coding: utf-8 -*-
TARGET = r"C:\Users\13703\Desktop\购物系统\backend\app.py"
part2 = r'''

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
                "SELECT COALESCE(SUM(amount),0) as t FROM orders WHERE user_id=? AND status=\\"paid\\"",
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
'''

with open(TARGET, "a", encoding="utf-8") as f:
    f.write(part2)
print("Part 2 appended:", len(part2), "bytes")
