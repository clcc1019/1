const express = require('express');
const path = require('path');
const cors = require('cors');
const { getDb, initDb, hashPw, genInviteCode, getUserFromToken } = require('./db');

const app = express();
app.use(cors());
app.use(express.json());

initDb();

function requireLogin(req, res, next) {
  const token = (req.headers.authorization || '').replace('Bearer ', '');
  const user = getUserFromToken(token);
  if (!user) return res.status(401).json({ ok: false, msg: '\u8bf7\u5148\u767b\u5f55' });
  req.user = user;
  next();
}

function requireAdmin(req, res, next) {
  requireLogin(req, res, () => {
    if (!req.user || !req.user.is_admin) {
      return res.status(403).json({ ok: false, msg: '\u65e0\u7ba1\u7406\u5458\u6743\u9650' });
    }
    next();
  });
}

const staticDir = path.join(__dirname, 'frontend-dist');
app.use(express.static(staticDir));

// ==================== User APIs ====================

app.post('/api/register', (req, res) => {
  const { phone, password, nickname, invited_by } = req.body;
  const p = (phone || '').trim();
  const pw = (password || '').trim();
  const nick = (nickname || '').trim() || p;
  const ib = (invited_by || '').trim().toUpperCase();
  if (!p || !pw) return res.json({ ok: false, msg: '\u624b\u673a\u53f7\u548c\u5bc6\u7801\u4e0d\u80fd\u4e3a\u7a7a' });
  if (pw.length < 6) return res.json({ ok: false, msg: '\u5bc6\u7801\u81f3\u5c116\u4f4d' });
  const d = getDb();
  if (d.prepare('SELECT id FROM users WHERE phone=?').get(p)) {
    return res.json({ ok: false, msg: '\u8be5\u624b\u673a\u53f7\u5df2\u6ce8\u518c' });
  }
  if (ib) {
    const inviter = d.prepare("SELECT * FROM users WHERE invitation_code=? AND is_admin=0").get(ib);
    if (!inviter) return res.json({ ok: false, msg: '\u9080\u8bf7\u7801\u65e0\u6548' });
    const maxInv = d.prepare("SELECT value FROM settings WHERE key='max_invitees'").get();
    const maxCount = maxInv ? parseInt(maxInv.value) : 0;
    if (maxCount > 0) {
      const cnt = d.prepare("SELECT COUNT(*) as c FROM users WHERE invited_by=?").get(ib);
      if (cnt.c >= maxCount) return res.json({ ok: false, msg: '\u8be5\u9080\u8bf7\u7801\u5df2\u8fbe\u6700\u5927\u9080\u8bf7\u4eba\u6570' });
    }
  }
  const code = genInviteCode(p);
  d.prepare('INSERT INTO users(phone,password_hash,nickname,invitation_code,invited_by) VALUES(?,?,?,?,?)')
    .run(p, hashPw(pw), nick, code, ib || null);
  const user = d.prepare('SELECT * FROM users WHERE phone=?').get(p);
  res.json({ ok: true, user });
});

app.post('/api/login', (req, res) => {
  const { phone, password } = req.body;
  const p = (phone || '').trim();
  const pw = (password || '').trim();
  if (!p || !pw) return res.json({ ok: false, msg: '\u624b\u673a\u53f7\u548c\u5bc6\u7801\u4e0d\u80fd\u4e3a\u7a7a' });
  const d = getDb();
  const user = d.prepare("SELECT * FROM users WHERE phone=?").get(p);
  if (!user || user.password_hash !== hashPw(pw)) {
    return res.json({ ok: false, msg: '\u624b\u673a\u53f7\u6216\u5bc6\u7801\u9519\u8bef' });
  }
  res.json({ ok: true, user });
});

app.get('/api/me', requireLogin, (req, res) => {
  const d = getDb();
  const user = d.prepare("SELECT * FROM users WHERE id=?").get(req.user.id);
  res.json({ ok: true, user });
});

app.get('/api/products', requireLogin, (req, res) => {
  const d = getDb();
  const products = d.prepare("SELECT * FROM products ORDER BY id DESC").all();
  res.json({ ok: true, products });
});

