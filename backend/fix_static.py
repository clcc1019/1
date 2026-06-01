import os

APP = os.path.join(r'C:\Users\13703\Desktop\购物系统\backend', 'app.py')
with open(APP, 'r', encoding='utf-8') as f:
    content = f.read()

# Remove BOM
if content.startswith('\ufeff'):
    content = content[1:]

# Replace EXT_MAP reference with inline definition
old = '\n            ct = EXT_MAP.get(ext, "application/octet-stream")'
new = '\n            ct = {".html":"text/html",".css":"text/css",".js":"application/javascript",".jsx":"application/javascript","png":"image/png","svg":"image/svg+xml"}.get(ext, "") or "application/octet-stream"'
content = content.replace(old, new)

with open(APP, 'w', encoding='utf-8') as f:
    f.write(content)
print('Fixed EXT_MAP reference')
