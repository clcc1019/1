import os,sys,base64
OUT = os.path.join(os.environ["USERPROFILE"], "Desktop", "购物系统", "backend", "static", "app.jsx")

# --- Complete JSX content ---
# Using react.createElement is too verbose. Since Babel is loaded in page via type="text/babel",
# we can write JSX directly. But we need to avoid chars that conflict with Python triple quotes.
# The safest: use JSX with no backticks, and replace problematic chars.

JSX = r"""<script>
const { useState, useEffect, useCallback } = React;
const API = '/api';

function apiCall(path, options = {}) {
  const token = localStorage.getItem('token');
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  if (token) headers['Authorization'] = 'Bearer ' + token;
  return fetch(API + path, { ...options, headers }).then(r => r.json());
}

function LoginPage({ onLogin }) {
  const [phone, setPhone] = useState(""); const [password, setPassword] = useState("");
  const [error, setError] = useState(""); const [loading, setLoading] = useState(false);
  async function handleSubmit(e) {
    e.preventDefault(); setError(""); setLoading(true);
    try {
      const r = await fetch(API + "/login", { method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({phone,password}) });
      const d = await r.json();
      d.ok ? onLogin(d.user, String(d.user.id)) : setError(d.msg || "\u767b\u5f55\u5931\u8d25");
    } catch { setError("\u7f51\u7edc\u9519\u8bef\uff0c\u8bf7\u91cd\u8bd5"); }
    finally { setLoading(false); }
  }
  return (
    <div className="auth-page">
      <form className="auth-card" onSubmit={handleSubmit}>
        <h1>\u8d2d\u7269\u8fd4\u5229\u7cfb\u7edf</h1>
        <p className="sub">\u767b\u5f55\u60a8\u7684\u8d26\u6237</p>
        {error && <div className="error">{error}</div>}
        <div className="form-group">
          <label>\u624b\u673a\u53f7</label>
          <input type="text" placeholder="\u8bf7\u8f93\u5165\u624b\u673a\u53f7" value={phone} onChange={e=>setPhone(e.target.value)} required />
        </div>
        <div className="form-group">
          <label>\u5bc6\u7801</label>
          <input type="password" placeholder="\u8bf7\u8f93\u5165\u5bc6\u7801" value={password} onChange={e=>setPassword(e.target.value)} required />
        </div>
        <button className="btn btn-primary" type="submit" disabled={loading}>{loading?"\u767b\u5f55\u4e2d...":"\u767b\u5f55"}</button>
        <div className="auth-link">\u8fd8\u6ca1\u6709\u8d26\u6237\uff1f<a href="#register">\u7acb\u5373\u6ce8\u518c</a></div>
        <div className="auth-link" style={{marginTop:6}}>
          <a href="#" onClick={e=>{e.preventDefault();setPhone("admin");setPassword("admin123");}} style={{fontSize:12,color:"#999"}}>\u7ba1\u7406\u5458\u5165\u53e3</a>
        </div>
      </form>
    </div>
  );
}
</script>"""
with open(OUT, "w", encoding="utf-8") as f:
    f.write(JSX)
print(f"Written {len(JSX)} chars")
