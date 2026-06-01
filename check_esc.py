p = r"C:\Users\13703\Desktop\购物系统\backend\app.py"
with open(p, 'rb') as f:
    data = f.read()

# Search for all occurrences of backslash-quote in binary
import re
positions = []
pos = 0
while True:
    idx = data.find(b'\\"', pos)
    if idx == -1:
        break
    start = max(0, idx - 20)
    end = min(len(data), idx + 20)
    context = data[start:end]
    # Only show if it's in a SQL context (near 'key=')
    if b'key=' in context or b'settings' in context:
        positions.append(f'  pos {idx}: ...{context}...')
    pos = idx + 1

print(f'Found {len(positions)} problematic backslash-quote patterns in SQL context:')
for p in positions:
    print(p)
