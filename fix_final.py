p = r"C:\Users\13703\Desktop\购物系统\backend\app.py"
with open(p, 'rb') as f:
    data = f.read()

# The problematic pattern is bytes: key=\\"xxx\\" -> hex: 3d5c5c22...5c5c22
# We fix by replacing the whole query fragment
# Use byte-level replacement with specific hex
import re

# Pattern 1: key=\\"max_invitees\\"  -> key='max_invitees'
old = b'WHERE key=\\\\"max_invitees\\\\""'
new = b"WHERE key='max_invitees'"
assert old in data, f"Pattern 1 not found! Search: {old}"
data = data.replace(old, new)

# Pattern 2: key=\\"rebate_rate\\"
old = b'WHERE key=\\\\"rebate_rate\\\\""'
new = b"WHERE key='rebate_rate'"
assert old in data, f"Pattern 2 not found!"
data = data.replace(old, new)

# Pattern 3: key=\\"rebate_mode\\"
old = b'WHERE key=\\\\"rebate_mode\\\\""'
new = b"WHERE key='rebate_mode'"
assert old in data, f"Pattern 3 not found!"
data = data.replace(old, new)

# Pattern 4: key=\\"fixed_rebate\\"
old = b'WHERE key=\\\\"fixed_rebate\\\\""'
new = b"WHERE key='fixed_rebate'"
assert old in data, f"Pattern 4 not found!"
data = data.replace(old, new)

with open(p, 'wb') as f:
    f.write(data)
print('All 4 patterns fixed successfully!')