app.get('/api/orders', requireLogin, (req, res) => {
  const d = getDb();
  const sql = "SELECT o.*, p.name as product_name FROM orders o LEFT JOIN products p ON o.product_id=p.id WHERE o.user_id=? ORDER BY o.id DESC";
  const orders = d.prepare(sql).all(req.user.id);
  res.json({ ok: true, orders });
});

function calculateRebate(d, fromUserId, inviterId, orderId, amount) {
  const modeRow = d.prepare("SELECT value FROM settings WHERE key='rebate_mode'").get();
  const mode = modeRow ? modeRow.value : 'percentage';
  let rebateAmount = 0;
  let rebateType = mode;

  if (mode === 'fixed') {
    const fixedRow = d.prepare("SELECT value FROM settings WHERE key='fixed_rebate'").get();
    rebateAmount = fixedRow ? parseFloat(fixedRow.value) : 5;
    rebateType = 'fixed';
  } else if (mode === 'tiered') {
    const tiers = d.prepare("SELECT * FROM rebate_tiers ORDER BY min_amount ASC").all();
    let rate = 0;
    const totalBought = d.prepare("SELECT COALESCE(SUM(amount),0) as t FROM orders WHERE user_id=? AND status='paid'")
      .get(inviterId).t;
    for (const t of tiers) {
      if (totalBought >= t.min_amount) rate = t.rate;
    }
    rebateAmount = Math.round(amount * rate * 100) / 100;
    rebateType = 'tiered';
  } else {
    const rateRow = d.prepare("SELECT value FROM settings WHERE key='rebate_rate'").get();
    const rate = rateRow ? parseFloat(rateRow.value) / 100 : 0.1;
    rebateAmount = Math.round(amount * rate * 100) / 100;
    rebateType = 'percentage';
  }

  if (rebateAmount > 0) {
    const aBought = d.prepare("SELECT COALESCE(SUM(amount),0) as t FROM orders WHERE user_id=? AND status='paid'")
      .get(inviterId).t;
    const aRebate = d.prepare("SELECT COALESCE(SUM(amount),0) as t FROM rebates WHERE to_user_id=?")
      .get(inviterId).t;
    const available = aBought - aRebate;
    if (available > 0) {
      const actual = Math.min(rebateAmount, available);
      d.prepare("INSERT INTO rebates(from_user_id,to_user_id,order_id,amount,rebate_type) VALUES(?,?,?,?,?)")
        .run(fromUserId, inviterId, orderId, actual, rebateType);
      d.prepare("UPDATE users SET balance=balance+? WHERE id=?").run(actual, inviterId);
      d.prepare("INSERT INTO balance_logs(user_id,amount,type,reason) VALUES(?,?,?,?)")
        .run(inviterId, actual, 'rebate', '\u8fd4\u5229\u6536\u5165 #' + orderId);
    }
  }
}

