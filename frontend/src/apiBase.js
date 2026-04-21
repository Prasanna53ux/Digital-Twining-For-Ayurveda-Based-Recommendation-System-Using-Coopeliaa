/**
 * API base URL for fetch calls.
 * - Vite dev: relative `/api/...` so the dev-server proxy reaches the backend.
 * - Production build (`vite build` / `vite preview`): defaults to local backend unless
 *   you set `VITE_API_URL` (e.g. `https://your-api.com` or empty string for same-origin).
 */
export function apiUrl(path) {
  const p = path.startsWith("/") ? path : `/${path}`;
  if (import.meta.env.DEV) {
    return p;
  }
  const base = import.meta.env.VITE_API_URL;
  if (base != null && String(base).trim() !== "") {
    return `${String(base).replace(/\/$/, "")}${p}`;
  }
  return `http://127.0.0.1:8000${p}`;
}
