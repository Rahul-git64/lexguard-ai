"use client";

import * as React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { ChevronRight, Moon, Scale, Sun } from "lucide-react";
import { useTheme } from "./ThemeProvider";
import { useLastReportId } from "@/lib/useReportSession";

export function Header() {
  const pathname = usePathname();
  const { theme, toggleTheme } = useTheme();
  const lastReportId = useLastReportId();

  const reportMatch = pathname.match(/^\/report\/([^/]+)/);
  const currentReportId = reportMatch ? reportMatch[1] : null;
  const isSubRoute =
    Boolean(currentReportId) &&
    pathname !== `/report/${currentReportId}`;

  return (
    <header className="sticky top-0 z-40 border-b border-border bg-surface/95 backdrop-blur-sm">
      <div className="mx-auto flex max-w-5xl items-center justify-between gap-4 px-4 py-3 sm:px-6">
        <div className="flex min-w-0 items-center gap-2.5">
          <Link
            href="/"
            className="flex shrink-0 items-center gap-2 text-ink hover:opacity-85"
          >
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-accent text-accent-fg">
              <Scale className="h-4 w-4" aria-hidden="true" />
            </span>
            <span className="font-heading text-lg font-bold tracking-tight">
              LexGuard AI
            </span>
          </Link>

          {currentReportId && (
            <nav
              aria-label="Breadcrumb"
              className="hidden items-center gap-1.5 text-sm text-ink-muted sm:flex"
            >
              <ChevronRight className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
              {isSubRoute ? (
                <Link
                  href={`/report/${currentReportId}`}
                  className="truncate font-medium text-accent hover:underline"
                >
                  Report
                </Link>
              ) : (
                <span className="font-medium text-ink">Report</span>
              )}
              {pathname.includes("/finding/") && (
                <>
                  <ChevronRight className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                  <span className="text-ink">Finding</span>
                </>
              )}
              {pathname.endsWith("/cases") && (
                <>
                  <ChevronRight className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                  <span className="text-ink">Similar cases</span>
                </>
              )}
              {pathname.endsWith("/chat") && (
                <>
                  <ChevronRight className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                  <span className="text-ink">Ask about document</span>
                </>
              )}
              {pathname.endsWith("/draft") && (
                <>
                  <ChevronRight className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                  <span className="text-ink">Draft</span>
                </>
              )}
            </nav>
          )}
        </div>

        <div className="flex items-center gap-2 sm:gap-3">
          {!currentReportId && lastReportId && (
            <Link
              href={`/report/${lastReportId}`}
              className="hidden rounded-md px-2.5 py-1.5 text-sm font-medium text-accent hover:bg-accent-soft sm:inline-flex"
            >
              Last report
            </Link>
          )}
          <Link
            href="/about"
            className="rounded-md px-2.5 py-1.5 text-sm font-medium text-ink-muted hover:bg-surface-muted hover:text-ink"
          >
            About
          </Link>
          <button
            type="button"
            onClick={toggleTheme}
            aria-label={
              theme === "dark" ? "Switch to light mode" : "Switch to dark mode"
            }
            className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-border bg-surface text-ink hover:bg-surface-muted cursor-pointer"
          >
            {theme === "dark" ? (
              <Sun className="h-4 w-4" aria-hidden="true" />
            ) : (
              <Moon className="h-4 w-4" aria-hidden="true" />
            )}
          </button>
        </div>
      </div>
      {isSubRoute && currentReportId && (
        <div className="border-t border-border bg-surface-muted/60 px-4 py-1.5 sm:hidden">
          <Link
            href={`/report/${currentReportId}`}
            className="inline-flex items-center gap-1 text-xs font-medium text-accent"
          >
            ← Back to Report
          </Link>
        </div>
      )}
    </header>
  );
}