app.post('/api/orders', requireLogin, (req, res) => {
  const { product_id, coupon_code } = req.body;
  const d = getDb();
  const product = d.prepare("SELECT * FROM products WHERE id=?").get(product_id);
  if (!product) return res.json({ ok: false, msg: '\u5546\u54c1\u4e0d\u5b58\u5728' });
  if (product.stock <= 0) return res.json({ ok: false, msg: '\u5546\u54c1\u5e93\u5b58\u4e0d\u8db3' });

  let amount = product.price;
  let discount = 0;
  let couponId = null;

  // Handle coupon
  if (coupon_code) {
    const cc = (coupon_code || '').trim().toUpperCase();
    const coupon = d.prepare("SELECT * FROM coupons WHERE code=? AND is_active=1").get(cc);
    if (!coupon) return res.json({ ok: false, msg: '\u4f18\u60e0\u5238\u4e0d\u5b58\u5728\u6216\u5df2\u5931\u6548' });
    if (coupon.expiry_date && coupon.expiry_date < new Date().toISOString().split('T')[0]) {
      return res.json({ ok: false, msg: '\u4f18\u60e0\u5238\u5df2\u8fc7\u671f' });
    }
    if (coupon.usage_limit > 0 && coupon.used_count >= coupon.usage_limit) {
      return res.json({ ok: false, msg: '\u4f18\u60e0\u5238\u5df2\u7528\u5b8c' });
    }
    if (amount < coupon.min_purchase) {
      return res.json({ ok: false, msg: '\u6ee1' + coupon.min_purchase + '\u5143\u624d\u80fd\u4f7f\u7528\u8be5\u4f18\u60e0\u5238' });
    }
    const userCoupon = d.prepare("SELECT uc.*, c.per_user_limit FROM user_coupons uc JOIN coupons c ON c.id=uc.coupon_id WHERE uc.user_id=? AND uc.coupon_id=? AND (COALESCE(uc.grant_usage, c.per_user_limit)=0 OR uc.used_count < COALESCE(uc.grant_usage, c.per_user_limit))").get(req.user.id, coupon.id);
    if (!userCoupon) {
      return res.json({ ok: false, msg: '\u60a8\u672a\u62e5\u6709\u8be5\u4f18\u60e0\u5238\uff0c\u8bf7\u5148\u9886\u53d6' });
    }
    if (coupon.discount_type === 'percentage') {
      discount = Math.round(amount * coupon.discount_value / 100 * 100) / 100;
    } else {
      discount = Math.min(coupon.discount_value, amount);
    }
    amount = Math.round((amount - discount) * 100) / 100;
    if (amount < 0) amount = 0;
    couponId = coupon.id;
    d.prepare("UPDATE coupons SET used_count=used_count+1 WHERE id=?").run(coupon.id);
    d.prepare("UPDATE user_coupons SET used=1, used_count=used_count+1, used_at=datetime('now','localtime') WHERE id=?").run(userCoupon.id);
  }

  const result = d.prepare("INSERT INTO orders(user_id,product_id,amount,discount,coupon_id) VALUES(?,?,?,?,?)")
    .run(req.user.id, product_id, amount, discount, couponId || null);
  d.prepare("UPDATE products SET stock=stock-1 WHERE id=?").run(product_id);

  // Rebate logic
  const ib = req.user.invited_by;
  if (ib) {
    const inviter = d.prepare("SELECT * FROM users WHERE invitation_code=? AND is_admin=0").get(ib);
    if (inviter) {
      calculateRebate(d, req.user.id, inviter.id, result.lastInsertRowid, amount);
    }
  }

  res.json({ ok: true, msg: '\u4e0b\u5355\u6210\u529f', discount });
});

app.get('/api/rebates', requireLogin, (req, res) => {
  const d = getDb();
  const sql = "SELECT r.*, u1.phone as from_phone, u2.phone as to_phone FROM rebates r LEFT JOIN users u1 ON r.from_user_id=u1.id LEFT JOIN users u2 ON r.to_user_id=u2.id WHERE r.to_user_id=? OR r.from_user_id=? ORDER BY r.id DESC";
  const rebates = d.prepare(sql).all(req.user.id, req.user.id);
  res.json({ ok: true, rebates });
});

app.get('/api/invitees', requireLogin, (req, res) => {
  const d = getDb();
  const invitees = d.prepare("SELECT id,phone,nickname,created_at FROM users WHERE invited_by=?").all(req.user.invitation_code);
  res.json({ ok: true, invitees });
});

app.get('/api/my-stats', requireLogin, (req, res) => {
  const d = getDb();
  const totalBought = d.prepare("SELECT COALESCE(SUM(amount),0) as t FROM orders WHERE user_id=? AND status='paid'")
    .get(req.user.id).t;
  const totalRebate = d.prepare("SELECT COALESCE(SUM(amount),0) as t FROM rebates WHERE to_user_id=?")
    .get(req.user.id).t;
  const inviteeCount = d.prepare("SELECT COUNT(*) as c FROM users WHERE invited_by=?")
    .get(req.user.invitation_code).c;
  const user = d.prepare("SELECT balance FROM users WHERE id=?").get(req.user.id);
  res.json({ ok: true, stats: {
    total_bought: totalBought,
    total_rebate: totalRebate,
    available_rebate: Math.max(0, totalBought - totalRebate),
    invitee_count: inviteeCount,
    invitation_code: req.user.invitation_code,
    balance: user ? user.balance : 0
  }});
});

// ==================== Coupon User APIs ====================

