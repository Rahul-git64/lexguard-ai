"use client";

import * as React from "react";
import { saveThemePreference } from "@/lib/storage";
import { getInitialClientTheme } from "@/lib/useReportSession";

type Theme = "light" | "dark";

interface ThemeContextValue {
  theme: Theme;
  toggleTheme: () => void;
}

const ThemeContext = React.createContext<ThemeContextValue>({
  theme: "light",
  toggleTheme: () => {},
});

function subscribeTheme(callback: () => void): () => void {
  if (typeof window === "undefined") return () => {};
  window.addEventListener("lexguard-theme", callback);
  return () => window.removeEventListener("lexguard-theme", callback);
}

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const theme = React.useSyncExternalStore<Theme>(
    subscribeTheme,
    getInitialClientTheme,
    () => "light"
  );

  React.useEffect(() => {
    document.documentElement.classList.toggle("dark", theme === "dark");
  }, [theme]);

  const toggleTheme = React.useCallback(() => {
    const next: Theme = theme === "dark" ? "light" : "dark";
    saveThemePreference(next);
    document.documentElement.classList.toggle("dark", next === "dark");
    window.dispatchEvent(new Event("lexguard-theme"));
  }, [theme]);

  return (
    <ThemeContext.Provider value={{ theme, toggleTheme }}>
      {children}
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  return React.useContext(ThemeContext);
}
