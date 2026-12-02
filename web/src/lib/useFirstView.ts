"use client";

import * as React from "react";

const SEEN_PREFIX = "lexguard:seen:";

/**
 * Returns true only on the first view of `viewKey` within this browser session,
 * then marks it seen so subsequent re-renders or revisits stay calm and static.
 */
export function useFirstView(viewKey: string): boolean {
  const [shouldAnimate] = React.useState<boolean>(() => {
    if (typeof window === "undefined") return false;
    try {
      return window.sessionStorage.getItem(`${SEEN_PREFIX}${viewKey}`) !== "1";
    } catch {
      return false;
    }
  });

  React.useEffect(() => {
    if (typeof window === "undefined") return;
    try {
      window.sessionStorage.setItem(`${SEEN_PREFIX}${viewKey}`, "1");
    } catch {
      // Ignore storage errors
    }
  }, [viewKey]);

  return shouldAnimate;
}
