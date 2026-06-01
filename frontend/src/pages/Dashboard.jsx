import { useState, useEffect, useCallback } from "react";

export default function Dashboard({ api, user, onLogout }) {
  const [tab, setTab] = useState("shop");
  const [stats, setStats] = useState(null);
  const [products, set商品列表] = useState([]);
  const [orders, set订单] = useState([]);
  const [rebates, set返利] = useState([]);
  const [invitees, set邀请] = useState([]);
  const [coupons, set优惠券] = useState([]);
  const [my优惠券, setMy优惠券] = useState([]);
  const [toast, set去向ast] = useState(null);
  const [couponInput, setCouponInput] = useState("");
  const [buyingId, setBuyingId] = useState(null);
  const headers = { Authorization: "Bearer " + user.id };
  function show去向ast(msg, ok) { set去向ast({ msg, ok }); setTimeout(() => set去向ast(null), 2500); }
  const loadStats = useCallback(async () => { try { const r = await fetch(api + "/my-stats", { headers }); const d = await r.json(); if (d.ok) setStats(d.stats); } catch {} }, [api]);
  const loadProducts = useCallback(async () => { try { const r = await fetch(api + "/products", { headers }); const d = await r.json(); if (d.ok) set商品列表(d.products); } catch {} }, [api]);
  const loadOrders = useCallback(async () => { try { const r = await fetch(api + "/orders", { headers }); const d = await r.json(); if (d.ok) set订单(d.orders); } catch {} }, [api]);
  const loadRebates = useCallback(async () => { try { const r = await fetch(api + "/rebates", { headers }); const d = await r.json(); if (d.ok) set返利(d.rebates); } catch {} }, [api]);
  const load邀请 = useCallback(async () => { try { const r = await fetch(api + "/invitees", { headers }); const d = await r.json(); if (d.ok) set邀请(d.invitees); } catch {} }, [api]);
  const load优惠券 = useCallback(async () => { try { const r = await fetch(api + "/coupons/可用", { headers }); const d = await r.json(); if (d.ok) set优惠券(d.coupons); } catch {} }, [api]);
  const loadMy优惠券 = useCallback(async () => { try { const r = await fetch(api + "/my-coupons", { headers }); const d = await r.json(); if (d.ok) setMy优惠券(d.coupons); } catch {} }, [api]);
  useEffect(() => { loadStats(); loadProducts(); loadOrders(); loadRebates(); load邀请(); load优惠券(); loadMy优惠券(); }, [loadStats, loadProducts, loadOrders, loadRebates, load邀请, load优惠券, loadMy优惠券]);
  async function buyProduct(productId, couponCode) {
    try {
      const body = { product_id: productId };
      if (couponCode) body.coupon_code = couponCode;
      const r = await fetch(api + "/orders", { method: "POST", headers: { ...headers, "Content-Type": "application/json" }, body: JSON.stringify(body) });
      const d = await r.json();
      show去向ast(d.msg || "购买成功", d.ok);
      if (d.ok) { setBuyingId(null); setCouponInput(""); loadProducts(); loadOrders(); loadRebates(); loadStats(); loadMy优惠券(); }
    } catch { show去向ast("网络错误", false); }
  }
  async function claimCoupon(couponId) {
    const r = await fetch(api + "/coupons/claim", { method: "POST", headers: { ...headers, "Content-Type": "application/json" }, body: JSON.stringify({ coupon_id: couponId }) });
    const d = await r.json(); show去向ast(d.msg, d.ok);
    if (d.ok) { load优惠券(); loadMy优惠券(); }
  }
  return (
    <div className="app-layout">
      {toast && <div className={"toast toast-" + (toast.ok ? "success" : "error")}>{toast.msg}</div>}
      <header className="header">
        <div className="logo"><span className="dot"></span>购物返利系统</div>
        <div className="user-info">
          <div className="avatar">{String(user.nickname || user.phone)[0]}</div>
          <span className="name">{user.nickname || user.phone}</span>
          <button type="button" className="logout-btn" onClick={onLogout}>退出</button>
        </div>
      </header>
      <div className="tabs">
        <button className={tab === "shop" ? "active" : ""} onClick={() => setTab("shop")}>商城<span className="badge">{products.length}</span></button>
        <button className={tab === "orders" ? "active" : ""} onClick={() => setTab("orders")}>订单<span className="badge">{orders.length}</span></button>
        <button className={tab === "rebates" ? "active" : ""} onClick={() => setTab("rebates")}>返利<span className="badge">{rebates.length}</span></button>
        <button className={tab === "invitees" ? "active" : ""} onClick={() => setTab("invitees")}>邀请<span className="badge">{invitees.length}</span></button>
        <button className={tab === "coupons" ? "active" : ""} onClick={() => setTab("coupons")}>优惠券<span className="badge">{my优惠券.length}</span></button>
      </div>
      <div className="content">
        {!stats && (<div className="stats-grid">{[1,2,3,4,5,6].map(i => (<div className="stat-card" key={i}><div className="label" style={{background:"#f1f5f9",borderRadius:4,height:12,width:"60%"}}></div><div style={{background:"#f1f5f9",borderRadius:4,height:28,width:"40%",margin去向p:8}}></div></div>))}</div>)}
        {stats && (
          <div className="stats-grid">
            <div className="stat-card"><div className="label">邀请码</div><div className="code">{stats.invitation_code}</div></div>
            <div className="stat-card"><div className="label">余额</div><div className="value" style={{color:"#10b981"}}>{'\u00a5'}{stats.balance || 0}</div></div>
            <div className="stat-card"><div className="label">累计消费</div><div className="value">{'\u00a5'}{stats.total_bought}</div></div>
            <div className="stat-card"><div className="label">累计返利</div><div className="value">{'\u00a5'}{stats.total_rebate}</div></div>
            <div className="stat-card"><div className="label">可获返利</div><div className="value">{'\u00a5'}{stats.可用_rebate}</div></div>
            <div className="stat-card"><div className="label">邀请</div><div className="value">{stats.invitee_count}</div></div>
          </div>
        )}
        {buyingId && (() => { const p = products.find(x => x.id === buyingId);
          return (<div className="modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) { setBuyingId(null); setCouponInput(""); } }}>
              <div className="modal"><h2>{'\ud83d\udecd\ufe0f'} 确认购买</h2>
                {p && (<div style={{marginBottom:20,background:"#f8fafc",padding:16,borderRadius:10}}><div style={{fontSize:16,fontWeight:600,marginBottom:4}}>{p.name}</div><div style={{fontSize:22,fontWeight:700,color:"#ef4444"}}>{'\u00a5'}{p.price}</div></div>)}
                <div className="form-group"><label>优惠券码（选填）</label><div style={{display:"flex",gap:8}}><input type="text" placeholder="输入优惠券码" value={couponInput} onChange={(e) => setCouponInput(e.target.value.toUpperCase())} /><button className="btn btn-outline btn-sm" style={{whiteSpace:"nowrap"}} onClick={async () => { await buyProduct(buyingId, couponInput); }}>使用</button></div></div>
                {my优惠券.filter(c => !c.used || (c.per_user_limit > 0 && c.used_count < c.per_user_limit) || c.per_user_limit === 0).slice(0, 5).map(c => (<div key={c.id} style={{padding:"8px 12px",background:"#fefce8",borderRadius:8,marginBottom:6,cursor:"pointer",fontSize:13,display:"flex",justifyContent:"space-between",alignItems:"center"}} onClick={() => setCouponInput(c.code)}><span style={{fontWeight:600,color:"#6366f1"}}>{c.code}</span><span style={{color:"#a16207"}}>{c.discount_type === "percentage" ? c.discount_value + "%" : "\u00a5" + c.discount_value} 优惠</span></div>))}
                <div style={{display:"flex",gap:10,margin去向p:20}}><button className="btn btn-primary" onClick={() => buyProduct(buyingId)}>直接购买</button><button className="btn btn-outline" onClick={() => { setBuyingId(null); setCouponInput(""); }}>取消</button></div>
              </div></div>);
        })()}
        {tab === "shop" && (<div className="card"><h3>商品列表</h3>{products.length === 0 ? <div className="empty">暂无商品</div> : (<div className="product-grid">{products.map((p) => (<div className="product-card" key={p.id}><div className="img">{p.image ? <img src={p.image} alt={p.name} /> : "\ud83d\udce6"}{p.stock > 0 && p.stock <= 10 && <span className="stock-badge">仅剩 {p.stock} 件</span>}{p.stock <= 0 && (<div className="soldout-badge"><span>已售罄</span></div>)}</div><div className="info"><div className="name">{p.name}</div>{p.description && <div className="desc">{p.description}</div>}<div className="bottom"><div className="price"><span className="unit">{'\u00a5'}</span>{p.price}</div><button className="buy-btn" disabled={p.stock <= 0} onClick={() => setBuyingId(p.id)}>{p.stock > 0 ? "立即购买" : "已售罄"}</button></div></div></div>))}</div>)}</div>)}
        {tab === "orders" && (<div className="card"><h3>My 订单</h3>{orders.length === 0 ? <div className="empty">暂无订单</div> : (<div className="table-wrap"><table><thead><tr><th>#</th><th>商品</th><th>金额</th><th>优惠</th><th>状态</th><th>时间</th></tr></thead><tbody>{orders.map((o) => (<tr key={o.id}><td>#{o.id}</td><td>{o.product_name || "Deleted 商品"}</td><td>{'\u00a5'}{o.amount}</td><td>{o.discount > 0 ? "-\u00a5" + o.discount : "-"}</td><td>{o.status === "paid" ? <span className="status-paid">已支付</span> : o.status}</td><td>{o.created_at}</td></tr>))}</tbody></table></div>)}</div>)}
        {tab === "rebates" && (<div className="card"><h3>返利记录</h3>{rebates.length === 0 ? <div className="empty">暂无返利</div> : (<div className="table-wrap"><table><thead><tr><th>#</th><th>来源</th><th>去向</th><th>金额</th><th>类型</th><th>时间</th></tr></thead><tbody>{rebates.map((r) => (<tr key={r.id}><td>#{r.id}</td><td>{r.from_phone}</td><td>{r.to_phone}</td><td>{'\u00a5'}{r.amount}</td><td><span className="tag tag-user">{r.rebate_type === "fixed" ? "固定" : r.rebate_type === "tiered" ? "阶梯" : "百分比"}</span></td><td>{r.created_at}</td></tr>))}</tbody></table></div>)}</div>)}
        {tab === "invitees" && (<div className="card"><h3>My 邀请</h3><p style={{fontSize:13,color:"#94a3b8",marginBottom:18,lineHeight:1.6}}>分享你的邀请码: <strong style={{color:"#6366f1",fontSize:16,letterSpacing:1}}>{stats?.invitation_code}</strong> 给好友，他们将成为你的邀请对象，购物时你会获得返利！</p>{invitees.length === 0 ? <div className="empty">暂无邀请</div> : (<div className="table-wrap"><table><thead><tr><th>手机号</th><th>昵称</th><th>加入时间</th></tr></thead><tbody>{invitees.map((inv) => (<tr key={inv.id}><td>{inv.phone}</td><td>{inv.nickname}</td><td>{inv.created_at}</td></tr>))}</tbody></table></div>)}</div>)}
        {tab === "coupons" && (<><div className="card"><h3>My 优惠券 {my优惠券.filter(c => !c.used || (c.per_user_limit > 0 && c.used_count < c.per_user_limit) || c.per_user_limit === 0).length > 0 && <span className="badge">{my优惠券.filter(c => !c.used || (c.per_user_limit > 0 && c.used_count < c.per_user_limit) || c.per_user_limit === 0).length} 可用</span>}</h3>{my优惠券.length === 0 ? <div className="empty">暂无优惠券，去下方领取吧！</div> : (<div className="coupon-list">{my优惠券.map((c) => (<div key={c.id} className={"coupon-card" + (c.used ? " used" : "")}><div className="coupon-left"><div className="coupon-value">{c.discount_type === "percentage" ? c.discount_value + "%" : "\u00a5" + c.discount_value}</div><div className="coupon-label">{c.discount_type === "percentage" ? "百分比折扣" : "固定"}</div></div><div className="coupon-right"><div className="coupon-code">{c.code}</div><div className="coupon-meta">满 {'\u00a5'}{c.min_purchase || 0} | {c.expiry_date || "永不过期"}</div>{c.used ? <span className="tag tag-admin" style={{margin去向p:6}}>已使用</span> : <span className="tag tag-user" style={{margin去向p:6}}>可用</span>}</div></div>))}</div>)}</div><div className="card"><h3>Available 优惠券</h3>{coupons.filter(c => !c.claimed).length === 0 ? <div className="empty">No 可用 coupons</div> : (<div className="coupon-list">{coupons.filter(c => !c.claimed).map((c) => (<div key={c.id} className="coupon-card"><div className="coupon-left"><div className="coupon-value">{c.discount_type === "percentage" ? c.discount_value + "%" : "\u00a5" + c.discount_value}</div><div className="coupon-label">{c.discount_type === "percentage" ? "百分比折扣" : "固定"}</div></div><div className="coupon-right"><div className="coupon-code">{c.code}</div><div className="coupon-meta">满 {'\u00a5'}{c.min_purchase || 0} | {c.expiry_date || "永不过期"} | 已使用 {c.used_count}/{c.usage_limit || "\u221e"}</div><button className="btn btn-primary btn-xs" style={{margin去向p:8}} onClick={() => claimCoupon(c.id)}>领取</button></div></div>))}</div>)}</div></>)}
      </div></div>);}