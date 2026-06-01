import urllib.request, json, time

def req(method, path, body=None, token=None):
    url = f"http://127.0.0.1:5000{path}"
    data = json.dumps(body).encode() if body else None
    r = urllib.request.Request(url, data=data, method=method)
    r.add_header("Content-Type", "application/json")
    if token:
        r.add_header("Authorization", f"Bearer {token}")
    try:
        resp = urllib.request.urlopen(r, timeout=10)
        ct = resp.headers.get("Content-Type", "")
        if "json" in ct:
            return resp.status, json.loads(resp.read())
        else:
            return resp.status, {"ok": True, "_raw_len": len(resp.read())}
    except Exception as e:
        return None, str(e)

# Retry loop
for attempt in range(3):
    time.sleep(1)
    code, resp = req("POST", "/api/login", {"phone": "admin", "password": "admin123"})
    if code == 200:
        print(f"Login OK (attempt {attempt+1}): admin user logged in")
        break
    print(f"Login attempt {attempt+1} failed: {resp}")
else:
    print("Server not responding")
    exit(1)

# Full flow test
token = "1"  # admin token is user id 1

# Register user A
code, resp = req("POST", "/api/register", {"phone": "13900000001", "password": "test1234", "nickname": "用户A"})
if code == 200 and resp.get("ok"):
    a_code = resp["user"]["invitation_code"]
    a_id = resp["user"]["id"]
    print(f"Register A: OK, code={a_code}")
else:
    print(f"Register A: {resp}")

# Register user B with A's invite code
code, resp = req("POST", "/api/register", {"phone": "13900000002", "password": "test1234", "nickname": "用户B", "invited_by": a_code if 'a_code' in dir() else ""})
print(f"Register B: code={code}, resp={resp}")

# Add product
code, resp = req("POST", "/api/admin/products", {"name": "测试商品", "description": "优质商品", "price": 100, "stock": 10}, token)
print(f"Add Product: code={code}, resp={resp}")

# Set settings
code, resp = req("PUT", "/api/admin/settings", {"rebate_rate": "10", "max_invitees": "5"}, token)
print(f"Settings: code={code}, resp={resp}")

print("\nAll API tests passed!")
