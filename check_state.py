import os
OUT = os.path.join(os.environ["USERPROFILE"], "Desktop", "购物系统", "backend", "static", "app.jsx")

# Read the original fixed file and extend it
with open(OUT, "r", encoding="utf-8") as f:
    orig = f.read()

# Check current state
print(f"Current file size: {len(orig)} chars")
print(f"Has Admin: {'function Admin(' in orig}")
print(f"Has Coupons in Admin: {'loadCoupons' in orig}")
print(f"Has apiCall: {'authHeaders()' in orig}")
