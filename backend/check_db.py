import sqlite3
db = sqlite3.connect(r"C:\Users\13703\Desktop\购物系统\backend\shop.db")
db.row_factory = sqlite3.Row

# Check rebates
rows = db.execute("SELECT * FROM rebates").fetchall()
print(f"Rebates in DB: {len(rows)}")
for r in rows:
    from_user = db.execute("SELECT phone FROM users WHERE id=?", (r['from_user_id'],)).fetchone()
    to_user = db.execute("SELECT phone FROM users WHERE id=?", (r['to_user_id'],)).fetchone()
    print(f"  #{r['id']}: from={from_user['phone']} to={to_user['phone']} amount={r['amount']}")

# Check B's invited_by
b = db.execute("SELECT * FROM users WHERE phone='13900000004'").fetchone()
a = db.execute("SELECT * FROM users WHERE phone='13900000003'").fetchone()
print(f"\nUser A: id={a['id']}, code={a['invitation_code']}")
print(f"User B: id={b['id']}, invited_by={b['invited_by']}")

# Check orders
orders = db.execute("SELECT * FROM orders").fetchall()
print(f"\nOrders: {len(orders)}")
for o in orders:
    print(f"  #{o['id']}: user_id={o['user_id']} amount={o['amount']}")

# Check A's total bought
ab = db.execute("SELECT COALESCE(SUM(amount),0) as t FROM orders WHERE user_id=? AND status='paid'", (a['id'],)).fetchone()
ar = db.execute("SELECT COALESCE(SUM(amount),0) as t FROM rebates WHERE to_user_id=?", (a['id'],)).fetchone()
print(f"\nA bought: {ab['t']}, A rebate received: {ar['t']}, available: {ab['t'] - ar['t']}")
db.close()
