import urllib.request, json

def req(method, path, body=None):
    url = f"http://localhost:5000{path}"
    data = json.dumps(body).encode() if body else None
    r = urllib.request.Request(url, data=data, method=method)
    r.add_header("Content-Type", "application/json")
    try:
        resp = urllib.request.urlopen(r, timeout=5)
        return resp.status, json.loads(resp.read())
    except Exception as e:
        return None, str(e)

# Test login
code, resp = req("POST", "/api/login", {"phone": "admin", "password": "admin123"})
print(f"Login: {code} - {resp}")

# Test index
code, resp = req("GET", "/")
print(f"Index: {code} - bytes={len(str(resp))}")

# Test CSS
code, resp = req("GET", "/static/style.css")
print(f"CSS: {code} - type={type(resp).__name__}")
