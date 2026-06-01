import re

with open(r"C:\Users\13703\Desktop\购物系统\backend\app.py", "r", encoding="utf-8") as f:
    text = f.read()

# The corruption is: original Chinese UTF-8 bytes -> read as Latin-1 -> re-encoded as UTF-8
# To fix: encode each char back to Latin-1 bytes, then decode as UTF-8
# But this doesn't work cleanly. Instead, we use known mappings.

# Read the file, fix known broken patterns
# Pattern: lines where Chinese string ends with ?})  (missing closing quote)

fixes = [
    # (garbled_pattern_in_file, correct_text)
    ('"瀵嗙爜鑷冲皯6浣?})', '"密码至少6位"})'),
    ('"璇ユ墜鏈哄彿宸叉敞鍐?})', '"该手机号已注册"})'),
]

for old, new in fixes:
    if old in text:
        text = text.replace(old, new)
        print(f"FIXED: {new[:20]}...")

# Also check for any remaining garbled lines that end with ?})
# These are lines where the double-quote before }) was corrupted
import re as regex
lines = text.split("\n")
for i, line in enumerate(lines):
    stripped = line.rstrip()
    if "?})" in stripped or "?})" in stripped.replace("\ufffd", "?"):
        print(f"Line {i+1} still has issues: {stripped[:100]}")

with open(r"C:\Users\13703\Desktop\购物系统\backend\app.py", "w", encoding="utf-8") as f:
    f.write(text)

# Verify
import py_compile
try:
    py_compile.compile(r"C:\Users\13703\Desktop\购物系统\backend\app.py", doraise=True)
    print("COMPILE SUCCESS!")
except py_compile.PyCompileError as e:
    print(f"Compile error: {e}")