app.get('/api/coupons/available', requireLogin, (req, res) => {
  const d = getDb();
  const now = new Date().toISOString().split('T')[0];
  const coupons = d.prepare(`
    SELECT c.*, 
      CASE WHEN uc.id IS NOT NULL THEN 1 ELSE 0 END as claimed,
      CASE WHEN uc.used=1 THEN 1 ELSE 0 END as used_by_me,
        uc.used_count
    FROM coupons c
    LEFT JOIN user_coupons uc ON c.id=uc.coupon_id AND uc.user_id=?
    WHERE c.is_active=1 AND (c.expiry_date IS NULL OR c.expiry_date >= ?)
    ORDER BY c.id DESC
  `).all(req.user.id, now);
  res.json({ ok: true, coupons });
});

app.post('/api/coupons/claim', requireLogin, (req, res) => {
  const { coupon_id } = req.body;
  const d = getDb();
  const coupon = d.prepare("SELECT * FROM coupons WHERE id=? AND is_active=1").get(coupon_id);
  if (!coupon) return res.json({ ok: false, msg: '\u4f18\u60e0\u5238\u4e0d\u5b58\u5728' });
  if (coupon.expiry_date && coupon.expiry_date < new Date().toISOString().split('T')[0]) {
    return res.json({ ok: false, msg: '\u4f18\u60e0\u5238\u5df2\u8fc7\u671f' });
  }
  const exist = d.prepare("SELECT id FROM user_coupons WHERE user_id=? AND coupon_id=?").get(req.user.id, coupon_id);
  if (exist) return res.json({ ok: false, msg: '\u5df2\u9886\u53d6\u8fc7\u8be5\u4f18\u60e0\u5238' });
  d.prepare("INSERT INTO user_coupons(user_id,coupon_id) VALUES(?,?)").run(req.user.id, coupon_id);
  res.json({ ok: true, msg: '\u9886\u53d6\u6210\u529f' });
});

app.get('/api/my-coupons', requireLogin, (req, res) => {
  const d = getDb();
  const now = new Date().toISOString().split('T')[0];
  const coupons = d.prepare(`
    SELECT c.*, uc.used, uc.used_count, uc.claimed_at
    FROM user_coupons uc
    JOIN coupons c ON c.id=uc.coupon_id
    WHERE uc.user_id=?
    ORDER BY uc.id DESC
  `).all(req.user.id);
  res.json({ ok: true, coupons });
});

// ==================== Admin APIs ====================

app.get('/api/admin/users', requireAdmin, (req, res) => {
  const d = getDb();
  const users = d.prepare("SELECT * FROM users ORDER BY id DESC").all();
  res.json({ ok: true, users });
});

app.post('/api/admin/users', requireAdmin, (req, res) => {
  const { phone, password, nickname } = req.body;
  const p = (phone || '').trim();
  const pw = (password || '').trim();
  const nick = nickname || p;
  if (!p || !pw) return res.json({ ok: false, msg: '\u624b\u673a\u53f7\u548c\u5bc6\u7801\u4e0d\u80fd\u4e3a\u7a7a' });
  const d = getDb();
  if (d.prepare("SELECT id FROM users WHERE phone=?").get(p)) {
    return res.json({ ok: false, msg: '\u624b\u673a\u53f7\u5df2\u5b58\u5728' });
  }
  const code = genInviteCode(p);
  d.prepare("INSERT INTO users(phone,password_hash,nickname,invitation_code,invited_by) VALUES(?,?,?,?,?)")
    .run(p, hashPw(pw), nick, code, null);
  res.json({ ok: true, msg: '\u6dfb\u52a0\u6210\u529f' });
});

app.put('/api/admin/users/:id', requireAdmin, (req, res) => {
  const uid = parseInt(req.params.id);
  const { phone, nickname } = req.body;
  const newPhone = (phone || '').trim();
  const newNickname = (nickname || '').trim();
  if (!newPhone) return res.json({ ok: false, msg: '\u624b\u673a\u53f7\u4e0d\u80fd\u4e3a\u7a7a' });
  const d = getDb();
  const existing = d.prepare("SELECT id FROM users WHERE phone=? AND id!=?").get(newPhone, uid);
  if (existing) return res.json({ ok: false, msg: '\u624b\u673a\u53f7\u5df2\u88ab\u5176\u4ed6\u7528\u6237\u4f7f\u7528' });
  const oldUser = d.prepare("SELECT phone FROM users WHERE id=?").get(uid);
  if (oldUser && oldUser.phone !== newPhone) {
    const newCode = genInviteCode(newPhone);
    d.prepare("UPDATE users SET phone=?, nickname=?, invitation_code=? WHERE id=?")
      .run(newPhone, newNickname || newPhone, newCode, uid);
  } else {
    d.prepare("UPDATE users SET phone=?, nickname=? WHERE id=?")
      .run(newPhone, newNickname || newPhone, uid);
  }
  res.json({ ok: true, msg: '\u66f4\u65b0\u6210\u529f' });
});

