import subprocess, threading, time, json, urllib.request, sys, os

os.chdir(r"C:\Users\13703\Desktop\购物系统\backend")
BASE = "http://localhost:5000"

# Start server
proc = subprocess.Popen(
    [sys.executable, r"C:\Users\13703\Desktop\购物系统\backend\app.py"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL
)

def api(method, path, body=None, token=None):
    url = f"{BASE}{path}"
    data = json.dumps(body).encode() if body else None
    r = urllib.request.Request(url, data=data, method=method)
    r.add_header("Content-Type", "application/json")
    if token: r.add_header("Authorization", f"Bearer {token}")
    resp = urllib.request.urlopen(r, timeout=5)
    ct = resp.headers.get("Content-Type", "")
    if "json" in ct:
        return resp.status, json.loads(resp.read())
    return resp.status, {"_raw": len(resp.read())}

# Wait for server
for i in range(10):
    time.sleep(1)
    try:
        urllib.request.urlopen(urllib.request.Request(BASE), timeout=2)
        print(f"Server ready (after {i+1}s)")
        break
    except:
        pass

print("\n=== E2E Test ===\n")

# 1. Login admin
code, resp = api("POST", "/api/login", {"phone": "admin", "password": "admin123"})
print(f"[1] Admin login: {code}, ok={resp.get('ok')}")
token = str(resp["user"]["id"])

# 2. Register A
code, resp = api("POST", "/api/register", {"phone": "13900000001", "password": "test1234", "nickname": "用户A"})
if resp.get("ok"):
    a = resp["user"]
    print(f"[2] Register A: OK, code={a['invitation_code']}")
else:
    code, resp = api("POST", "/api/login", {"phone": "13900000001", "password": "test1234"})
    a = resp["user"]; print(f"[2] Login A: OK, code={a['invitation_code']}")

# 3. Register B
code, resp = api("POST", "/api/register", {"phone": "13900000002", "password": "test1234", "nickname": "用户B", "invited_by": a["invitation_code"]})
if resp.get("ok"):
    b = resp["user"]
    print(f"[3] Register B: OK")
else:
    code, resp = api("POST", "/api/login", {"phone": "13900000002", "password": "test1234"})
    b = resp["user"]; print(f"[3] Login B: OK, msg={resp.get('msg','')}")

# 4. Add product
code, resp = api("POST", "/api/admin/products", {"name": "测试商品套装", "description": "价值100元", "price": 100, "stock": 20}, token)
print(f"[4] Add product: {resp.get('msg')}")

# 5. Settings
code, resp = api("PUT", "/api/admin/settings", {"rebate_rate": "10", "max_invitees": "5"}, token)
print(f"[5] Settings: {resp.get('msg')}")

# 6. Get products
code, resp = api("GET", "/api/products", token=str(b["id"]))
pid = resp["products"][0]["id"] if resp.get("products") else None
print(f"[6] Products: {len(resp.get('products',[]))} items, first_id={pid}")

# 7. Buy
if pid:
    code, resp = api("POST", "/api/orders", {"product_id": pid}, str(b["id"]))
    print(f"[7] B buys: {resp.get('msg')}")

# 8. Check rebate
code, resp = api("GET", "/api/rebates", token=str(a["id"]))
if resp.get("rebates"):
    r = resp["rebates"][0]
    print(f"[8] A's rebate: {r['amount']} (from {r['from_phone']})")
    print(f"\n 返利成功! {r['from_phone']}消费100元, {r['to_phone']}获得返利{r['amount']}元")
else:
    print(f"[8] A's rebates: empty (rebate logic may not have triggered)")

# 9. Stats
code, resp = api("GET", "/api/my-stats", token=str(a["id"]))
if resp.get("ok"):
    s = resp["stats"]
    print(f"[9] A stats: bought={s['total_bought']}, rebate={s['total_rebate']}, available={s['available_rebate']}")

# 10. Admin view
code, resp = api("GET", "/api/admin/rebates", token=token)
print(f"[10] Admin rebates: {len(resp.get('rebates',[]))} total")

print("\n=== DONE ===")
proc.terminate()
