import { createContext, useContext, useEffect, useState } from "react";

const ThemeContext = createContext(null);

export function ThemeProvider({ children }) {
  const [theme, setTheme] = useState(() => localStorage.getItem("devfolio_theme") || (window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light"));
  const [skin, setSkinState] = useState(() => localStorage.getItem("devfolio_skin") || "D");
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("devfolio_theme", theme);
  }, [theme]);
  useEffect(() => {
    document.documentElement.dataset.skin = skin;
    localStorage.setItem("devfolio_skin", skin);
  }, [skin]);
  const setSkin = (nextSkin) => {
    setSkinState(nextSkin);
    if (nextSkin === "B") setTheme("dark");
  };
  return <ThemeContext.Provider value={{ theme, skin, setSkin, toggleTheme: () => setTheme((value) => value === "dark" ? "light" : "dark") }}>{children}</ThemeContext.Provider>;
}

export const useTheme = () => useContext(ThemeContext);
