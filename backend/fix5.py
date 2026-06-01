with open(r"C:\Users\13703\Desktop\购物系统\backend\app.py", "rb") as f:
    raw = f.read()
raw = raw.replace(b'\xe4\xbd\x8d\x3f\x7d\x29', b'\xe4\xbd\x8d\x22\x7d\x29')
raw = raw.replace(b'\xe5\x86\x8c\x3f\x7d\x29', b'\xe5\x86\x8c\x22\x7d\x29')
with open(r"C:\Users\13703\Desktop\购物系统\backend\app.py", "wb") as f:
    f.write(raw)
print("Byte fixes done")
import py_compile
try:
    py_compile.compile(r"C:\Users\13703\Desktop\购物系统\backend\app.py", doraise=True)
    print("COMPILE SUCCESS!")
except py_compile.PyCompileError as e:
    print(f"Error: {e}")