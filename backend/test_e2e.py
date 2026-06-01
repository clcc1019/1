import urllib.request, json, time

BASE = "http://localhost:5000"

def api(method, path, body=None, token=None):
    url = f"{BASE}{path}"
    data = json.dumps(body).encode() if body else None
    r = urllib.request.Request(url, data=data, method=method)
    r.add_header("Content-Type", "application/json")
    if token: r.add_header("Authorization", f"Bearer {token}")
    try:
        resp = urllib.request.urlopen(r, timeout=5)
        ct = resp.headers.get("Content-Type", "")
        if "json" in ct:
            return resp.status, json.loads(resp.read())
        raw = resp.read()
        return resp.status, {"_raw": len(raw), "_ct": ct}
    except Exception as e:
        return 0, {"error": str(e)}

print("=== 购物返利系统 E2E 测试 ===\n")

# 1. Login as admin
code, resp = api("POST", "/api/login", {"phone": "admin", "password": "admin123"})
print(f"[1] Admin login: {code}, ok={resp.get('ok')}")
assert resp.get("ok"), "Admin login failed"
token = str(resp["user"]["id"])
print(f"    Token: {token}")

# 2. Register User A (13900000001)
code, resp = api("POST", "/api/register", {"phone": "13900000001", "password": "test1234", "nickname": "用户A"})
print(f"[2] Register User A: {code}, ok={resp.get('ok')}")
if not resp.get("ok"):
    print(f"    (user may already exist, skipping)")
    # Login instead
    code, resp = api("POST", "/api/login", {"phone": "13900000001", "password": "test1234"})
    print(f"    User A login: {code}, ok={resp.get('ok')}")
    assert resp.get("ok"), "User A login failed"
    user_a = resp["user"]
else:
    user_a = resp["user"]
a_code = user_a["invitation_code"]
a_token = str(user_a["id"])
print(f"    Invite code: {a_code}")

# 3. Register User B with A's code
code, resp = api("POST", "/api/register", {"phone": "13900000002", "password": "test1234", "nickname": "用户B", "invited_by": a_code})
print(f"[3] Register User B: {code}, ok={resp.get('ok')}")
if not resp.get("ok"):
    print(f"    msg: {resp.get('msg')}")
    code, resp = api("POST", "/api/login", {"phone": "13900000002", "password": "test1234"})
    print(f"    User B login: {code}, ok={resp.get('ok')}")
    assert resp.get("ok"), "User B login failed"
    user_b = resp["user"]
else:
    user_b = resp["user"]
b_token = str(user_b["id"])
print(f"    User B token: {b_token}")

# 4. Admin adds a product
code, resp = api("POST", "/api/admin/products", {"name": "测试商品套装", "description": "价值100元的测试商品", "price": 100, "stock": 20}, token)
print(f"[4] Add product: {code}, ok={resp.get('ok')}, msg={resp.get('msg')}")

# 5. Set rebate rate to 10%
code, resp = api("PUT", "/api/admin/settings", {"rebate_rate": "10", "max_invitees": "5"}, token)
print(f"[5] Set settings: {code}, ok={resp.get('ok')}")

# 6. Get products list (to find product ID)
code, resp = api("GET", "/api/products", token=b_token)
print(f"[6] Get products: {code}, ok={resp.get('ok')}")
assert resp.get("ok"), "Get products failed"
if resp["products"]:
    pid = resp["products"][0]["id"]
    print(f"    Product ID: {pid}, name: {resp['products'][0]['name']}")

    # 7. User B buys product
    code, resp = api("POST", "/api/orders", {"product_id": pid}, b_token)
    print(f"[7] User B buys: {code}, ok={resp.get('ok')}, msg={resp.get('msg')}")

    # 8. Check User A's rebates
    code, resp = api("GET", "/api/rebates", token=a_token)
    print(f"[8] User A rebates: {code}, ok={resp.get('ok')}")
    if resp.get("ok"):
        for r in resp.get("rebates", []):
            print(f"    Rebate #{r['id']}: from={r['from_phone']}, to={r['to_phone']}, amount={r['amount']}")
        if resp["rebates"]:
            print(f"\n 回 返利生效! 用户B消费¥100, 用户A获得返利¥{resp['rebates'][0]['amount']}")

    # 9. Check User A stats
    code, resp = api("GET", "/api/my-stats", token=a_token)
    print(f"[9] User A stats: {code}, ok={resp.get('ok')}")
    if resp.get("ok"):
        s = resp["stats"]
        print(f"    Total bought: {s['total_bought']}, Total rebate: {s['total_rebate']}, Available: {s['available_rebate']}")
        print(f"    Invitee count: {s['invitee_count']}")

# 10. Admin view
code, resp = api("GET", "/api/admin/rebates", token=token)
print(f"[10] Admin rebates: {code}, count={len(resp.get('rebates', []))}")

print("\n=== 测试完成 ===")
