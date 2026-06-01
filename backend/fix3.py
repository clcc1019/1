with open(r"C:\Users\13703\Desktop\购物系统\backend\app.py", "r", encoding="utf-8") as f:
    text = f.read()

# Fix: "密码至少6位?})  ->  "密码至少6位"})
# Fix: "该手机号已注册?})  ->  "该手机号已注册"})
text = text.replace('\u5bc6\u7801\u81f3\u5c116\u4f4d\ufffd})', '\u5bc6\u7801\u81f3\u5c116\u4f4d"})')
text = text.replace('\u8be5\u624b\u673a\u53f7\u5df2\u6ce8\u518c\ufffd})', '\u8be5\u624b\u673a\u53f7\u5df2\u6ce8\u518c"})')

with open(r"C:\Users\13703\Desktop\购物系统\backend\app.py", "w", encoding="utf-8") as f:
    f.write(text)

# Verify
import py_compile
try:
    py_compile.compile(r"C:\Users\13703\Desktop\购物系统\backend\app.py", doraise=True)
    print("COMPILE SUCCESS!")
except py_compile.PyCompileError as e:
    print(f"Compile error: {e}")

# Also test import
import sys
sys.path.insert(0, r"C:\Users\13703\Desktop\购物系统\backend")
from app import init_db, APIHandler, HOST, PORT
print("IMPORT SUCCESS!")
