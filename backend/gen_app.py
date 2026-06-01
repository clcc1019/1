import os, re

SRC = r"C:\Users\13703\Desktop\购物系统\frontend\src\pages"
DST = r"C:\Users\13703\Desktop\购物系统\backend\static\app.jsx"

def read(name):
    with open(os.path.join(SRC, name), "r", encoding="utf-8") as f:
        return f.read()

def clean(c):
    c = re.sub(r'^import .+$', r'', c, flags=re.MULTILINE)
    c = re.sub(r'^export default function', r'function', c, flags=re.MULTILINE)
    c = re.sub(r'^export ', r'', c, flags=re.MULTILINE)
    c = re.sub(r"useNavigate\(\)", r"''", c)
    c = re.sub(r"<Link\s+to=(?:{[^}]+}|""[^""]+""|'[^']+')\s*>", r"<a href='#' onClick={e => e.preventDefault()}>", c)
    c = re.sub(r"</Link>", r"</a>", c)
    c = re.sub(r"const nav = useNavigate\(\);", r"", c)
    c = re.sub(r"from ['\"]react-router-dom['\"];?", r"", c)
    return c.strip()

login = clean(read("Login.jsx"))
register = clean(read("Register.jsx"))
dashboard = clean(read("Dashboard.jsx"))
admin = clean(read("Admin.jsx"))

# Rename components
login = login.replace("Login({ api, onLogin })", "LoginPage({ onLogin })")
register = register.replace("Register({ api, onLogin })", "RegisterPage({ onLogin })")
dashboard = dashboard.replace("Dashboard({ api, user, onLogout })", "Dashboard({ user, onLogout })")
admin = admin.replace("Admin({ api, user, onLogout })", "Admin({ user, onLogout })")

# Replace api references
for comp in [login, register, dashboard, admin]:
    comp = comp.replace("api +", "API +")
    comp = re.sub(r'const headers = \{ Authorization: "Bearer " \+ user\.id \}', 'const headers = {}', comp)
    comp = re.sub(r'"[^"]+user\.id[^"]*"', '""', comp)

# Write combined file
with open(DST, "w", encoding="utf-8") as f:
    f.write("""const { useState, useEffect, useCallback } = React;
const API = '/api';

function apiCall(path, options = {}) {
  const token = localStorage.getItem('token');
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  if (token) headers['Authorization'] = 'Bearer ' + token;
  return fetch(API + path, { ...options, headers }).then(r => r.json());
}

""")
    f.write(login + "\n\n")
    f.write(register + "\n\n")
    f.write(dashboard + "\n\n")
    f.write(admin + "\n\n")
    f.write("""
function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [hash, setHash] = useState(window.location.hash.replace('#', '') || 'login');

  useEffect(() => {
    const cb = () => setHash(window.location.hash.replace('#', '') || 'login');
    window.addEventListener('hashchange', cb);
    return () => window.removeEventListener('hashchange', cb);
  }, []);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      apiCall('/me').then(d => {
        if (d.ok) setUser(d.user);
        else localStorage.removeItem('token');
      }).finally(() => setLoading(false));
    } else { setLoading(false); }
  }, []);

  function handleLogin(userData) {
    localStorage.setItem('token', String(userData.id));
    setUser(userData);
    window.location.hash = '';
  }

  function handleLogout() {
    localStorage.removeItem('token');
    setUser(null);
    window.location.hash = '#login';
  }

  if (loading) return <div className='loading-page'>...</div>;

  if (!user) {
    if (hash === 'register') return <RegisterPage onLogin={handleLogin} />;
    return <LoginPage onLogin={handleLogin} />;
  }

  if (user.is_admin) return <Admin user={user} onLogout={handleLogout} />;
  return <Dashboard user={user} onLogout={handleLogout} />;
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
""")

print("app.jsx written successfully")
