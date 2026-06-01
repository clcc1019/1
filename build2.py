import os
OUT = os.path.join(os.environ["USERPROFILE"], "Desktop", "购物系统", "backend", "static", "app.jsx")

# Part 1: Login, Register, Dashboard
JS = r"""const { useState, useEffect, useCallback } = React;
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
  return (React.createElement("div",{className:"auth-page"},
    React.createElement("form",{className:"auth-card",onSubmit:handleSubmit},
      React.createElement("h1",null,"\u8d2d\u7269\u8fd4\u5229\u7cfb\u7edf"),
      React.createElement("p",{className:"sub"},"\u767b\u5f55\u60a8\u7684\u8d26\u6237"),
      error && React.createElement("div",{className:"error"},error),
      React.createElement("div",{className:"form-group"},
        React.createElement("label",null,"\u624b\u673a\u53f7"),
        React.createElement("input",{type:"text",placeholder:"\u8bf7\u8f93\u5165\u624b\u673a\u53f7",value:phone,onChange:function(e){return setPhone(e.target.value)},required:true})
      ),
      React.createElement("div",{className:"form-group"},
        React.createElement("label",null,"\u5bc6\u7801"),
        React.createElement("input",{type:"password",placeholder:"\u8bf7\u8f93\u5165\u5bc6\u7801",value:password,onChange:function(e){return setPassword(e.target.value)},required:true})
      ),
      React.createElement("button",{className:"btn btn-primary",type:"submit",disabled:loading},loading?"\u767b\u5f55\u4e2d...":"\u767b\u5f55"),
      React.createElement("div",{className:"auth-link"},"\u8fd8\u6ca1\u6709\u8d26\u6237\uff1f",React.createElement("a",{href:"#register"},"\u7acb\u5373\u6ce8\u518c")),
      React.createElement("div",{className:"auth-link",style:{marginTop:6}},
        React.createElement("a",{href:"#",onClick:function(e){e.preventDefault();setPhone("admin");setPassword("admin123");},style:{fontSize:12,color:"#999"}},"\u7ba1\u7406\u5458\u5165\u53e3")
      )
    )
  ));
}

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
  return (React.createElement("div",{className:"auth-page"},
    React.createElement("form",{className:"auth-card",onSubmit:handleSubmit},
      React.createElement("h1",null,"\u6ce8\u518c\u65b0\u8d26\u6237"),
      React.createElement("p",{className:"sub"},"\u52a0\u5165\u8d2d\u7269\u8fd4\u5229\u7cfb\u7edf"),
      error && React.createElement("div",{className:"error"},error),
      React.createElement("div",{className:"form-group"},
        React.createElement("label",null,"\u624b\u673a\u53f7"),
        React.createElement("input",{type:"text",placeholder:"\u8bf7\u8f93\u5165\u624b\u673a\u53f7",value:phone,onChange:function(e){return setPhone(e.target.value)},required:true})),
      React.createElement("div",{className:"form-group"},
        React.createElement("label",null,"\u5bc6\u7801"),
        React.createElement("input",{type:"password",placeholder:"\u81f3\u5c116\u4f4d\u5bc6\u7801",value:password,onChange:function(e){return setPassword(e.target.value)},required:true})),
      React.createElement("div",{className:"form-group"},
        React.createElement("label",null,"\u6635\u79f0\uff08\u9009\u586b\uff09"),
        React.createElement("input",{type:"text",placeholder:"\u9ed8\u8ba4\u4f7f\u7528\u624b\u673a\u53f7",value:nickname,onChange:function(e){return setNickname(e.target.value)}})),
      React.createElement("div",{className:"form-group"},
        React.createElement("label",null,"\u9080\u8bf7\u7801\uff08\u9009\u586b\uff0c\u9080\u8bf7\u4eba\u624b\u673a\u540e\u56db\u4f4d\uff09"),
        React.createElement("input",{type:"text",placeholder:"\u8f93\u5165\u9080\u8bf7\u4eba\u7684\u624b\u673a\u540e\u56db\u4f4d",value:invitedBy,onChange:function(e){return setInvitedBy(e.target.value.toUpperCase())}}),
        React.createElement("p",{className:"hint"},"\u9080\u8bf7\u7801\u5373\u624b\u673a\u53f7\u540e\u56db\u4f4d\uff0c\u586b\u5199\u540e\u6d88\u8d39\u5c06\u4e3a\u9080\u8bf7\u4eba\u4ea7\u751f\u8fd4\u5229")
      ),
      React.createElement("button",{className:"btn btn-primary",type:"submit",disabled:loading},loading?"\u6ce8\u518c\u4e2d...":"\u6ce8\u518c"),
      React.createElement("div",{className:"auth-link"},"\u5df2\u6709\u8d26\u6237\uff1f",React.createElement("a",{href:"#login"},"\u7acb\u5373\u767b\u5f55"))
    )
  ));
}
"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(JS)
print("Part 1 written")
