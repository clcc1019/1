import os

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
EXT_MAP = {".html": "text/html", ".css": "text/css", ".js": "application/javascript", ".jsx": "application/javascript", ".png": "image/png", ".svg": "image/svg+xml"}

# Add this function and route handling
content = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py"), "r", encoding="utf-8").read()

# Insert _serve_static before _route_get
insert_point = "    def _route_get(self, path, params):"
static_method = '''    def _serve_static(self, static_path):
        filepath = os.path.join(STATIC_DIR, static_path.lstrip("/"))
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

'''
content = content.replace(insert_point, static_method + "\n" + insert_point)

# Add route for / and /static/ at beginning of _route_get
old_first = '        if path == "/api/me":'
new_first = '''        if path in ("/", "/index.html"):
            return self._serve_static("index.html")
        if path.startswith("/static/"):
            return self._serve_static(path[len("/static/"):])
        if path == "/api/me":'''
content = content.replace(old_first, new_first)

# Add STATIC_DIR and EXT_MAP near the top (after DB_PATH)
content = content.replace('DB_PATH = ', 'STATIC_DIR = ' + repr(STATIC_DIR) + '\nEXT_MAP = ' + repr(EXT_MAP) + '\n\n' + 'DB_PATH = ')

open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py"), "w", encoding="utf-8").write(content)
print("Backend patched successfully")
