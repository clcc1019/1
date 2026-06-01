p = r"C:\Users\13703\Desktop\购物系统\backend\app.py"
with open(p, 'rb') as f:
    data = f.read()

# Dump hex around position 19871
for pos in [19871, 25220, 25332, 25445]:
    start = max(0, pos - 2)
    end = min(len(data), pos + 30)
    chunk = data[start:end]
    print(f'Pos {pos}: hex={chunk.hex()} repr={repr(chunk)}')
