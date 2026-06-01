import re, os

path = os.path.join(os.path.dirname(os.path.abspath(r"C:\Users\13703\Desktop\购物系统\backend\app.py")), "static", "app.jsx")
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

fixes = []

# 1. Remove BOM + invalid import
content = re.sub(r'\ufeffimport\s+\{[^}]+\}\s+from\s+"react"\s*;\s*\n\s*', '', content)
content = re.sub(r'^import\s+\{[^}]+\}\s+from\s+"react"\s*;\s*\n', '', content, flags=re.MULTILINE)
fixes.append("Removed BOM+import lines")

# 2. Fix <Link> tags
content = content.replace('<Link to="/register">\u7acb\u5373\u6ce8\u518c</a>', '<a href="#register">\u7acb\u5373\u6ce8\u518c</a>')
content = content.replace('<Link to="/login">\u7acb\u5373\u767b\u5f55</a>', '<a href="#login">\u7acb\u5373\u767b\u5f55</a>')
fixes.append("Fixed <Link> tags")

# 3. Fix Dashboard: const headers = {}; → authHeaders function
old = '  const headers = {};'
new = '  function authHeaders() { const t = localStorage.getItem("token"); return t ? { "Authorization": "Bearer " + t } : {}; }'
while old in content:
    content = content.replace(old, new, 1)
    fixes.append("Fixed auth headers in one component")

# 4. Replace { headers } with { ...authHeaders() }
cnt = content.count('{ headers }')
content = content.replace('{ headers }', '{ ...authHeaders() }')
if cnt: fixes.append(f"Fixed {cnt} {{ headers }} spreads")

# 5. Fix [api, user.id] → [user.id]
cnt = content.count('[api, user.id]')
content = content.replace('[api, user.id]', '[user.id]')
if cnt: fixes.append(f"Fixed {cnt} dependency arrays")

# 6. Fix handleLogin
content = content.replace("function handleLogin(userData) {", "function handleLogin(userData, token) {")
content = content.replace("localStorage.setItem('token', String(userData.id));", "localStorage.setItem('token', token || String(userData.id));")
fixes.append("Fixed handleLogin signature")

# 7. Clean excess blank lines
content = re.sub(r'\n{4,}', '\n\n\n', content)

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

# Verify
lines = content.split('\n')
warnings = []
for i, line in enumerate(lines, 1):
    s = line.strip()
    if 'import' in s and 'from "react"' in s:
        warnings.append(f"Line {i}: import remains: {s[:60]}")
    if '<Link ' in s:
        warnings.append(f"Line {i}: <Link> remains")
    if 'api, user.id' in s:
        warnings.append(f"Line {i}: [api, user.id] remains")

print(f"Applied {len(fixes)} fixes:")
for f in fixes: print(f"  OK {f}")
if warnings:
    print(f"\n{len(warnings)} warnings:")
    for w in warnings: print(f"  !! {w}")
else:
    print("\nAll checks passed!")
print(f"Final size: {len(content)} chars")
