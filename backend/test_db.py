import os, sys, sqlite3
os.chdir(r"C:\Users\13703\Desktop\购物系统\backend")
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(r"C:\Users\13703\Desktop\购物系统\backend\app.py")), "shop.db")
print(f"DB_PATH: {DB_PATH}")
print(f"DB exists: {os.path.exists(DB_PATH)}")
db = sqlite3.connect(DB_PATH)
db.row_factory = sqlite3.Row
rows = db.execute("SELECT id, phone, is_admin, nickname FROM users").fetchall()
for r in rows:
    print(f"  User: id={r['id']}, phone={r['phone']}, admin={r['is_admin']}, nick={r['nickname']}")
db.close()