app.put('/api/admin/users/:id/password', requireAdmin, (req, res) => {
  const uid = parseInt(req.params.id);
  const newPw = req.body.password || '123456';
  const d = getDb();
  d.prepare("UPDATE users SET password_hash=? WHERE id=?").run(hashPw(newPw), uid);
  res.json({ ok: true, msg: '\u5bc6\u7801\u5df2\u91cd\u7f6e' });
});

app.delete('/api/admin/users/:id', requireAdmin, (req, res) => {
  const uid = parseInt(req.params.id);
  if (uid === req.user.id) return res.json({ ok: false, msg: '\u4e0d\u80fd\u5220\u9664\u81ea\u5df1' });
  const d = getDb();
  d.prepare("DELETE FROM rebates WHERE from_user_id=? OR to_user_id=?").run(uid, uid);
  d.prepare("DELETE FROM orders WHERE user_id=?").run(uid);
  d.prepare("DELETE FROM balance_logs WHERE user_id=?").run(uid);
  d.prepare("DELETE FROM user_coupons WHERE user_id=?").run(uid);
  d.prepare("DELETE FROM users WHERE id=?").run(uid);
  res.json({ ok: true, msg: '\u5220\u9664\u6210\u529f' });
});

// ===== Admin: Balance Management =====

app.put('/api/admin/users/:id/balance', requireAdmin, (req, res) => {
  const uid = parseInt(req.params.id);
  const { amount, reason } = req.body;
  const amt = parseFloat(amount);
  if (isNaN(amt) || amt <= 0) return res.json({ ok: false, msg: '\u91d1\u989d\u65e0\u6548' });
  const d = getDb();
  const user = d.prepare("SELECT * FROM users WHERE id=?").get(uid);
  if (!user) return res.json({ ok: false, msg: '\u7528\u6237\u4e0d\u5b58\u5728' });
  d.prepare("UPDATE users SET balance=balance+? WHERE id=?").run(amt, uid);
  d.prepare("INSERT INTO balance_logs(user_id,amount,type,reason,admin_id) VALUES(?,?,?,?,?)")
    .run(uid, amt, 'admin_add', reason || '\u7ba1\u7406\u5458\u5145\u503c', req.user.id);
  res.json({ ok: true, msg: '\u4f59\u989d\u5df2\u66f4\u65b0\uff0c\u5f53\u524d\u4f59\u989d\uff1a' + (user.balance + amt) });
});

app.get('/api/admin/users/:id/balance-logs', requireAdmin, (req, res) => {
  const uid = parseInt(req.params.id);
  const d = getDb();
  const logs = d.prepare("SELECT * FROM balance_logs WHERE user_id=? ORDER BY id DESC LIMIT 50").all(uid);
  res.json({ ok: true, logs });
});

// ===== Admin: Products =====

app.get('/api/admin/products', requireAdmin, (req, res) => {
  const d = getDb();
  const products = d.prepare("SELECT * FROM products ORDER BY id DESC").all();
  res.json({ ok: true, products });
});

app.post('/api/admin/products', requireAdmin, (req, res) => {
  const { name, description, price, image, stock } = req.body;
  if (!(name || '').trim()) return res.json({ ok: false, msg: '\u5546\u54c1\u540d\u79f0\u4e0d\u80fd\u4e3a\u7a7a' });
  const d = getDb();
  d.prepare("INSERT INTO products(name,description,price,image,stock) VALUES(?,?,?,?,?)")
    .run(name, description || '', parseFloat(price) || 0, image || '', parseInt(stock) || 0);
  res.json({ ok: true, msg: '\u6dfb\u52a0\u6210\u529f' });
});

