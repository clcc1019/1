import { useState } from "react";
import { Link } from "react-router-dom";
import { getApiUrl, setApiUrl } from "../apiConfig";

export default function Login({ api, onLogin }) {
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [showServer, setShowServer] = useState(false);
  const [serverUrl, setServerUrl] = useState(getApiUrl());

  function saveServer() {
    setApiUrl(serverUrl);
    setShowServer(false);
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const r = await fetch(api + "/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone, password }),
      });
      const d = await r.json();
      if (d.ok) {
        onLogin(d.user, String(d.user.id));
      } else {
        setError(d.msg || "登录失败");
      }
    } catch {
      setError("网络错误，请检查服务器地址");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-side">
        <div className="brand">
          <div className="icon">&#x1f6d2;</div>
          <h2>购物返利系统</h2>
          <p>消费即返利，邀请好友一起赚。购物越多，返利越多！</p>
        </div>
      </div>
      <div className="auth-form">
        <form className="auth-card" onSubmit={handleSubmit}>
          <div className="icon">&#x1f511;</div>
          <h1>欢迎回来</h1>
          <p className="sub">登录您的账户</p>
          {error && <div className="error">{error}</div>}
          <div className="form-group">
            <label>手机号</label>
            <input type="text" placeholder="请输入手机号" value={phone} onChange={(e) => setPhone(e.target.value)} required />
          </div>
          <div className="form-group">
            <label>密码</label>
            <input type="password" placeholder="请输入密码" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </div>
          <button className="btn btn-primary btn-full" type="submit" disabled={loading}>
            {loading ? "登录中..." : "登录"}
          </button>
          <div className="auth-link">
            还没有账户？<Link to="/register">立即注册</Link>
          </div>
          <div className="auth-link" style={{ marginTop: 6 }}>
            <a href="#" onClick={(e) => { e.preventDefault(); setPhone("admin"); setPassword("admin123"); }} style={{ fontSize: 12, color: "#94a3b8" }}>
              管理员入口
            </a>
          </div>
          <div className="auth-link" style={{ marginTop: 6 }}>
            <a href="#" onClick={(e) => { e.preventDefault(); setShowServer(!showServer); setServerUrl(getApiUrl()); }} style={{ fontSize: 12, color: "#64748b" }}>
              {showServer ? "收起" : "服务器设置"}
            </a>
          </div>
          {showServer && (
            <div style={{ marginTop: 8, display: "flex", gap: 6 }}>
              <input
                type="text"
                value={serverUrl}
                onChange={(e) => setServerUrl(e.target.value)}
                placeholder="http://192.168.0.102:5000/api"
                style={{ flex: 1, fontSize: 12, padding: "6px 8px", border: "1px solid #e2e8f0", borderRadius: 6 }}
              />
              <button type="button" onClick={saveServer} style={{ padding: "6px 12px", fontSize: 12, background: "#6366f1", color: "#fff", border: "none", borderRadius: 6, cursor: "pointer" }}>
                保存
              </button>
            </div>
          )}
        </form>
      </div>
    </div>
  );
}