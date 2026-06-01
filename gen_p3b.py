import os
OUT = os.path.join(os.environ["USERPROFILE"], "Desktop", "购物系统", "backend", "static", "app.jsx")

# Fix the dashboard: replace surrogate emoji with a simple text character
dashboard_fix = """

function Dashboard({ user, onLogout }) {
  const [tab, setTab] = useState("shop"); const [stats, setStats] = useState(null);
  const [products, setProducts] = useState([]); const [orders, setOrders] = useState([]);
  const [rebates, setRebates] = useState([]); const [invitees, setInvitees] = useState([]);
  const [coupons, setCoupons] = useState([]); const [myCoupons, setMyCoupons] = useState([]);
  const [toast, setToast] = useState(null); const [couponInput, setCouponInput] = useState("");
  const [buyingId, setBuyingId] = useState(null);
  function H() { const t = localStorage.getItem("token"); return t?{"Authorization":"Bearer "+t}:{}; }
  function showToast(msg, ok) { setToast({msg,ok}); setTimeout(()=>setToast(null),2500); }
  const loadStats = useCallback(async()=>{try{const r=await fetch(API+"/my-stats",{headers:H()});const d=await r.json();if(d.ok)setStats(d.stats)}catch{}},[]);
  const loadProducts = useCallback(async()=>{try{const r=await fetch(API+"/products",{headers:H()});const d=await r.json();if(d.ok)setProducts(d.products)}catch{}},[]);
  const loadOrders = useCallback(async()=>{try{const r=await fetch(API+"/orders",{headers:H()});const d=await r.json();if(d.ok)setOrders(d.orders)}catch{}},[]);
  const loadRebates = useCallback(async()=>{try{const r=await fetch(API+"/rebates",{headers:H()});const d=await r.json();if(d.ok)setRebates(d.rebates)}catch{}},[]);
  const loadInvitees = useCallback(async()=>{try{const r=await fetch(API+"/invitees",{headers:H()});const d=await r.json();if(d.ok)setInvitees(d.invitees)}catch{}},[]);
  const loadCoupons = useCallback(async()=>{try{const r=await fetch(API+"/coupons/available",{headers:H()});const d=await r.json();if(d.ok)setCoupons(d.coupons)}catch{}},[]);
  const loadMyCoupons = useCallback(async()=>{try{const r=await fetch(API+"/my-coupons",{headers:H()});const d=await r.json();if(d.ok)setMyCoupons(d.coupons)}catch{}},[]);
  useEffect(()=>{loadStats();loadProducts();loadOrders();loadRebates();loadInvitees();loadCoupons();loadMyCoupons();},[]);
  async function buyProduct(productId, couponCode) {
    try {
      const body={product_id:productId}; if(couponCode)body.coupon_code=couponCode;
      const r=await fetch(API+"/orders",{method:"POST",headers:{...H(),"Content-Type":"application/json"},body:JSON.stringify(body)});
      const d=await r.json(); showToast(d.msg||"\u8d2d\u4e70\u6210\u529f",d.ok);
      if(d.ok){setBuyingId(null);setCouponInput("");loadProducts();loadOrders();loadRebates();loadStats();loadMyCoupons();}
    } catch { showToast("\u7f51\u7edc\u9519\u8bef",false); }
  }
  async function claimCoupon(couponId) {
    const r=await fetch(API+"/coupons/claim",{method:"POST",headers:{...H(),"Content-Type":"application/json"},body:JSON.stringify({coupon_id:couponId})});
    const d=await r.json(); showToast(d.msg,d.ok); if(d.ok){loadCoupons();loadMyCoupons();}
  }

  return (
    <div className="app-layout">
      {toast&&<div className={"toast toast-"+(toast.ok?"success":"error")}>{toast.msg}</div>}
      <header className="header"><div className="logo">\u8d2d\u7269\u8fd4\u5229\u7cfb\u7edf</div><div className="user-info"><span>{user.nickname||user.phone}</span><button className="logout-btn" onClick={onLogout}>\u9000\u51fa</button></div></header>
      <div className="tabs">
        <button className={tab==="shop"?"active":""} onClick={()=>setTab("shop")}>\u5546\u57ce</button>
        <button className={tab==="orders"?"active":""} onClick={()=>setTab("orders")}>\u8ba2\u5355</button>
        <button className={tab==="rebates"?"active":""} onClick={()=>setTab("rebates")}>\u8fd4\u5229</button>
        <button className={tab==="invitees"?"active":""} onClick={()=>setTab("invitees")}>\u9080\u8bf7</button>
        <button className={tab==="coupons"?"active":""} onClick={()=>setTab("coupons")}>\u4f18\u60e0\u5238</button>
      </div>
      <div className="content">
        {stats&&(<div className="stats-grid">
          <div className="stat-card"><div className="label">\u6211\u7684\u9080\u8bf7\u7801</div><div className="code">{stats.invitation_code}</div></div>
          <div className="stat-card"><div className="label">\u4f59\u989d</div><div className="value" style={{color:"#10b981"}}>\u00a5{stats.balance||0}</div></div>
          <div className="stat-card"><div className="label">\u7d2f\u8ba1\u6d88\u8d39</div><div className="value">\u00a5{stats.total_bought}</div></div>
          <div className="stat-card"><div className="label">\u7d2f\u8ba1\u8fd4\u5229</div><div className="value">\u00a5{stats.total_rebate}</div></div>
          <div className="stat-card"><div className="label">\u9080\u8bf7\u4eba\u6570</div><div className="value">{stats.invitee_count}</div></div>
        </div>)}
        {buyingId&&(()=>{const p=products.find(x=>x.id===buyingId); return (
          <div className="modal-overlay" onClick={e=>{if(e.target===e.currentTarget){setBuyingId(null);setCouponInput("");}}}>
            <div className="modal">
              <h2>\u786e\u8ba4\u8d2d\u4e70</h2>
              {p&&(<div style={{marginBottom:20,background:"#f8fafc",padding:16,borderRadius:10}}><div style={{fontSize:16,fontWeight:600,marginBottom:4}}>{p.name}</div><div style={{fontSize:22,fontWeight:700,color:"#ef4444"}}>\u00a5{p.price}</div></div>)}
              <div className="form-group"><label>\u4f18\u60e0\u5238\u4ee3\u7801\uff08\u9009\u586b\uff09</label><div style={{display:"flex",gap:8}}><input type="text" placeholder="\u8f93\u5165\u4f18\u60e0\u5238\u4ee3\u7801" value={couponInput} onChange={e=>setCouponInput(e.target.value.toUpperCase())} /><button className="btn btn-outline btn-sm" style={{whiteSpace:"nowrap"}} onClick={async()=>{await buyProduct(buyingId,couponInput);}}>\u4f7f\u7528</button></div></div>
              {myCoupons.filter(c=>!c.used).slice(0,5).map(c=>(<div key={c.id} style={{padding:"8px 12px",background:"#fefce8",borderRadius:8,marginBottom:6,cursor:"pointer",fontSize:13,display:"flex",justifyContent:"space-between",alignItems:"center"}} onClick={()=>setCouponInput(c.code)}><span style={{fontWeight:600,color:"#6366f1"}}>{c.code}</span><span style={{color:"#a16207"}}>{c.discount_type==="percentage"?c.discount_value+"%":"\u00a5"+c.discount_value} \u4f18\u60e0</span></div>))}
              <div style={{display:"flex",gap:10,marginTop:20}}><button className="btn btn-primary" onClick={()=>buyProduct(buyingId)}>\u76f4\u63a5\u8d2d\u4e70</button><button className="btn btn-outline" onClick={()=>{setBuyingId(null);setCouponInput("");}}>\u53d6\u6d88</button></div>
            </div>
          </div>);
        })()}
        {tab==="shop"&&(<div className="card"><h3>\u5546\u54c1\u5217\u8868</h3>{products.length===0?<div className="empty">\u6682\u65e0\u5546\u54c1</div>:(<div className="product-grid">{products.map(p=>(<div className="product-card" key={p.id}><div className="img">{p.image?<img src={p.image} alt={p.name} style={{width:"100%",height:"100%",objectFit:"cover"}}/>:"\u25a1"}{p.stock>0&&p.stock<=10&&<span className="stock-badge">\u4ec5\u5269{p.stock}\u4ef6</span>}{p.stock<=0&&<div className="soldout-badge"><span>\u5df2\u552e\u7f44</span></div>}</div><div className="info"><div className="name">{p.name}</div>{p.description&&<div className="desc">{p.description}</div>}<div className="bottom"><div className="price"><span className="unit">\u00a5</span>{p.price}</div><button className="buy-btn" disabled={p.stock<=0} onClick={()=>setBuyingId(p.id)}>{p.stock>0?"\u7acb\u5373\u8d2d\u4e70":"\u5df2\u552e\u7f44"}</button></div></div></div>))}</div>)}</div>)}
        {tab==="orders"&&(<div className="card"><h3>\u6211\u7684\u8ba2\u5355</h3>{orders.length===0?<div className="empty">\u6682\u65e0\u8ba2\u5355</div>:(<div className="table-wrap"><table><thead><tr><th>\u8ba2\u5355\u53f7</th><th>\u5546\u54c1</th><th>\u91d1\u989d</th><th>\u4f18\u60e0</th><th>\u72b6\u6001</th><th>\u65f6\u95f4</th></tr></thead><tbody>{orders.map(o=>(<tr key={o.id}><td>#{o.id}</td><td>{o.product_name||"\u5df2\u5220\u9664"}</td><td>\u00a5{o.amount}</td><td>{o.discount>0?"-\u00a5"+o.discount:"-"}</td><td>{o.status==="paid"?<span className="status-paid">\u5df2\u652f\u4ed8</span>:o.status}</td><td>{o.created_at}</td></tr>))}</tbody></table></div>)}</div>)}
        {tab==="rebates"&&(<div className="card"><h3>\u8fd4\u5229\u8bb0\u5f55</h3>{rebates.length===0?<div className="empty">\u6682\u65e0\u8fd4\u5229</div>:(<div className="table-wrap"><table><thead><tr><th>\u7f16\u53f7</th><th>\u6765\u6e90</th><th>\u83b7\u5f97</th><th>\u91d1\u989d</th><th>\u7c7b\u578b</th><th>\u65f6\u95f4</th></tr></thead><tbody>{rebates.map(r=>(<tr key={r.id}><td>#{r.id}</td><td>{r.from_phone}</td><td>{r.to_phone}</td><td>\u00a5{r.amount}</td><td><span className="tag tag-user">{r.rebate_type==="fixed"?"\u56fa\u5b9a":r.rebate_type==="tiered"?"\u9636\u68af":"\u767e\u5206\u6bd4"}</span></td><td>{r.created_at}</td></tr>))}</tbody></table></div>)}</div>)}
        {tab==="invitees"&&(<div className="card"><h3>\u6211\u7684\u9080\u8bf7</h3><p style={{fontSize:13,color:"#888",marginBottom:14}}>\u5206\u4eab\u4f60\u7684\u9080\u8bf7\u7801 <strong>{stats?.invitation_code}</strong> \u7ed9\u597d\u53cb\uff0c\u4ed6\u4eec\u5c06\u6210\u4e3a\u4f60\u7684\u9080\u8bf7\u5bf9\u8c61\uff0c\u8d2d\u7269\u65f6\u4f60\u4f1a\u83b7\u5f97\u8fd4\u5229\uff01</p>{invitees.length===0?<div className="empty">\u6682\u65e0\u9080\u8bf7</div>:(<div className="table-wrap"><table><thead><tr><th>\u624b\u673a\u53f7</th><th>\u6635\u79f0</th><th>\u52a0\u5165\u65f6\u95f4</th></tr></thead><tbody>{invitees.map(inv=>(<tr key={inv.id}><td>{inv.phone}</td><td>{inv.nickname}</td><td>{inv.created_at}</td></tr>))}</tbody></table></div>)}</div>)}
        {tab==="coupons"&&(<><div className="card"><h3>\u6211\u7684\u4f18\u60e0\u5238 {myCoupons.filter(c=>!c.used).length>0&&<span className="badge">{myCoupons.filter(c=>!c.used).length} \u53ef\u7528</span>}</h3>{myCoupons.length===0?<div className="empty">\u6682\u65e0\u4f18\u60e0\u5238\uff0c\u53bb\u4e0b\u65b9\u9886\u53d6\u5427\uff01</div>:(<div className="coupon-list">{myCoupons.map(c=>(<div key={c.id} className={"coupon-card"+(c.used?" used":"")}><div className="coupon-left"><div className="coupon-value">{c.discount_type==="percentage"?c.discount_value+"%":"\u00a5"+c.discount_value}</div><div className="coupon-label">{c.discount_type==="percentage"?"\u767e\u5206\u6bd4\u6298\u6263":"\u56fa\u5b9a"}</div></div><div className="coupon-right"><div className="coupon-code">{c.code}</div><div className="coupon-meta">\u6ee1\u00a5{c.min_purchase||0} | {c.expiry_date||"\u6c38\u4e0d\u8fc7\u671f"}</div>{c.used?<span className="tag tag-admin" style={{marginTop:6}}>\u5df2\u4f7f\u7528</span>:<span className="tag tag-user" style={{marginTop:6}}>\u53ef\u7528</span>}</div></div>))}</div>)}</div><div className="card"><h3>\u53ef\u9886\u53d6\u4f18\u60e0\u5238</h3>{coupons.filter(c=>!c.claimed).length===0?<div className="empty">\u6682\u65e0\u53ef\u9886\u53d6\u7684\u4f18\u60e0\u5238</div>:(<div className="coupon-list">{coupons.filter(c=>!c.claimed).map(c=>(<div key={c.id} className="coupon-card"><div className="coupon-left"><div className="coupon-value">{c.discount_type==="percentage"?c.discount_value+"%":"\u00a5"+c.discount_value}</div><div className="coupon-label">{c.discount_type==="percentage"?"\u767e\u5206\u6bd4\u6298\u6263":"\u56fa\u5b9a"}</div></div><div className="coupon-right"><div className="coupon-code">{c.code}</div><div className="coupon-meta">\u6ee1\u00a5{c.min_purchase||0} | {c.expiry_date||"\u6c38\u4e0d\u8fc7\u671f"} | \u5df2\u7528{c.used_count}/{c.usage_limit||"\u221e"}</div><button className="btn btn-primary btn-xs" style={{marginTop:8}} onClick={()=>claimCoupon(c.id)}>\u9886\u53d6</button></div></div>))}</div>)}</div></>)}
      </div>
    </div>
  );
}
"""

with open(OUT, "a", encoding="utf-8") as f:
    f.write(dashboard_fix)
print(f"Appended Dashboard: {len(dashboard_fix)} chars")
