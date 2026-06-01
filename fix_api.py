p = r"C:\Users\13703\Desktop\购物系统\backend\static\app.jsx"
with open(p, 'r', encoding='utf-8') as f:
    content = f.read()
# Fix the authHeaders() bug
content = content.replace('headers: authHeaders()', 'headers: headers')
with open(p, 'w', encoding='utf-8') as f:
    f.write(content)
print('Fixed apiCall authHeaders bug')