app.put('/api/admin/products/:id', requireAdmin, (req, res) => {
  const pid = parseInt(req.params.id);
  const { name, description, price, image, stock } = req.body;
  const d = getDb();
  d.prepare("UPDATE products SET name=?,description=?,price=?,image=?,stock=? WHERE id=?")
    .run(name, description || '', parseFloat(price) || 0, image || '', parseInt(stock) || 0, pid);
  res.json({ ok: true, msg: '\u66f4\u65b0\u6210\u529f' });
});

app.delete('/api/admin/products/:id', requireAdmin, (req, res) => {
  const pid = parseInt(req.params.id);
  const d = getDb();
  d.prepare("DELETE FROM products WHERE id=?").run(pid);
  res.json({ ok: true, msg: '\u5220\u9664\u6210\u529f' });
});

// ===== Admin: Product QR Code =====

app.get('/api/admin/products/:id/qrcode', requireAdmin, (req, res) => {
  const pid = parseInt(req.params.id);
  const d = getDb();
  const product = d.prepare("SELECT * FROM products WHERE id=?").get(pid);
  if (!product) return res.json({ ok: false, msg: '\u5546\u54c1\u4e0d\u5b58\u5728' });
  const qrData = JSON.stringify({ type: 'product', id: product.id, name: product.name, price: product.price });
  const qrUrl = 'https://api.qrserver.com/v1/create-qr-code/?size=250x250&data=' + encodeURIComponent(qrData);
  res.json({ ok: true, qr_url: qrUrl, product });
});

// ===== Admin: Coupons =====

app.get('/api/admin/coupons', requireAdmin, (req, res) => {
  const d = getDb();
  const coupons = d.prepare("SELECT * FROM coupons ORDER BY id DESC").all();
  res.json({ ok: true, coupons });
});

app.post('/api/admin/coupons', requireAdmin, (req, res) => {
  const { code, discount_type, discount_value, min_purchase, usage_limit, per_user_limit, expiry_date } = req.body;
  const c = (code || '').trim().toUpperCase();
  if (!c) return res.json({ ok: false, msg: '\u4f18\u60e0\u5238\u7801\u4e0d\u80fd\u4e3a\u7a7a' });
  const d = getDb();
  if (d.prepare("SELECT id FROM coupons WHERE code=?").get(c)) {
    return res.json({ ok: false, msg: '\u4f18\u60e0\u5238\u7801\u5df2\u5b58\u5728' });
  }
  d.prepare("INSERT INTO coupons(code,discount_type,discount_value,min_purchase,usage_limit,per_user_limit,expiry_date) VALUES(?,?,?,?,?,?,?)")
    .run(c, discount_type || 'percentage', parseFloat(discount_value) || 0, parseFloat(min_purchase) || 0, parseInt(usage_limit) || 0, parseInt(per_user_limit) || 1, expiry_date || null);
  res.json({ ok: true, msg: '\u521b\u5efa\u6210\u529f' });
});

app.put('/api/admin/coupons/:id/toggle', requireAdmin, (req, res) => {
  const cid = parseInt(req.params.id);
  const d = getDb();
  const c = d.prepare("SELECT * FROM coupons WHERE id=?").get(cid);
  if (!c) return res.json({ ok: false, msg: '\u4f18\u60e0\u5238\u4e0d\u5b58\u5728' });
  d.prepare("UPDATE coupons SET is_active=? WHERE id=?").run(c.is_active ? 0 : 1, cid);
  res.json({ ok: true, msg: c.is_active ? '\u5df2\u505c\u7528' : '\u5df2\u542f\u7528' });
});

app.delete('/api/admin/coupons/:id', requireAdmin, (req, res) => {
  const cid = parseInt(req.params.id);
  const d = getDb();
  d.prepare("DELETE FROM user_coupons WHERE coupon_id=?").run(cid);
  d.prepare("DELETE FROM coupons WHERE id=?").run(cid);
  res.json({ ok: true, msg: '\u5220\u9664\u6210\u529f' });
});

