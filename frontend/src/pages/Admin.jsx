import { useState, useEffect, useCallback } from "react";

export default function Admin({ api, user, onLogout }) {
  const [tab, setTab] = useState("users");
  const [users, setUsers] = useState([]);
  const [products, setProducts] = useState([]);
  const [orders, setOrders] = useState([]);
  const [rebates, setRebates] = useState([]);
  const [coupons, setCoupons] = useState([]);
  const [rebateTiers, setRebateTiers] = useState([]);
  const [balanceLogs, setBalanceLogs] = useState([]);
  const [settings, setSettings] = useState({ rebate_rate: "10", max_invitees: "0", rebate_mode: "percentage", fixed_rebate: "5" });
  const [toast, setToast] = useState(null);

  // Modal states
  const [showAddUser, setShowAddUser] = useState(false);
  const [showAddProduct, setShowAddProduct] = useState(false);
  const [editProduct, setEditProduct] = useState(null);
  const [showAddCoupon, setShowAddCoupon] = useState(false);
  const [showGrantCoupon, setShowGrantCoupon] = useState(null);
  const [showQrCode, setShowQrCode] = useState(null);
  const [adjustUserId, setAdjustUserId] = useState(null);

  const headers = { Authorization: "Bearer " + user.id };

  function showToast(msg, ok) { setToast({ msg, ok }); setTimeout(() => setToast(null), 2500); }

  const loadUsers = useCallback(async () => {
    const r = await fetch(api + "/admin/users", { headers }); const d = await r.json(); if (d.ok) setUsers(d.users);
  }, [api, user.id]);
  const loadProducts = useCallback(async () => {
    const r = await fetch(api + "/admin/products", { headers }); const d = await r.json(); if (d.ok) setProducts(d.products);
  }, [api, user.id]);
  const loadOrders = useCallback(async () => {
    const r = await fetch(api + "/admin/orders", { headers }); const d = await r.json(); if (d.ok) setOrders(d.orders);
  }, [api, user.id]);
  const loadRebates = useCallback(async () => {
    const r = await fetch(api + "/admin/rebates", { headers }); const d = await r.json(); if (d.ok) setRebates(d.rebates);
  }, [api, user.id]);
  const loadCoupons = useCallback(async () => {
    const r = await fetch(api + "/admin/coupons", { headers }); const d = await r.json(); if (d.ok) setCoupons(d.coupons);
  }, [api, user.id]);
  const loadRebateTiers = useCallback(async () => {
    const r = await fetch(api + "/admin/rebate-tiers", { headers }); const d = await r.json(); if (d.ok) setRebateTiers(d.tiers);
  }, [api, user.id]);
  const loadSettings = useCallback(async () => {
    const r = await fetch(api + "/admin/settings", { headers }); const d = await r.json(); if (d.ok) setSettings(d.settings);
  }, [api, user.id]);
  const loadBalanceLogs = useCallback(async () => {
    const r = await fetch(api + "/admin/balance-logs", { headers }); const d = await r.json(); if (d.ok) setBalanceLogs(d.logs);
  }, [api, user.id]);

  useEffect(() => {
    loadUsers(); loadProducts(); loadOrders(); loadRebates(); loadCoupons(); loadRebateTiers(); loadSettings(); loadBalanceLogs();
  }, [loadUsers, loadProducts, loadOrders, loadRebates, loadCoupons, loadRebateTiers, loadSettings, loadBalanceLogs]);

  // ----- User actions -----
  async function addUser(e) {
    e.preventDefault(); const fd = new FormData(e.target); const data = Object.fromEntries(fd);
    const r = await fetch(api + "/admin/users", { method: "POST", headers: { ...headers, "Content-Type": "application/json" }, body: JSON.stringify(data) });
    const d = await r.json(); showToast(d.msg, d.ok);
    if (d.ok) { setShowAddUser(false); loadUsers(); e.target.reset(); }
  }
  async function deleteUser(uid) {
    if (!confirm("\u786e\u5b9a\u5220\u9664\u8be5\u7528\u6237\uff1f\u76f8\u5173\u8ba2\u5355\u548c\u8fd4\u5229\u4e5f\u4f1a\u88ab\u5220\u9664\u3002")) return;
    const r = await fetch(api + "/admin/users/" + uid, { method: "DELETE", headers });
    const d = await r.json(); showToast(d.msg, d.ok); if (d.ok) loadUsers();
  }
  async function resetPassword(uid) {
    const pw = prompt("\u8bf7\u8f93\u5165\u65b0\u5bc6\u7801\uff1a", "123456"); if (!pw) return;
    const r = await fetch(api + "/admin/users/" + uid + "/password", { method: "PUT", headers: { ...headers, "Content-Type": "application/json" }, body: JSON.stringify({ password: pw }) });
    const d = await r.json(); showToast(d.msg, d.ok);
  }
  async function adjustBalance(e) {
    e.preventDefault(); const fd = new FormData(e.target);
    const amount = parseFloat(fd.get("amount")); const reason = fd.get("reason");
    const r = await fetch(api + "/admin/users/" + adjustUserId + "/balance", { method: "PUT", headers: { ...headers, "Content-Type": "application/json" }, body: JSON.stringify({ amount, reason }) });
    const d = await r.json(); showToast(d.msg, d.ok);
    if (d.ok) { setAdjustUserId(null); loadUsers(); loadBalanceLogs(); }
  }

  // ----- Product -----
  async function addProduct(e) {
    e.preventDefault(); const fd = new FormData(e.target); const data = Object.fromEntries(fd);
    const r = await fetch(api + "/admin/products", { method: "POST", headers: { ...headers, "Content-Type": "application/json" }, body: JSON.stringify(data) });
    const d = await r.json(); showToast(d.msg, d.ok);
    if (d.ok) { setShowAddProduct(false); loadProducts(); e.target.reset(); }
  }
  async function updateProduct(e) {
    e.preventDefault(); const fd = new FormData(e.target); const data = Object.fromEntries(fd);
    const r = await fetch(api + "/admin/products/" + editProduct.id, { method: "PUT", headers: { ...headers, "Content-Type": "application/json" }, body: JSON.stringify(data) });
    const d = await r.json(); showToast(d.msg, d.ok);
    if (d.ok) { setEditProduct(null); loadProducts(); }
  }
  async function deleteProduct(pid) {
    if (!confirm("\u786e\u5b9a\u5220\u9664\u8be5\u5546\u54c1\uff1f")) return;
    const r = await fetch(api + "/admin/products/" + pid, { method: "DELETE", headers });
    const d = await r.json(); showToast(d.msg, d.ok); if (d.ok) loadProducts();
  }
  async function showProductQr(pid) {
    const r = await fetch(api + "/admin/products/" + pid + "/qrcode", { headers });
    const d = await r.json();
    if (d.ok) setShowQrCode(d); else showToast(d.msg, false);
  }

  // ----- Coupon -----
  async function addCoupon(e) {
    e.preventDefault(); const fd = new FormData(e.target); const data = Object.fromEntries(fd);
    const r = await fetch(api + "/admin/coupons", { method: "POST", headers: { ...headers, "Content-Type": "application/json" }, body: JSON.stringify(data) });
    const d = await r.json(); showToast(d.msg, d.ok);
    if (d.ok) { setShowAddCoupon(false); loadCoupons(); e.target.reset(); }
  }
  async function toggleCoupon(cid) {
    const r = await fetch(api + "/admin/coupons/" + cid + "/toggle", { method: "PUT", headers });
    const d = await r.json(); showToast(d.msg, d.ok); if (d.ok) loadCoupons();
  }
  async function deleteCoupon(cid) {
    if (!confirm("\u786e\u5b9a\u5220\u9664\u8be5\u4f18\u60e0\u5238\uff1f")) return;
    const r = await fetch(api + "/admin/coupons/" + cid, { method: "DELETE", headers });
    const d = await r.json(); showToast(d.msg, d.ok); if (d.ok) loadCoupons();
  }
  async function grantCoupon(e) {
    e.preventDefault(); const fd = new FormData(e.target);
    const userIds = fd.getAll("user_ids").map(id => parseInt(id));
    const usageCount = parseInt(fd.get("usage_count")) || 1;
    const r = await fetch(api + "/admin/coupons/grant", { method: "POST", headers: { ...headers, "Content-Type": "application/json" }, body: JSON.stringify({ coupon_id: showGrantCoupon.id, user_ids: userIds, usage_count: usageCount }) });
    const d = await r.json(); showToast(d.msg, d.ok);
    if (d.ok) { setShowGrantCoupon(null); loadCoupons(); }
  }

  // ----- Rebate Tiers -----
  async function addTier(e) {
    e.preventDefault(); const fd = new FormData(e.target); const data = Object.fromEntries(fd);
    const r = await fetch(api + "/admin/rebate-tiers", { method: "POST", headers: { ...headers, "Content-Type": "application/json" }, body: JSON.stringify(data) });
    const d = await r.json(); showToast(d.msg, d.ok);
    if (d.ok) { loadRebateTiers(); e.target.reset(); }
  }
  async function deleteTier(tid) {
    const r = await fetch(api + "/admin/rebate-tiers/" + tid, { method: "DELETE", headers });
    const d = await r.json(); showToast(d.msg, d.ok); if (d.ok) loadRebateTiers();
  }

  // ----- Settings -----
  async function saveSettings(e) {
    e.preventDefault(); const fd = new FormData(e.target); const data = Object.fromEntries(fd);
    const r = await fetch(api + "/admin/settings", { method: "PUT", headers: { ...headers, "Content-Type": "application/json" }, body: JSON.stringify(data) });
    const d = await r.json(); showToast(d.msg, d.ok); if (d.ok) loadSettings();
  }

  return (
    <div className="app-layout">
      {toast && <div className={"toast toast-" + (toast.ok ? "success" : "error")}>{toast.msg}</div>}

      {/* ---------- Add User Modal ---------- */}
      {showAddUser && (<div className="modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setShowAddUser(false); }}><div className="modal"><h2>&#x1f464; 添加新用户</h2><form onSubmit={addUser}><div className="form-group"><label>手机号</label><input name="phone" placeholder="请输入手机号" required /></div><div className="form-group"><label>密码</label><input name="password" placeholder="请输入密码" required /></div><div className="form-group"><label>昵称</label><input name="nickname" placeholder="可选昵称" /></div><div style={{display:"flex",gap:10,marginTop:20}}><button className="btn btn-primary" type="submit">添加用户</button><button className="btn btn-outline" type="button" onClick={() => setShowAddUser(false)}>取消</button></div></form></div></div>)}

      {/* ---------- Add Product Modal ---------- */}
      {showAddProduct && (<div className="modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setShowAddProduct(false); }}><div className="modal"><h2>&#x1f4e6; 添加新商品</h2><form onSubmit={addProduct}><div className="form-group"><label>商品名称</label><input name="name" placeholder="商品名称" required /></div><div className="form-group"><label>描述</label><input name="description" placeholder="商品描述" /></div><div className="form-group"><label>价格 (&#xa5;)</label><input name="price" type="number" step="0.01" placeholder="0.00" required /></div><div className="form-group"><label>图片URL</label><input name="image" placeholder="图片链接（可选）" /></div><div className="form-group"><label>库存</label><input name="stock" type="number" placeholder="0" required /></div><div style={{display:"flex",gap:10,marginTop:20}}><button className="btn btn-primary" type="submit">添加商品</button><button className="btn btn-outline" type="button" onClick={() => setShowAddProduct(false)}>取消</button></div></form></div></div>)}

      {/* ---------- Edit Product Modal ---------- */}
      {editProduct && (<div className="modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setEditProduct(null); }}><div className="modal"><h2>&#x270f;&#xfe0f; 编辑商品 #{editProduct.id}</h2><form onSubmit={updateProduct}><div className="form-group"><label>商品名称</label><input name="name" defaultValue={editProduct.name} required /></div><div className="form-group"><label>描述</label><input name="description" defaultValue={editProduct.description} /></div><div className="form-group"><label>价格 (&#xa5;)</label><input name="price" type="number" step="0.01" defaultValue={editProduct.price} required /></div><div className="form-group"><label>图片URL</label><input name="image" defaultValue={editProduct.image} /></div><div className="form-group"><label>库存</label><input name="stock" type="number" defaultValue={editProduct.stock} required /></div><div style={{display:"flex",gap:10,marginTop:20}}><button className="btn btn-primary" type="submit">保存修改</button><button className="btn btn-outline" type="button" onClick={() => setEditProduct(null)}>取消</button></div></form></div></div>)}

      {/* ---------- Add Coupon Modal ---------- */}
      {showAddCoupon && (<div className="modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setShowAddCoupon(false); }}><div className="modal"><h2>&#x1f3ab; 创建优惠券</h2><form onSubmit={addCoupon}><div className="form-group"><label>优惠券码</label><input name="code" placeholder="如: SUMMER20" required /></div><div className="form-group"><label>折扣类型</label><select name="discount_type"><option value="percentage">百分比折扣</option><option value="fixed">固定金额</option></select></div><div className="form-group"><label>折扣值</label><input name="discount_value" type="number" step="1" placeholder="百分比填数字如10=10%，固定金额填数字" required /></div><div className="form-group"><label>最低消费 (&#xa5;, 0=不限)</label><input name="min_purchase" type="number" step="0.01" defaultValue="0" /></div><div className="form-group"><label>使用次数限制 (0=不限)</label><input name="usage_limit" type="number" step="1" defaultValue="0" /></div><div className="form-group"><label>每人可用次数 (1=每人一次, 0=不限)</label><input name="per_user_limit" type="number" step="1" defaultValue="1" /></div><div className="form-group"><label>过期日期</label><input name="expiry_date" type="date" /></div><div style={{display:"flex",gap:10,marginTop:20}}><button className="btn btn-primary" type="submit">创建优惠券</button><button className="btn btn-outline" type="button" onClick={() => setShowAddCoupon(false)}>取消</button></div></form></div></div>)}

      {/* ---------- Grant Coupon Modal ---------- */}
      {showGrantCoupon && (<div className="modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setShowGrantCoupon(null); }}><div className="modal"><h2>&#x1f4e8; 发放优惠券 {showGrantCoupon.code}</h2><form onSubmit={grantCoupon}><p className="sub" style={{marginBottom:16}}>选择要发放的用户（可多选）</p><div style={{maxHeight:300,overflowY:"auto",marginBottom:16}}>{users.filter(u => !u.is_admin).map(u => (<label key={u.id} className="checkbox-item"><input type="checkbox" name="user_ids" value={u.id} /> {u.nickname || u.phone} ({u.phone})</label>))}</div><div className="form-group" style={{marginBottom:16}}><label>每人可用次数</label><input name="usage_count" type="number" step="1" defaultValue="1" placeholder="每个用户可使用次数" required /></div><div style={{display:"flex",gap:10}}><button className="btn btn-primary" type="submit">发放</button><button className="btn btn-outline" type="button" onClick={() => setShowGrantCoupon(null)}>取消</button></div></form></div></div>)}

      {/* ---------- QR Code Modal ---------- */}
      {showQrCode && (<div className="modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setShowQrCode(null); }}><div className="modal"><h2>&#x1f4f1; 商品收款码 - {showQrCode.product.name}</h2><div style={{textAlign:"center",padding:"20px 0"}}><img src={showQrCode.qr_url} alt="QR" style={{width:250,height:250,borderRadius:12}} /><p style={{marginTop:16,color:"#64748b",fontSize:13}}>扫描二维码查看商品详情</p><p style={{marginTop:4,color:"#1e293b",fontWeight:600}}>{showQrCode.product.name} - &#xa5;{showQrCode.product.price}</p></div><div style={{textAlign:"center",marginTop:10}}><button className="btn btn-outline" onClick={() => setShowQrCode(null)}>关闭</button></div></div></div>)}

      {/* ---------- Adjust Balance Modal ---------- */}
      {adjustUserId && (() => { const tu = users.find(u => u.id === adjustUserId); return (
        <div className="modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setAdjustUserId(null); }}><div className="modal"><h2>&#x1f4b0; 调整用户余额</h2><p style={{marginBottom:16,color:"#64748b"}}>用户: {tu?.nickname || tu?.phone} | 当前余额: &#xa5;{tu?.balance || 0}</p><form onSubmit={adjustBalance}><div className="form-group"><label>充值金额 (&#xa5;)</label><input name="amount" type="number" step="0.01" placeholder="输入充值金额" required /><p className="hint">输入正数即为充值</p></div><div className="form-group"><label>备注原因</label><input name="reason" placeholder="如: 活动奖励/退款" required /></div><div style={{display:"flex",gap:10,marginTop:20}}><button className="btn btn-primary" type="submit">确认充值</button><button className="btn btn-outline" type="button" onClick={() => setAdjustUserId(null)}>取消</button></div></form></div></div>);
      })()}

      {/* ===== Header ===== */}
      <header className="header"><div className="logo"><span className="dot"></span>管理后台</div><div className="user-info"><div className="avatar">A</div><span className="name">管理员</span><button type="button" className="logout-btn" onClick={onLogout}>退出</button></div></header>

      {/* ===== Tabs ===== */}
      <div className="tabs" style={{flexWrap:"wrap"}}>
        <button className={tab === "users" ? "active" : ""} onClick={() => setTab("users")}>用户管理<span className="badge">{users.length}</span></button>
        <button className={tab === "products" ? "active" : ""} onClick={() => setTab("products")}>商品管理<span className="badge">{products.length}</span></button>
        <button className={tab === "coupons" ? "active" : ""} onClick={() => setTab("coupons")}>优惠券<span className="badge">{coupons.length}</span></button>
        <button className={tab === "balance" ? "active" : ""} onClick={() => setTab("balance")}>余额管理</button>
        <button className={tab === "orders" ? "active" : ""} onClick={() => setTab("orders")}>订单管理<span className="badge">{orders.length}</span></button>
        <button className={tab === "rebates" ? "active" : ""} onClick={() => setTab("rebates")}>返利记录<span className="badge">{rebates.length}</span></button>
        <button className={tab === "rebate-mode" ? "active" : ""} onClick={() => setTab("rebate-mode")}>返利模式</button>
        <button className={tab === "settings" ? "active" : ""} onClick={() => setTab("settings")}>系统设置</button>
      </div>

      <div className="content">
        {/* ========== 用户管理 ========== */}
        {tab === "users" && (<div className="admin-section"><div className="section-header"><h2>用户列表 <span className="count">{users.length} 人</span></h2><button className="btn btn-primary btn-sm" onClick={() => setShowAddUser(true)}>+ 添加用户</button></div><div className="card"><div className="table-wrap"><table><thead><tr><th>ID</th><th>手机号</th><th>昵称</th><th>余额</th><th>邀请码</th><th>角色</th><th>注册时间</th><th>操作</th></tr></thead><tbody>{users.map((u) => (<tr key={u.id}><td>{u.id}</td><td>{u.phone}</td><td>{u.nickname}</td><td style={{fontWeight:600,color:u.balance > 0 ? "#10b981" : "#94a3b8"}}>&#xa5;{u.balance || 0}</td><td>{u.invitation_code}</td><td><span className={"tag " + (u.is_admin ? "tag-admin" : "tag-user")}>{u.is_admin ? "管理员" : "用户"}</span></td><td>{u.created_at}</td><td><div className="actions">{!u.is_admin && <><button className="btn btn-outline btn-xs" onClick={() => setAdjustUserId(u.id)}>充值</button><button className="btn btn-outline btn-xs" onClick={() => resetPassword(u.id)}>重置密码</button><button className="btn btn-danger btn-xs" onClick={() => deleteUser(u.id)}>删除</button></>}</div></td></tr>))}</tbody></table></div></div></div>)}

        {/* ========== 商品管理 ========== */}
        {tab === "products" && (<div className="admin-section"><div className="section-header"><h2>商品列表 <span className="count">{products.length} 件</span></h2><button className="btn btn-primary btn-sm" onClick={() => setShowAddProduct(true)}>+ 添加商品</button></div><div className="card"><div className="table-wrap"><table><thead><tr><th>ID</th><th>名称</th><th>描述</th><th>价格</th><th>库存</th><th>创建时间</th><th>操作</th></tr></thead><tbody>{products.map((p) => (<tr key={p.id}><td>{p.id}</td><td>{p.name}</td><td style={{maxWidth:180,overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"}}>{p.description || "-"}</td><td>&#xa5;{p.price}</td><td>{p.stock}</td><td>{p.created_at}</td><td><div className="actions"><button className="btn btn-outline btn-xs" onClick={() => showProductQr(p.id)}>收款码</button><button className="btn btn-outline btn-xs" onClick={() => { setEditProduct(p); setShowAddProduct(false); }}>编辑</button><button className="btn btn-danger btn-xs" onClick={() => deleteProduct(p.id)}>删除</button></div></td></tr>))}</tbody></table></div></div></div>)}

        {/* ========== 优惠券管理 ========== */}
        {tab === "coupons" && (<div className="admin-section"><div className="section-header"><h2>优惠券列表 <span className="count">{coupons.length} 张</span></h2><button className="btn btn-primary btn-sm" onClick={() => setShowAddCoupon(true)}>+ 创建优惠券</button></div><div className="card">{coupons.length === 0 ? <div className="empty">暂无优惠券</div> : (<div className="table-wrap"><table><thead><tr><th>ID</th><th>券码</th><th>类型</th><th>折扣</th><th>最低消费</th><th>已用/限量</th><th>每人次数</th><th>状态</th><th>过期</th><th>操作</th></tr></thead><tbody>{coupons.map((c) => (<tr key={c.id}><td>{c.id}</td><td style={{fontWeight:700,fontFamily:"monospace",fontSize:13,color:"#6366f1"}}>{c.code}</td><td>{c.discount_type === "percentage" ? "百分比" : "固定"}</td><td>{c.discount_type === "percentage" ? c.discount_value + "%" : "&#xa5;" + c.discount_value}</td><td>&#xa5;{c.min_purchase || 0}</td><td>{c.used_count}/{c.usage_limit || "&#x221e;"}</td><td><span style={{color:c.is_active ? "#10b981" : "#ef4444",fontWeight:500}}>{c.is_active ? "已启用" : "已停用"}</span></td><td style={{fontSize:12}}>{c.expiry_date || "-"}</td><td><div className="actions"><button className="btn btn-outline btn-xs" onClick={() => setShowGrantCoupon(c)}>发放</button><button className="btn btn-outline btn-xs" onClick={() => toggleCoupon(c.id)}>{c.is_active ? "停用" : "启用"}</button><button className="btn btn-danger btn-xs" onClick={() => deleteCoupon(c.id)}>删除</button></div></td></tr>))}</tbody></table></div>)}</div></div>)}

        {/* ========== 余额管理 ========== */}
        {tab === "balance" && (<div className="admin-section"><div className="section-header"><h2>余额变动记录 <span className="count">{balanceLogs.length} 条</span></h2></div><div className="card">{balanceLogs.length === 0 ? <div className="empty">暂无余额变动</div> : (<div className="table-wrap"><table><thead><tr><th>ID</th><th>用户</th><th>金额</th><th>类型</th><th>原因</th><th>时间</th></tr></thead><tbody>{balanceLogs.map((l) => (<tr key={l.id}><td>{l.id}</td><td>{l.user_phone}</td><td style={{fontWeight:600,color:l.amount >= 0 ? "#10b981" : "#ef4444"}}>{l.amount >= 0 ? "+" : ""}&#xa5;{l.amount}</td><td><span className="tag tag-user">{l.type === "rebate" ? "返利" : l.type === "admin_add" ? "管理员充值" : l.type}</span></td><td>{l.reason}</td><td>{l.created_at}</td></tr>))}</tbody></table></div>)}</div></div>)}

        {/* ========== 订单管理 ========== */}
        {tab === "orders" && (<div className="admin-section"><div className="section-header"><h2>全部订单 <span className="count">{orders.length} 笔</span></h2></div><div className="card">{orders.length === 0 ? <div className="empty">暂无订单</div> : (<div className="table-wrap"><table><thead><tr><th>ID</th><th>用户</th><th>商品</th><th>金额</th><th>优惠</th><th>状态</th><th>时间</th></tr></thead><tbody>{orders.map((o) => (<tr key={o.id}><td>#{o.id}</td><td>{o.user_phone}</td><td>{o.product_name || "已删除"}</td><td>&#xa5;{o.amount}</td><td>{o.discount > 0 ? "-\u00a5" + o.discount : "-"}</td><td>{o.status === "paid" ? <span className="status-paid">已支付</span> : o.status}</td><td>{o.created_at}</td></tr>))}</tbody></table></div>)}</div></div>)}

        {/* ========== 返利记录 ========== */}
        {tab === "rebates" && (<div className="admin-section"><div className="section-header"><h2>全部返利记录 <span className="count">{rebates.length} 条</span></h2></div><div className="card">{rebates.length === 0 ? <div className="empty">暂无返利记录</div> : (<div className="table-wrap"><table><thead><tr><th>ID</th><th>来源用户</th><th>获得用户</th><th>金额</th><th>类型</th><th>时间</th></tr></thead><tbody>{rebates.map((r) => (<tr key={r.id}><td>#{r.id}</td><td>{r.from_phone}</td><td>{r.to_phone}</td><td>&#xa5;{r.amount}</td><td><span className="tag tag-user">{r.rebate_type === "fixed" ? "固定金额" : r.rebate_type === "tiered" ? "阶梯返利" : "百分比"}</span></td><td>{r.created_at}</td></tr>))}</tbody></table></div>)}</div></div>)}

        {/* ========== 返利模式 ========== */}
        {tab === "rebate-mode" && (<div className="admin-section"><div className="section-header"><h2>返利模式配置</h2></div><div className="card"><form className="settings-form" onSubmit={saveSettings}><div className="form-group"><label>返利模式</label><select name="rebate_mode" defaultValue={settings.rebate_mode}><option value="percentage">百分比返利</option><option value="fixed">固定金额返利</option><option value="tiered">阶梯返利</option></select><p className="hint">选择返利计算方式</p></div>{settings.rebate_mode !== "tiered" && (<><div className="form-group"><label>{settings.rebate_mode === "fixed" ? "固定返利金额 (\u00a5)" : "返利比例 (%)"}</label><input name={settings.rebate_mode === "fixed" ? "fixed_rebate" : "rebate_rate"} type="number" step="1" defaultValue={settings.rebate_mode === "fixed" ? settings.fixed_rebate : settings.rebate_rate} required /><p className="hint">{settings.rebate_mode === "fixed" ? "每笔订单返利固定金额" : "被邀请人消费金额的百分比返给邀请人"}</p></div></>)}<button className="btn btn-primary" type="submit" style={{marginBottom:20}}>保存设置</button></form>{settings.rebate_mode === "tiered" && (<div style={{borderTop:"1px solid #f1f5f9",paddingTop:20}}><h3 style={{marginBottom:12}}>阶梯设置</h3><form onSubmit={addTier} style={{display:"flex",gap:12,alignItems:"flex-end",flexWrap:"wrap",marginBottom:16}}><div className="form-group" style={{flex:1,minWidth:140}}><label>最低消费 (\u00a5)</label><input name="min_amount" type="number" step="0.01" placeholder="如 1000" required /></div><div className="form-group" style={{flex:1,minWidth:140}}><label>返利比例 (小数, 如0.05=5%)</label><input name="rate" type="number" step="0.01" placeholder="如 0.05" required /></div><button className="btn btn-primary btn-sm" type="submit">添加阶梯</button></form>{rebateTiers.length > 0 ? (<div className="table-wrap"><table><thead><tr><th>最低消费</th><th>返利比例</th><th>操作</th></tr></thead><tbody>{rebateTiers.map((t) => (<tr key={t.id}><td>&#xa5;{t.min_amount}</td><td>{(t.rate * 100).toFixed(1)}%</td><td><button className="btn btn-danger btn-xs" onClick={() => deleteTier(t.id)}>删除</button></td></tr>))}</tbody></table></div>) : <div className="empty">暂无阶梯，请添加</div>}</div>)}</div></div>)}

        {/* ========== 系统设置 ========== */}
        {tab === "settings" && (<div className="admin-section"><div className="section-header"><h2>系统设置</h2></div><div className="card"><form className="settings-form" onSubmit={saveSettings}><div className="form-group"><label>每人最大邀请人数（0=不限制）</label><input name="max_invitees" type="number" step="1" defaultValue={settings.max_invitees} required /><p className="hint">每个用户最多可以邀请多少人，设为0则不限制</p></div><button className="btn btn-primary" type="submit">保存设置</button></form></div></div>)}
      </div>
    </div>
  );
}