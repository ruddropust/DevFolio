import { createContext, useContext, useEffect, useState } from "react";
import api from "../api/axios";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!localStorage.getItem("devfolio_access")) {
      setLoading(false);
      return;
    }
    api.get("/auth/me/").then(({ data }) => setUser(data)).catch(() => {
      localStorage.removeItem("devfolio_access");
      localStorage.removeItem("devfolio_refresh");
    }).finally(() => setLoading(false));
  }, []);

  async function login(username, password) {
    const { data } = await api.post("/auth/login/", { username, password });
    localStorage.setItem("devfolio_access", data.access);
    localStorage.setItem("devfolio_refresh", data.refresh);
    setUser(data.user);
    return data.user;
  }

  async function logout() {
    try { await api.post("/auth/logout/", { refresh: localStorage.getItem("devfolio_refresh") }); } catch { /* token may already be expired */ }
    localStorage.removeItem("devfolio_access");
    localStorage.removeItem("devfolio_refresh");
    setUser(null);
  }

  return <AuthContext.Provider value={{ user, isOwner: Boolean(user), login, logout, loading }}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
