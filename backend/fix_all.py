import re

with open(r"C:\Users\13703\Desktop\购物系统\backend\app.py", "rb") as f:
    raw = f.read()

# Find ALL patterns: Chinese UTF-8 byte(s) followed by 0x3f 0x7d 0x29
# Pattern: any multi-byte UTF-8 char followed by ?})
# UTF-8 multi-byte sequences start with 0xe0-0xef (3 bytes) or 0xf0-0xf7 (4 bytes)

# We need to replace 3f 7d 29 with 22 7d 29 where 3f is preceded by a complete UTF-8 sequence
result = bytearray()
i = 0
count = 0
while i < len(raw):
    # Check if we're at a position where raw[i] is the last byte of a UTF-8 Chinese char
    # and raw[i+1] is 0x3f, raw[i+2] is 0x7d, raw[i+3] is 0x29
    if i + 3 < len(raw) and raw[i+1] == 0x3f and raw[i+2] == 0x7d and raw[i+3] == 0x29:
        # Check if raw[i] is a continuation byte (0x80-0xbf) or a lead byte ending a multi-byte seq
        if 0x80 <= raw[i] <= 0xbf:
            # This is likely a continuation byte of a Chinese UTF-8 char
            # Replace 0x3f with 0x22 (closing quote)
            result.append(raw[i])
            result.append(0x22)  # Replace ? with "
            result.append(0x7d)
            result.append(0x29)
            i += 4
            count += 1
            continue
    result.append(raw[i])
    i += 1

with open(r"C:\Users\13703\Desktop\购物系统\backend\app.py", "wb") as f:
    f.write(bytes(result))
print(f"Fixed {count} unterminated string patterns")

# Now verify
import py_compile
try:
    py_compile.compile(r"C:\Users\13703\Desktop\购物系统\backend\app.py", doraise=True)
    print("COMPILE SUCCESS!")
except py_compile.PyCompileError as e:
    print(f"Compile error (may need more fixes): {e}")