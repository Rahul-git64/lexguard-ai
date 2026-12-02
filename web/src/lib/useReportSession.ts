"use client";

import * as React from "react";
import type { Report } from "./api/types";
import { loadChatHistory, type StoredChatEntry } from "./storage";

const REPORT_PREFIX = "lexguard:report:";
const LAST_REPORT_KEY = "lexguard:last_report_id";
const LLM_MODE_KEY = "lexguard:llm_mode";
const THEME_KEY = "lexguard:theme";

function subscribeStorage(callback: () => void): () => void {
  if (typeof window === "undefined") return () => {};
  window.addEventListener("storage", callback);
  window.addEventListener("lexguard-storage", callback);
  return () => {
    window.removeEventListener("storage", callback);
    window.removeEventListener("lexguard-storage", callback);
  };
}

/**
 * Reads a Report from sessionStorage without synchronous setState in useEffect
 * and without SSR hydration mismatch (returns `undefined` on server/first paint).
 */
export function useSessionReport(
  reportId: string
): Report | null | undefined {
  const raw = React.useSyncExternalStore(
    subscribeStorage,
    () => {
      try {
        return window.sessionStorage.getItem(`${REPORT_PREFIX}${reportId}`);
      } catch {
        return null;
      }
    },
    () => undefined
  );

  return React.useMemo(() => {
    if (raw === undefined) return undefined;
    if (raw === null) return null;
    try {
      return JSON.parse(raw) as Report;
    } catch {
      return null;
    }
  }, [raw]);
}

export function useLastReportId(): string | null {
  return React.useSyncExternalStore(
    subscribeStorage,
    () => {
      try {
        return window.sessionStorage.getItem(LAST_REPORT_KEY);
      } catch {
        return null;
      }
    },
    () => null
  );
}

export function useStoredLlmMode(): "api" | "local" {
  const raw = React.useSyncExternalStore(
    subscribeStorage,
    () => {
      try {
        return window.sessionStorage.getItem(LLM_MODE_KEY);
      } catch {
        return null;
      }
    },
    () => "api"
  );
  return raw === "local" ? "local" : "api";
}

export function useInitialChatHistory(reportId: string): StoredChatEntry[] {
  const [history] = React.useState<StoredChatEntry[]>(() =>
    loadChatHistory(reportId)
  );
  return history;
}

export function useClientMounted(): boolean {
  return React.useSyncExternalStore(
    () => () => {},
    () => true,
    () => false
  );
}

export function getInitialClientTheme(): "light" | "dark" {
  if (typeof window === "undefined") return "light";
  try {
    const saved = window.localStorage.getItem(THEME_KEY);
    if (saved === "light" || saved === "dark") return saved;
    return window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";
  } catch {
    return "light";
  }
}
