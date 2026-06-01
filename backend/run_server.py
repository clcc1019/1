import sys, os, traceback
sys.path.insert(0, r"C:\Users\13703\Desktop\购物系统\backend")
os.chdir(r"C:\Users\13703\Desktop\购物系统\backend")
try:
    exec(open(r"C:\Users\13703\Desktop\购物系统\backend\app.py", encoding="utf-8").read())
except Exception as e:
    with open(r"C:\Users\13703\Desktop\购物系统\backend\crash.log", "w", encoding="utf-8") as f:
        traceback.print_exc(file=f)
    print(f"CRASH: {e}")
