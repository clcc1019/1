import urllib.request, json
url = 'http://localhost:5000'
r = urllib.request.Request(url)
try:
    resp = urllib.request.urlopen(r, timeout=5)
    print(f'OK: {resp.status}')
except Exception as e:
    print(f'FAIL: {e}')
