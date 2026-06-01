#!/usr/bin/env python3
# -*- coding: utf-8 -*-
TARGET = r"C:\Users\13703\Desktop\购物系统\backend\app.py"
part3 = r'''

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
                max_inv = db.execute("SELECT value FROM settings WHERE key=\\"max_invitees\\"").fetchone()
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
                    rate_row = db.execute("SELECT value FROM settings WHERE key=\\"rebate_rate\\"").fetchone()
                    mode_row = db.execute("SELECT value FROM settings WHERE key=\\"rebate_mode\\"").fetchone()
                    fixed_row = db.execute("SELECT value FROM settings WHERE key=\\"fixed_rebate\\"").fetchone()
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
'''

with open(TARGET, "a", encoding="utf-8") as f:
    f.write(part3)
print("Part 3 appended:", len(part3), "bytes")
