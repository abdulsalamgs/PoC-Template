const BASE = import.meta.env.VITE_API_BASE_URL;
const TOKEN_KEY = 'auth_token';

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(t) {
  localStorage.setItem(TOKEN_KEY, t);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

export async function apiFetch(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  const token = getToken();
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  let body = options.body;
  if (options.json !== undefined) {
    headers['Content-Type'] = 'application/json';
    body = JSON.stringify(options.json);
  }

  const resp = await fetch(`${BASE}${path}`, {
    ...options,
    headers,
    body,
  });

  if (resp.status === 401) {
    clearToken();
    if (window.location.pathname !== '/login') {
      window.location.href = '/login';
    }
    const data = await resp.json().catch(() => ({}));
    throw { status: 401, detail: data.detail || 'Unauthorized' };
  }

  if (resp.status === 204) {
    return null;
  }

  const data = await resp.json();
  if (!resp.ok) {
    throw { status: resp.status, detail: data.detail || 'An error occurred' };
  }
  return data;
}

export async function loginRequest(email, password) {
  const body = new URLSearchParams({ username: email, password });
  const resp = await fetch(`${BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: body.toString(),
  });
  const data = await resp.json();
  if (!resp.ok) {
    throw { status: resp.status, detail: data.detail || 'Login failed' };
  }
  return data;
}
