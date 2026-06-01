const { DatabaseSync } = require('node:sqlite');
const path = require('path');
const crypto = require('crypto');

const DB_PATH = path.join(__dirname, 'shop.db');
let db;

function getDb() {
  if (!db) {
    db = new DatabaseSync(DB_PATH);
    db.exec('PRAGMA journal_mode=WAL');
    db.exec('PRAGMA foreign_keys=ON');
  }
  return db;
}

function initDb() {
  const d = getDb();
  d.exec(`
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      phone TEXT UNIQUE NOT NULL,
      password_hash TEXT NOT NULL,
      nickname TEXT DEFAULT '',
      invitation_code TEXT UNIQUE NOT NULL,
      invited_by TEXT DEFAULT NULL,
      balance REAL DEFAULT 0,
      is_admin INTEGER DEFAULT 0,
      created_at TEXT DEFAULT (datetime('now','localtime'))
    );
    CREATE TABLE IF NOT EXISTS products (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      description TEXT DEFAULT '',
      price REAL NOT NULL,
      image TEXT DEFAULT '',
      stock INTEGER DEFAULT 0,
      created_at TEXT DEFAULT (datetime('now','localtime'))
    );
    CREATE TABLE IF NOT EXISTS orders (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      product_id INTEGER NOT NULL,
      amount REAL NOT NULL,
      discount REAL DEFAULT 0,
      coupon_id INTEGER DEFAULT NULL,
      status TEXT DEFAULT 'paid',
      created_at TEXT DEFAULT (datetime('now','localtime')),
      FOREIGN KEY (user_id) REFERENCES users(id),
      FOREIGN KEY (product_id) REFERENCES products(id)
    );
    CREATE TABLE IF NOT EXISTS rebates (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      from_user_id INTEGER NOT NULL,
      to_user_id INTEGER NOT NULL,
      order_id INTEGER NOT NULL,
      amount REAL NOT NULL,
      rebate_type TEXT DEFAULT 'percentage',
      created_at TEXT DEFAULT (datetime('now','localtime')),
      FOREIGN KEY (from_user_id) REFERENCES users(id),
      FOREIGN KEY (to_user_id) REFERENCES users(id),
      FOREIGN KEY (order_id) REFERENCES orders(id)
    );
    CREATE TABLE IF NOT EXISTS settings (
      key TEXT PRIMARY KEY,
      value TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS coupons (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      code TEXT UNIQUE NOT NULL,
      discount_type TEXT NOT NULL DEFAULT 'percentage',
      discount_value REAL NOT NULL,
      min_purchase REAL DEFAULT 0,
      usage_limit INTEGER DEFAULT 0,
      per_user_limit INTEGER DEFAULT 1,
      used_count INTEGER DEFAULT 0,
      is_active INTEGER DEFAULT 1,
      expiry_date TEXT DEFAULT NULL,
      created_at TEXT DEFAULT (datetime('now','localtime'))
    );
    CREATE TABLE IF NOT EXISTS user_coupons (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      coupon_id INTEGER NOT NULL,
      used INTEGER DEFAULT 0,
      used_count INTEGER DEFAULT 0,
      claimed_at TEXT DEFAULT (datetime('now','localtime')),
      used_at TEXT DEFAULT NULL,
      FOREIGN KEY (user_id) REFERENCES users(id),
      FOREIGN KEY (coupon_id) REFERENCES coupons(id)
    );
    CREATE TABLE IF NOT EXISTS balance_logs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      amount REAL NOT NULL,
      type TEXT NOT NULL,
      reason TEXT DEFAULT '',
      admin_id INTEGER DEFAULT NULL,
      created_at TEXT DEFAULT (datetime('now','localtime')),
      FOREIGN KEY (user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS rebate_tiers (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      min_amount REAL NOT NULL,
      rate REAL NOT NULL,
      created_at TEXT DEFAULT (datetime('now','localtime'))
    );
  `);

  // Migrate: add columns that might not exist
  try { d.exec("ALTER TABLE user_coupons ADD COLUMN used_count INTEGER DEFAULT 0"); } catch {}
  try { d.exec("ALTER TABLE user_coupons ADD COLUMN grant_usage INTEGER DEFAULT NULL"); } catch {}
  try { d.exec("ALTER TABLE coupons ADD COLUMN per_user_limit INTEGER DEFAULT 1"); } catch {}
  try { d.exec("UPDATE coupons SET per_user_limit=1 WHERE per_user_limit IS NULL"); } catch {}

  try { d.exec("ALTER TABLE user_coupons ADD COLUMN used_count INTEGER DEFAULT 0"); } catch {}
  try { d.exec("ALTER TABLE user_coupons ADD COLUMN grant_usage INTEGER DEFAULT NULL"); } catch {}
  try { d.exec("ALTER TABLE coupons ADD COLUMN per_user_limit INTEGER DEFAULT 1"); } catch {}
  try { d.exec("UPDATE coupons SET per_user_limit=1 WHERE per_user_limit IS NULL"); } catch {}

  try { d.exec("ALTER TABLE users ADD COLUMN balance REAL DEFAULT 0"); } catch {}
  try { d.exec("ALTER TABLE orders ADD COLUMN discount REAL DEFAULT 0"); } catch {}
  try { d.exec("ALTER TABLE orders ADD COLUMN coupon_id INTEGER DEFAULT NULL"); } catch {}
  try { d.exec("ALTER TABLE rebates ADD COLUMN rebate_type TEXT DEFAULT 'percentage'"); } catch {}

  // Default settings
  const settingsDefaults = {
    rebate_rate: '10',
    max_invitees: '0',
    rebate_mode: 'percentage',
    fixed_rebate: '5'
  };
  for (const [k, v] of Object.entries(settingsDefaults)) {
    if (!d.prepare("SELECT value FROM settings WHERE key=?").get(k)) {
      d.prepare("INSERT INTO settings(key,value) VALUES(?,?)").run(k, v);
    }
  }

  // Default admin
  const admin = d.prepare("SELECT id FROM users WHERE is_admin=1").get();
  if (!admin) {
    const code = crypto.randomBytes(4).toString('hex').toUpperCase();
    const pw = hashPw('admin123');
    d.prepare("INSERT INTO users(phone,password_hash,nickname,invitation_code,is_admin) VALUES(?,?,?,?,1)")
      .run('admin', pw, '管理员', code);
  }
}

function hashPw(pw) {
  return crypto.createHash('sha256').update(pw).digest('hex');
}

function genInviteCode(phone) {
  const base = phone.slice(-4);
  const d = getDb();
  const rows = d.prepare("SELECT invitation_code FROM users WHERE invitation_code LIKE ?").all(base + '%');
  const codes = new Set(rows.map(r => r.invitation_code));
  if (!codes.has(base)) return base;
  let i = 1;
  while (true) {
    const code = base + '-' + i;
    if (!codes.has(code)) return code;
    i++;
  }
}

function getUserFromToken(token) {
  if (!token) return null;
  try {
    const uid = parseInt(token, 10);
    const d = getDb();
    const row = d.prepare("SELECT * FROM users WHERE id=?").get(uid);
    return row || null;
  } catch {
    return null;
  }
}

module.exports = { getDb, initDb, hashPw, genInviteCode, getUserFromToken };