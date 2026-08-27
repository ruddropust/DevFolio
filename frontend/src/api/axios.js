import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api",
});

export function getVisitorId() {
  let id = localStorage.getItem("devfolio_visitor_id");
  if (!id) {
    id = crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`;
    localStorage.setItem("devfolio_visitor_id", id);
  }
  return id;
}

api.interceptors.request.use((config) => {
  const access = localStorage.getItem("devfolio_access");
  if (access) config.headers.Authorization = `Bearer ${access}`;
  config.headers["X-Visitor-Id"] = getVisitorId();
  return config;
});

let refreshing = null;
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status !== 401 || original?._retry || original?.url?.includes("auth/")) {
      return Promise.reject(error);
    }
    const isPublicRead = (
      original?.method?.toLowerCase() === "get"
      && !window.location.pathname.startsWith("/dashboard")
    );
    if (isPublicRead) {
      original._retry = true;
      localStorage.removeItem("devfolio_access");
      localStorage.removeItem("devfolio_refresh");
      delete original.headers.Authorization;
      return api(original);
    }
    const refresh = localStorage.getItem("devfolio_refresh");
    if (!refresh) return Promise.reject(error);
    original._retry = true;
    try {
      refreshing ||= api.post("/auth/refresh/", { refresh });
      const result = await refreshing;
      refreshing = null;
      localStorage.setItem("devfolio_access", result.data.access);
      original.headers.Authorization = `Bearer ${result.data.access}`;
      return api(original);
    } catch (refreshError) {
      refreshing = null;
      localStorage.removeItem("devfolio_access");
      localStorage.removeItem("devfolio_refresh");
      window.location.assign("/login");
      return Promise.reject(refreshError);
    }
  },
);

export default api;
