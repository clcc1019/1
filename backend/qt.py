import urllib.request
req = urllib.request.Request("http://localhost:5000")
try:
    resp = urllib.request.urlopen(req, timeout=3)
    print(f"SERVER_OK: {resp.status}")
except Exception as e:
    print(f"SERVER_OFFLINE: {e}")
