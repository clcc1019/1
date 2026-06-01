import os
OUT = os.path.join(os.environ["USERPROFILE"], "Desktop", "购物系统", "backend", "static", "app.jsx")

register = """

function RegisterPage({ onLogin }) {
  const [phone, setPhone] = useState(""); const [password, setPassword] = useState("");
  const [nickname, setNickname] = useState(""); const [invitedBy, setInvitedBy] = useState("");
  const [error, setError] = useState(""); const [loading, setLoading] = useState(false);
  async function handleSubmit(e) {
    e.preventDefault(); setError(""); setLoading(true);
    try {
      const r = await fetch(API + "/register", { method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({phone,password,nickname:nickname||phone,invited_by:invitedBy}) });
      const d = await r.json();
      d.ok ? onLogin(d.user, String(d.user.id)) : setError(d.msg || "\u6ce8\u518c\u5931\u8d25");
    } catch { setError("\u7f51\u7edc\u9519\u8bef\uff0c\u8bf7\u91cd\u8bd5"); }
    finally { setLoading(false); }
  }
  return (
    <div className="auth-page">
      <form className="auth-card" onSubmit={handleSubmit}>
        <h1>\u6ce8\u518c\u65b0\u8d26\u6237</h1>
        <p className="sub">\u52a0\u5165\u8d2d\u7269\u8fd4\u5229\u7cfb\u7edf</p>
        {error && <div className="error">{error}</div>}
        <div className="form-group">
          <label>\u624b\u673a\u53f7</label>
          <input type="text" placeholder="\u8bf7\u8f93\u5165\u624b\u673a\u53f7" value={phone} onChange={e=>setPhone(e.target.value)} required />
        </div>
        <div className="form-group">
          <label>\u5bc6\u7801</label>
          <input type="password" placeholder="\u81f3\u5c116\u4f4d\u5bc6\u7801" value={password} onChange={e=>setPassword(e.target.value)} required />
        </div>
        <div className="form-group">
          <label>\u6635\u79f0\uff08\u9009\u586b\uff09</label>
          <input type="text" placeholder="\u9ed8\u8ba4\u4f7f\u7528\u624b\u673a\u53f7" value={nickname} onChange={e=>setNickname(e.target.value)} />
        </div>
        <div className="form-group">
          <label>\u9080\u8bf7\u7801\uff08\u9009\u586b\uff0c\u9080\u8bf7\u4eba\u624b\u673a\u540e\u56db\u4f4d\uff09</label>
          <input type="text" placeholder="\u8f93\u5165\u9080\u8bf7\u4eba\u7684\u624b\u673a\u540e\u56db\u4f4d" value={invitedBy} onChange={e=>setInvitedBy(e.target.value.toUpperCase())} />
          <p className="hint">\u9080\u8bf7\u7801\u5373\u624b\u673a\u53f7\u540e\u56db\u4f4d\uff0c\u586b\u5199\u540e\u6d88\u8d39\u5c06\u4e3a\u9080\u8bf7\u4eba\u4ea7\u751f\u8fd4\u5229</p>
        </div>
        <button className="btn btn-primary" type="submit" disabled={loading}>{loading?"\u6ce8\u518c\u4e2d...":"\u6ce8\u518c"}</button>
        <div className="auth-link">\u5df2\u6709\u8d26\u6237\uff1f<a href="#login">\u7acb\u5373\u767b\u5f55</a></div>
      </form>
    </div>
  );
}
"""

with open(OUT, "a", encoding="utf-8") as f:
    f.write(register)
print(f"Appended Register: {len(register)} chars")
