import urllib.request

# Quick test
req = urllib.request.Request("http://localhost:5000")
try:
    resp = urllib.request.urlopen(req, timeout=3)
    data = resp.read().decode("utf-8")
    if "react" in data.lower() or "root" in data:
        print("SERVER_OK")
    else:
        print(f"SERVER_RESPONSE: {len(data)} bytes")
except Exception as e:
    print(f"SERVER_OFFLINE: {e}")
