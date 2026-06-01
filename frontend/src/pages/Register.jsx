import { useState } from "react";
import { Link } from "react-router-dom";

export default function Register({ api, onLogin }) {
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [nickname, setNickname] = useState("");
  const [invitedBy, setInvitedBy] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const r = await fetch(api + "/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone, password, nickname: nickname || phone, invited_by: invitedBy }),
      });
      const d = await r.json();
      if (d.ok) {
        onLogin(d.user, String(d.user.id));
      } else {
        setError(d.msg || "注册失败");
      }
    } catch {
      setError("网络错误，请重试");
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
          <p>加入我们，开始消费赚返利。邀请好友，共享收益！</p>
        </div>
      </div>
      <div className="auth-form">
        <form className="auth-card" onSubmit={handleSubmit}>
          <div className="icon">&#x1f4dd;</div>
          <h1>注册新账户</h1>
          <p className="sub">加入购物返利系统</p>
          {error && <div className="error">{error}</div>}
          <div className="form-group">
            <label>手机号</label>
            <input type="text" placeholder="请输入手机号" value={phone} onChange={(e) => setPhone(e.target.value)} required />
          </div>
          <div className="form-group">
            <label>密码</label>
            <input type="password" placeholder="至少6位密码" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </div>
          <div className="form-group">
            <label>昵称（选填）</label>
            <input type="text" placeholder="默认使用手机号" value={nickname} onChange={(e) => setNickname(e.target.value)} />
          </div>
          <div className="form-group">
            <label>邀请码（选填）</label>
            <input type="text" placeholder="输入邀请人的邀请码" value={invitedBy} onChange={(e) => setInvitedBy(e.target.value.toUpperCase())} />
            <p className="hint">填写邀请码后，您的消费将为邀请人产生返利</p>
          </div>
          <button className="btn btn-primary btn-full" type="submit" disabled={loading}>
            {loading ? "注册中..." : "注册"}
          </button>
          <div className="auth-link">
            已有账户？<Link to="/login">立即登录</Link>
          </div>
        </form>
      </div>
    </div>
  );
}