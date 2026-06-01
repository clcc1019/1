import os
OUT = os.path.join(os.environ["USERPROFILE"], "Desktop", "购物系统", "backend", "static", "app.jsx")

JS = """const { useState, useEffect, useCallback } = React;
const API = '/api';

function apiCall(path, options = {}) {
  const token = localStorage.getItem('token');
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  if (token) headers['Authorization'] = 'Bearer ' + token;
  return fetch(API + path, { ...options, headers }).then(r => r.json());
}
"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(JS)
print("Wrote first chunk")
