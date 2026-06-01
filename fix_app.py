import os
p = os.path.join(os.environ['USERPROFILE'], 'Desktop', '购物系统', 'backend', 'app.py')
print(f'Reading: {p}')
with open(p, 'rb') as f:
    data = f.read()
print(f'File size: {len(data)} bytes')

# Check for problematic patterns
for pattern in [b'max_invitees', b'rebate_rate', b'rebate_mode', b'fixed_rebate']:
    idx = data.find(pattern)
    if idx >= 0:
        snippet = data[max(0,idx-10):idx+len(pattern)+10]
        print(f'Found {pattern} context: {snippet}')

# Fix: replace key=\\"xxx\\" with key='xxx'
data = data.replace(b'key=\\"max_invitees\\"', b"key='max_invitees'")
data = data.replace(b'key=\\"rebate_rate\\"', b"key='rebate_rate'")
data = data.replace(b'key=\\"rebate_mode\\"', b"key='rebate_mode'")
data = data.replace(b'key=\\"fixed_rebate\\"', b"key='fixed_rebate'")

with open(p, 'wb') as f:
    f.write(data)
print('Fixed!')
