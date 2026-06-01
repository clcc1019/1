import subprocess, threading, time, json, urllib.request, sys, os

os.chdir(r"C:\Users\13703\Desktop\购物系统\backend")
BASE = "http://localhost:5000"

proc = subprocess.Popen(
    [sys.executable, r"C:\Users\13703\Desktop\购物系统\backend\app.py"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
)

def api(method, path, body=None, token=None):
    url = f"{BASE}{path}"
    data = json.dumps(body).encode() if body else None
    r = urllib.request.Request(url, data=data, method=method)
    r.add_header("Content-Type", "application/json")
    if token: r.add_header("Authorization", f"Bearer {token}")
    resp = urllib.request.urlopen(r, timeout=5)
    ct = resp.headers.get("Content-Type", "")
    return resp.status, json.loads(resp.read()) if "json" in ct else {"_raw": len(resp.read())}

for i in range(10):
    time.sleep(0.5)
    try:
        urllib.request.urlopen(urllib.request.Request(BASE), timeout=2)
        print("Server ready")
        break
    except: pass

print("\n=== E2E Test (Corrected) ===\n")

# 1. Admin login
_, resp = api("POST", "/api/login", {"phone": "admin", "password": "admin123"})
admin_tok = str(resp["user"]["id"])
print(f"[1] Admin login OK")

# 2. Register A
_, resp = api("POST", "/api/register", {"phone": "13900000003", "password": "test1234", "nickname": "用户A"})
if resp.get("ok"):
    a = resp["user"]
else:
    _, resp = api("POST", "/api/login", {"phone": "13900000003", "password": "test1234"})
    a = resp["user"]
print(f"[2] User A: code={a['invitation_code']}")

# 3. Register B with A's code
_, resp = api("POST", "/api/register", {"phone": "13900000004", "password": "test1234", "nickname": "用户B", "invited_by": a["invitation_code"]})
if resp.get("ok"):
    b = resp["user"]
else:
    _, resp = api("POST", "/api/login", {"phone": "13900000004", "password": "test1234"})
    b = resp["user"]
print(f"[3] User B: invited_by={b.get('invited_by')}")

# 4. Admin adds product
_, resp = api("POST", "/api/admin/products", {"name": "豪华礼盒", "description": "价值100元", "price": 100, "stock": 50}, admin_tok)
print(f"[4] Product added: {resp.get('msg')}")

# 5. Set rebate settings
_, resp = api("PUT", "/api/admin/settings", {"rebate_rate": "10", "max_invitees": "5"}, admin_tok)
print(f"[5] Settings: {resp.get('msg')}")

# 6. Get products
_, resp = api("GET", "/api/products", token=str(a["id"]))
pid = resp["products"][0]["id"] if resp.get("products") else None
print(f"[6] Product id={pid}")

# 7. *** A buys first *** (needed for rebate cap)
_, resp = api("POST", "/api/orders", {"product_id": pid}, str(a["id"]))
print(f"[7] A buys: {resp.get('msg')}")

# 8. *** B buys ***
_, resp = api("POST", "/api/orders", {"product_id": pid}, str(b["id"]))
print(f"[8] B buys: {resp.get('msg')}")

# 9. Check A's rebate!
_, resp = api("GET", "/api/rebates", token=str(a["id"]))
if resp.get("rebates"):
    r = resp["rebates"][0]
    print(f"[9] 返利成功! A获得 ¥{r['amount']} (来自{r['from_phone']})")
else:
    # Check if invited_by was properly stored
    _, dbg = api("GET", "/api/my-stats", token=str(a["id"]))
    print(f"[9] A stats: {dbg.get('stats')}")
    # Check B's invited_by
    print(f"    B's invited_by field: {b.get('invited_by')}")
    print(f"    A's invite code: {a['invitation_code']}")

# 10. Admin view
_, resp = api("GET", "/api/admin/rebates", token=admin_tok)
print(f"[10] Admin rebates: {len(resp.get('rebates',[]))} total")

# Check B's invited_by field in DB
import sqlite3
db = sqlite3.connect("shop.db")
db.row_factory = sqlite3.Row
brow = db.execute("SELECT * FROM users WHERE phone='13900000004'").fetchone()
print(f"\n[DB] B's invited_by={brow['invited_by'] if brow else 'NOT FOUND'}")
arow = db.execute("SELECT * FROM users WHERE phone='13900000003'").fetchone()
print(f"[DB] A's code={arow['invitation_code'] if arow else 'NOT FOUND'}, bought={arow}")
db.close()
proc.terminate()
print("Done")
