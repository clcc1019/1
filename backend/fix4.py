with open(r"C:\Users\13703\Desktop\????\backend\app.py", "rb") as f:
    raw = f.read()

# Replace: e4 bd 8d 3f 7d 29 -> e4 bd 8d 22 7d 29  (??)}  ->  ?"})
raw = raw.replace(b'\xe4\xbd\x8d\x3f\x7d\x29', b'\xe4\xbd\x8d\x22\x7d\x29')

# Replace: e5 86 8c 3f 7d 29 -> e5 86 8c 22 7d 29  (??)}  ->  ?"})
raw = raw.replace(b'\xe5\x86\x8c\x3f\x7d\x29', b'\xe5\x86\x8c\x22\x7d\x29')

with open(r"C:\Users\13703\Desktop\????\backend\app.py", "wb") as f:
    f.write(raw)

print("Byte fixes done")

import py_compile
try:
    py_compile.compile(r"C:\Users\13703\Desktop\????\backend\app.py", doraise=True)
    print("COMPILE SUCCESS!")
except py_compile.PyCompileError as e:
    print(f"Error: {e}")
