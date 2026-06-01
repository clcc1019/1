p = r"C:\Users\13703\Desktop\购物系统\backend\app.py"
with open(p, 'rb') as f:
    data = f.read()

# Fix triple backslash patterns
data = data.replace(b'key=\\\\\\"max_invitees\\\\\\"', b"key='max_invitees'")
data = data.replace(b'key=\\\\\\"rebate_rate\\\\\\"', b"key='rebate_rate'")
data = data.replace(b'key=\\\\\\"rebate_mode\\\\\\"', b"key='rebate_mode'")
data = data.replace(b'key=\\\\\\"fixed_rebate\\\\\\"', b"key='fixed_rebate'")

# Verify
remaining = 0
pos = 0
while True:
    idx = data.find(b'\\\\"', pos)
    if idx == -1: break
    start = max(0, idx - 20)
    end = min(len(data), idx + 20)
    context = data[start:end]
    if b'key=' in context or b'settings' in context:
        remaining += 1
    pos = idx + 1

print(f'Remaining problematic patterns in SQL context: {remaining}')
with open(p, 'wb') as f:
    f.write(data)
print('Fixed!')
