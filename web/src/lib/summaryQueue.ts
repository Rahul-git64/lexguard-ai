"use client";

import * as React from "react";
import { analyzeDocument } from "./api/client";
import type { AnalyzeRequest } from "./api/types";
import { loadReport, saveReport } from "./storage";

const SUMMARY_STATUS_PREFIX = "lexguard:summary_status:";
const inFlight = new Set<string>();

function setSummaryStatus(
  reportId: string,
  status: "loading" | "done" | "failed"
): void {
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.setItem(`${SUMMARY_STATUS_PREFIX}${reportId}`, status);
    window.dispatchEvent(new Event("lexguard-storage"));
  } catch {
    // Ignore storage errors
  }
}

/**
 * Fires step 2 of the two-step analyze flow (`include_summary: true`) in the
 * background. Does not abort on route navigation: when the summary arrives,
 * it merges into the stored Report in sessionStorage so it is ready even if
 * the user navigated away and returns later.
 */
export function startBackgroundSummary(
  reportId: string,
  baseRequest: AnalyzeRequest
): void {
  if (typeof window === "undefined") return;
  if (inFlight.has(reportId)) return;

  inFlight.add(reportId);
  setSummaryStatus(reportId, "loading");

  analyzeDocument({ ...baseRequest, include_summary: true })
    .then((fullReport) => {
      const existing = loadReport(reportId);
      if (existing) {
        saveReport({
          ...existing,
          summary: fullReport.summary ?? { status: "failed" },
        });
      }
      setSummaryStatus(
        reportId,
        fullReport.summary?.status === "ready" ? "done" : "failed"
      );
    })
    .catch(() => {
      const existing = loadReport(reportId);
      if (existing) {
        saveReport({
          ...existing,
          summary: { status: "failed" },
        });
      }
      setSummaryStatus(reportId, "failed");
    })
    .finally(() => {
      inFlight.delete(reportId);
    });
}

function subscribeStorage(callback: () => void): () => void {
  if (typeof window === "undefined") return () => {};
  window.addEventListener("storage", callback);
  window.addEventListener("lexguard-storage", callback);
  return () => {
    window.removeEventListener("storage", callback);
    window.removeEventListener("lexguard-storage", callback);
  };
}

export function useSummaryPending(reportId: string): boolean {
  const status = React.useSyncExternalStore(
    subscribeStorage,
    () => {
      try {
        return window.sessionStorage.getItem(
          `${SUMMARY_STATUS_PREFIX}${reportId}`
        );
      } catch {
        return null;
      }
    },
    () => null
  );
  return status === "loading";
}
