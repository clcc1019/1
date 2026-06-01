import os

STATIC = r"C:\Users\13703\Desktop\购物系统\backend\static"

js = '''
const { useState, useEffect } = React;
const API = "/api";

function apiCall(path, options = {}) {
  const token = localStorage.getItem("token");
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (token) headers["Authorization"] = "Bearer " + token;
  return fetch(API + path, { ...options, headers }).then(function(r) { return r.json(); });
}

function LoginPage(props) {
  var phone = useState("")[0], setPhone = useState("")[1];
  var password = useState("")[0], setPassword = useState("")[1];
  var error = useState("")[0], setError = useState("")[1];
  var loading = useState(false)[0], setLoading = useState(false)[1];

  function handleSubmit(e) {
    e.preventDefault();
    setError(""); setLoading(true);
    apiCall("/login", { method: "POST", body: JSON.stringify({ phone: phone, password: password }) }).then(function(d) {
      if (d.ok) props.onLogin(d.user);
      else setError(d.msg || "登录失败");
      setLoading(false);
    }).catch(function() { setError("网络错误"); setLoading(false); });
  }

  return React.createElement("div", { className: "auth-page" },
    React.createElement("form", { className: "auth-card", onSubmit: handleSubmit },
      React.createElement("h1", null, "购物返利系统"),
      React.createElement("p", { className: "sub" }, "登录您的账户"),
      error && React.createElement("div", { className: "err" }, error),
      React.createElement("div", { className: "fg" },
        React.createElement("label", null, "手机号"),
        React.createElement("input", { type: "text", placeholder: "请输入手机号", value: phone, onChange: function(e) { setPhone(e.target.value); }, required: true })
      ),
      React.createElement("div", { className: "fg" },
        React.createElement("label", null, "密码"),
        React.createElement("input", { type: "password", placeholder: "请输入密码", value: password, onChange: function(e) { setPassword(e.target.value); }, required: true })
      ),
      React.createElement("button", { className: "btn btn-p", type: "submit", disabled: loading }, loading ? "登录中..." : "登录"),
      React.createElement("div", { className: "al" },
        "还没有账户？",
        React.createElement("a", { href: "#register", onClick: function(e) { e.preventDefault(); window.location.hash = "#register"; } }, "立即注册")
      ),
      React.createElement("div", { className: "al", style: { marginTop: 6 } },
        React.createElement("a", { href: "#", onClick: function(e) { e.preventDefault(); setPhone("admin"); setPassword("admin123"); }, style: { fontSize: 12, color: "#999" } }, "管理员入口 (admin / admin123)")
      )
    )
  );
}

function RegisterPage(props) {
  var phone = useState("")[0], setPhone = useState("")[1];
  var password = useState("")[0], setPassword = useState("")[1];
  var nickname = useState("")[0], setNickname = useState("")[1];
  var invitedBy = useState("")[0], setInvitedBy = useState("")[1];
  var error = useState("")[0], setError = useState("")[1];
  var loading = useState(false)[0], setLoading = useState(false)[1];

  function handleSubmit(e) {
    e.preventDefault();
    setError(""); setLoading(true);
    apiCall("/register", { method: "POST", body: JSON.stringify({ phone: phone, password: password, nickname: nickname || phone, invited_by: invitedBy }) }).then(function(d) {
      if (d.ok) props.onLogin(d.user);
      else setError(d.msg || "注册失败");
      setLoading(false);
    }).catch(function() { setError("网络错误"); setLoading(false); });
  }

  return React.createElement("div", { className: "auth-page" },
    React.createElement("form", { className: "auth-card", onSubmit: handleSubmit },
      React.createElement("h1", null, "注册新账户"),
      React.createElement("p", { className: "sub" }, "加入购物返利系统"),
      error && React.createElement("div", { className: "err" }, error),
      React.createElement("div", { className: "fg" },
        React.createElement("label", null, "手机号"),
        React.createElement("input", { type: "text", placeholder: "请输入手机号", value: phone, onChange: function(e) { setPhone(e.target.value); }, required: true })
      ),
      React.createElement("div", { className: "fg" },
        React.createElement("label", null, "密码"),
        React.createElement("input", { type: "password", placeholder: "至少6位密码", value: password, onChange: function(e) { setPassword(e.target.value); }, required: true })
      ),
      React.createElement("div", { className: "fg" },
        React.createElement("label", null, "昵称（选填）"),
        React.createElement("input", { type: "text", placeholder: "默认使用手机号", value: nickname, onChange: function(e) { setNickname(e.target.value); } })
      ),
      React.createElement("div", { className: "fg" },
        React.createElement("label", null, "邀请码（选填）"),
        React.createElement("input", { type: "text", placeholder: "输入邀请人的邀请码", value: invitedBy, onChange: function(e) { setInvitedBy(e.target.value.toUpperCase()); } }),
        React.createElement("p", { className: "hint" }, "填写邀请码后，您的消费将为邀请人产生返利")
      ),
      React.createElement("button", { className: "btn btn-p", type: "submit", disabled: loading }, loading ? "注册中..." : "注册"),
      React.createElement("div", { className: "al" },
        "已有账户？",
        React.createElement("a", { href: "#login", onClick: function(e) { e.preventDefault(); window.location.hash = "#login"; } }, "立即登录")
      )
    )
  );
}

with open(os.path.join(STATIC, "app.js"), "w", encoding="utf-8") as f:
    f.write(js)
print("Part 1 done")