app.post('/api/admin/coupons/grant', requireAdmin, (req, res) => {
  const { coupon_id, user_ids, usage_count } = req.body;
  const grantUsage = parseInt(usage_count) || 1;
  if (!user_ids || !user_ids.length) return res.json({ ok: false, msg: '\u8bf7\u9009\u62e9\u7528\u6237' });
  const d = getDb();
  const coupon = d.prepare("SELECT * FROM coupons WHERE id=?").get(coupon_id);
  if (!coupon) return res.json({ ok: false, msg: '\u4f18\u60e0\u5238\u4e0d\u5b58\u5728' });
  let count = 0;
  for (const uid of user_ids) {
    const exist = d.prepare("SELECT id FROM user_coupons WHERE user_id=? AND coupon_id=?").get(uid, coupon_id);
    if (!exist) {
      d.prepare("INSERT INTO user_coupons(user_id,coupon_id) VALUES(?,?)").run(uid, coupon_id);
      count++;
    }
  }
  res.json({ ok: true, msg: '\u5df2\u53d1\u653e\u7ed9 ' + count + ' \u4e2a\u7528\u6237' });
});

// ===== Admin: Rebate Tiers =====

app.get('/api/admin/rebate-tiers', requireAdmin, (req, res) => {
  const d = getDb();
  const tiers = d.prepare("SELECT * FROM rebate_tiers ORDER BY min_amount ASC").all();
  res.json({ ok: true, tiers });
});

app.post('/api/admin/rebate-tiers', requireAdmin, (req, res) => {
  const { min_amount, rate } = req.body;
  const d = getDb();
  d.prepare("INSERT INTO rebate_tiers(min_amount,rate) VALUES(?,?)").run(parseFloat(min_amount) || 0, parseFloat(rate) || 0);
  res.json({ ok: true, msg: '\u6dfb\u52a0\u6210\u529f' });
});

app.delete('/api/admin/rebate-tiers/:id', requireAdmin, (req, res) => {
  const tid = parseInt(req.params.id);
  const d = getDb();
  d.prepare("DELETE FROM rebate_tiers WHERE id=?").run(tid);
  res.json({ ok: true, msg: '\u5220\u9664\u6210\u529f' });
});

// ===== Admin: Settings =====

app.get('/api/admin/settings', requireAdmin, (req, res) => {
  const d = getDb();
  const rows = d.prepare("SELECT * FROM settings").all();
  const settings = {};
  rows.forEach(r => { settings[r.key] = r.value; });
  res.json({ ok: true, settings });
});

app.put('/api/admin/settings', requireAdmin, (req, res) => {
  const d = getDb();
  const stmt = d.prepare("INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)");
  for (const [k, v] of Object.entries(req.body)) {
    stmt.run(k, String(v));
  }
  res.json({ ok: true, msg: '\u8bbe\u7f6e\u5df2\u66f4\u65b0' });
});

app.get('/api/admin/orders', requireAdmin, (req, res) => {
  const d = getDb();
  const sql = "SELECT o.*, p.name as product_name, u.phone as user_phone FROM orders o LEFT JOIN products p ON o.product_id=p.id LEFT JOIN users u ON o.user_id=u.id ORDER BY o.id DESC";
  const orders = d.prepare(sql).all();
  res.json({ ok: true, orders });
});

app.get('/api/admin/rebates', requireAdmin, (req, res) => {
  const d = getDb();
  const sql = "SELECT r.*, u1.phone as from_phone, u2.phone as to_phone FROM rebates r LEFT JOIN users u1 ON r.from_user_id=u1.id LEFT JOIN users u2 ON r.to_user_id=u2.id ORDER BY r.id DESC";
  const rebates = d.prepare(sql).all();
  res.json({ ok: true, rebates });
});

// ===== Admin: Balance Logs =====

app.get('/api/admin/balance-logs', requireAdmin, (req, res) => {
  const d = getDb();
  const logs = d.prepare(`
    SELECT bl.*, u.phone as user_phone
    FROM balance_logs bl
    LEFT JOIN users u ON bl.user_id=u.id
    ORDER BY bl.id DESC LIMIT 100
  `).all();
  res.json({ ok: true, logs });
});

app.get('*', (req, res) => {
  res.sendFile(path.join(staticDir, 'index.html'));
});

module.exports = app;

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => {
  console.log("Server running on http://localhost:" + PORT);
});