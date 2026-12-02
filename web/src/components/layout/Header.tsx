"use client";

import * as React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Moon, Sun } from "lucide-react";
import { useTheme } from "./ThemeProvider";
import { useLastReportId } from "@/lib/useReportSession";

export function Header() {
  const pathname = usePathname();
  const { theme, toggleTheme } = useTheme();
  const lastReportId = useLastReportId();

  const reportMatch = pathname.match(/^\/report\/([^/]+)/);
  const currentReportId = reportMatch ? reportMatch[1] : null;
  const isSubRoute =
    Boolean(currentReportId) && pathname !== `/report/${currentReportId}`;

  return (
    <header className="sticky top-0 z-40 border-b border-[var(--rule)] bg-[var(--desk)]/95 backdrop-blur-sm">
      <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3.5 sm:px-6 lg:px-10">
        <div className="flex min-w-0 items-center gap-3 text-sm">
          <Link
            href="/"
            className="shrink-0 font-serif text-xl font-bold tracking-tight text-[var(--ink)] hover:opacity-80"
          >
            LexGuard <i className="font-normal">AI</i>
          </Link>

          {currentReportId && (
            <nav
              aria-label="Breadcrumb"
              className="hidden items-center gap-2.5 text-sm text-[var(--ink-muted)] sm:flex"
            >
              <span className="text-[var(--ink-faint)]">/</span>
              {isSubRoute ? (
                <Link
                  href={`/report/${currentReportId}`}
                  className="text-[var(--ink)] hover:text-[var(--pen)] hover:underline underline-offset-4"
                >
                  Report
                </Link>
              ) : (
                <span className="font-medium text-[var(--ink)]">Report</span>
              )}
              {pathname.includes("/finding/") && (
                <>
                  <span className="text-[var(--ink-faint)]">/</span>
                  <span className="text-[var(--ink)]">Finding</span>
                </>
              )}
              {pathname.endsWith("/cases") && (
                <>
                  <span className="text-[var(--ink-faint)]">/</span>
                  <span className="text-[var(--ink)]">Similar cases</span>
                </>
              )}
              {pathname.endsWith("/chat") && (
                <>
                  <span className="text-[var(--ink-faint)]">/</span>
                  <span className="text-[var(--ink)]">Ask about document</span>
                </>
              )}
              {pathname.endsWith("/draft") && (
                <>
                  <span className="text-[var(--ink-faint)]">/</span>
                  <span className="text-[var(--ink)]">Draft</span>
                </>
              )}
            </nav>
          )}
        </div>

        <nav
          aria-label="Primary navigation"
          className="flex items-center gap-3 sm:gap-5 text-sm"
        >
          {!currentReportId && lastReportId && (
            <Link
              href={`/report/${lastReportId}`}
              className="hidden text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)] sm:inline-flex"
            >
              Last report
            </Link>
          )}
          <Link
            href="/#how-it-works"
            className="hidden text-[var(--ink)] hover:text-[var(--pen)] sm:inline-flex"
          >
            How it works
          </Link>
          <Link
            href="/about"
            className="text-[var(--ink)] hover:text-[var(--pen)]"
          >
            About
          </Link>
          <button
            type="button"
            onClick={toggleTheme}
            aria-label={
              theme === "dark"
                ? "Switch to Paper (light) theme"
                : "Switch to Night desk (dark) theme"
            }
            title={theme === "dark" ? "Paper theme" : "Night desk theme"}
            className="inline-flex h-9 items-center gap-1.5 rounded-[2px] border border-[var(--rule)] bg-[var(--paper)] px-2.5 text-xs font-medium text-[var(--ink)] hover:border-[var(--ink)] cursor-pointer"
          >
            {theme === "dark" ? (
              <>
                <Sun className="h-3.5 w-3.5" aria-hidden="true" />
                <span className="hidden md:inline">Paper</span>
              </>
            ) : (
              <>
                <Moon className="h-3.5 w-3.5" aria-hidden="true" />
                <span className="hidden md:inline">Night desk</span>
              </>
            )}
          </button>
        </nav>
      </div>

      {isSubRoute && currentReportId && (
        <div className="border-t border-[var(--rule)] bg-[var(--paper-muted)] px-4 py-1.5 sm:hidden">
          <Link
            href={`/report/${currentReportId}`}
            className="inline-flex items-center gap-1 text-xs font-medium text-[var(--pen)] underline underline-offset-2"
          >
            ← Back to Report
          </Link>
        </div>
      )}
    </header>
  );
}
