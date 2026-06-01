import { Routes, Route, Navigate } from "react-router-dom";
import { useState, useEffect } from "react";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import Admin from "./pages/Admin";
import { getApiUrl } from "./apiConfig";

export default function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const API = getApiUrl();

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (token) {
      fetch(API + "/me", { headers: { Authorization: "Bearer " + token } })
        .then((r) => r.json())
        .then((d) => {
          if (d.ok) setUser(d.user);
          else localStorage.removeItem("token");
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  function login(userData, token) {
    localStorage.setItem("token", token);
    setUser(userData);
  }

  function logout() {
    localStorage.removeItem("token");
    setUser(null);
  }

  if (loading) {
    return <div className="loading-page">加载中...</div>;
  }

  if (!user) {
    return (
      <Routes>
        <Route path="/register" element={<Register api={API} onLogin={login} />} />
        <Route path="*" element={<Login api={API} onLogin={login} />} />
      </Routes>
    );
  }

  if (user.is_admin) {
    return <Admin api={API} user={user} onLogout={logout} />;
  }

  return (
    <Routes>
      <Route path="*" element={<Dashboard api={API} user={user} onLogout={logout} />} />
    </Routes>
  );
}