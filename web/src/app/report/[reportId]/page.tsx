"use client";

import * as React from "react";
import Link from "next/link";
import { useParams, useSearchParams } from "next/navigation";
import { Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/input";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ReportNotFoundState } from "@/components/layout/ReportNotFoundState";
import { ScoreStamp } from "@/components/report/ScoreStamp";
import { MarkedDocumentSheet } from "@/components/report/MarkedDocumentSheet";
import { FindingCard } from "@/components/report/FindingCard";
import { useSummaryPending } from "@/lib/summaryQueue";
import { useFirstView } from "@/lib/useFirstView";
import { useSessionReport } from "@/lib/useReportSession";
import { cn } from "@/lib/utils";
import type { Finding } from "@/lib/api/types";

function circleStyle(finding: Finding): {
  circle: string;
  link: string;
} {
  if (finding.mitigated) {
    return {
      circle: "border-[var(--green-ink)] text-[var(--green-ink)]",
      link: "text-[var(--green-ink)]",
    };
  }
  if (finding.severity === "low") {
    return {
      circle: "border-[var(--ink-faint)] text-[var(--ink-faint)]",
      link: "text-[var(--ink-faint)]",
    };
  }
  if (finding.severity === "medium") {
    return {
      circle: "border-[var(--amber-ink)] text-[var(--amber-ink)]",
      link: "text-[var(--amber-ink)]",
    };
  }
  return {
    circle: "border-[var(--pen)] text-[var(--pen)]",
    link: "text-[var(--pen)]",
  };
}

export default function ReportPage() {
  const params = useParams<{ reportId: string }>();
  const searchParams = useSearchParams();
  const reportId = params?.reportId ?? "";
  const initialTab =
    searchParams.get("tab") === "findings" ? "findings" : "document";
  const focusClause = searchParams.get("clause");

  const report = useSessionReport(reportId);
  const summaryPending = useSummaryPending(reportId);
  const firstView = useFirstView(`report:${reportId}`);
  const [activeTab, setActiveTab] = React.useState<"document" | "findings">(
    initialTab
  );

  React.useEffect(() => {
    if (focusClause && activeTab === "document") {
      const el = document.getElementById(`clause-${focusClause}`);
      el?.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }, [focusClause, activeTab, report]);

  if (report === undefined) {
    return (
      <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_360px]">
        <Skeleton className="h-[520px] w-full" />
        <div className="space-y-4">
          <Skeleton className="h-44 w-full" />
          <Skeleton className="h-36 w-full" />
          <Skeleton className="h-48 w-full" />
        </div>
      </div>
    );
  }

  if (report === null) {
    return <ReportNotFoundState />;
  }

  const clauses = report.document?.clauses ?? [];
  const firstQuestion = report.questions[0];

  return (
    <div className="space-y-6">
      {/* Top Action Row matching E_report.html */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <span className="label-caps block">MARKED REPORT</span>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Button variant="strong" asChild>
            <Link href={`/report/${report.report_id}/chat`}>
              Ask about this document
            </Link>
          </Button>
          <Button variant="outline" asChild>
            <Link href={`/report/${report.report_id}/cases`}>
              Similar cases
            </Link>
          </Button>
        </div>
      </div>

      {/* E_report two-column split: on mobile (< md), score/summary appear first; on desktop, marked sheet left + sidebar right */}
      <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_360px] lg:items-start">
        {/* Left: Floating paper sheet */}
        <div className="order-2 md:order-1 paper-sheet border border-[var(--rule)] p-5 sm:p-10">
          <div className="mb-5 flex flex-wrap items-baseline justify-between gap-2">
            <h1 className="font-serif text-lg sm:text-xl font-bold text-[var(--ink)]">
              {report.document?.title || "Contract Risk Report"}
            </h1>
            <span className="text-xs text-[var(--ink-faint)]">
              {clauses.length} {clauses.length === 1 ? "clause" : "clauses"}
              {report.meta?.pages
                ? ` · ${report.meta.pages} ${report.meta.pages === 1 ? "page" : "pages"}`
                : ""}
            </span>
          </div>

          <Tabs
            value={activeTab}
            onValueChange={(v) => setActiveTab(v as "document" | "findings")}
          >
            <TabsList aria-label="Document views">
              <TabsTrigger value="document">Marked-up document</TabsTrigger>
              <TabsTrigger value="findings">
                Findings list ({report.findings.length})
              </TabsTrigger>
            </TabsList>

            <TabsContent value="document" className="pt-6">
              <MarkedDocumentSheet
                reportId={report.report_id}
                clauses={clauses}
                findings={report.findings}
                highlightClauseId={focusClause}
                animate={firstView}
              />
            </TabsContent>

            <TabsContent value="findings" className="pt-6 space-y-4">
              {report.findings.length === 0 ? (
                <p className="text-sm text-[var(--ink-muted)]">
                  No predatory clauses were flagged in this document. You can
                  still ask follow-up questions in Chat or inspect the full
                  marked-up document tab.
                </p>
              ) : (
                report.findings.map((finding, idx) => (
                  <FindingCard
                    key={finding.finding_id}
                    reportId={report.report_id}
                    finding={finding}
                    markNumber={idx + 1}
                  />
                ))
              )}
            </TabsContent>
          </Tabs>
        </div>

        {/* Right: Stamp + Plain English memo + What we marked + Margin question */}
        <aside className="order-1 md:order-2 space-y-6">
          <ScoreStamp
            score={report.score}
            band={report.band}
            bandLabel={report.band_label}
            summaryLine={`${report.findings.length} marked ${report.findings.length === 1 ? "clause" : "clauses"} · ${clauses.length} total ${clauses.length === 1 ? "clause" : "clauses"}`}
            isStub={Boolean(report.meta?.stub)}
            animate={firstView}
          />

          {/* In plain English memo note */}
          <div className="rounded-[2px] border border-[var(--rule)] border-t-[20px] border-t-[var(--paper-tab)] bg-[var(--paper-warm)] p-5 shadow-[var(--sheet-shadow)] lg:-rotate-[0.6deg]">
            <span className="label-caps block">IN PLAIN ENGLISH</span>
            {summaryPending ? (
              <div
                className="mt-2.5 flex items-center gap-2.5 text-sm text-[var(--ink-muted)]"
                aria-live="polite"
              >
                <Loader2
                  className="h-4 w-4 animate-spin text-[var(--pen)]"
                  aria-hidden="true"
                />
                <span>Writing a plain-English summary…</span>
              </div>
            ) : report.summary?.status === "ready" && report.summary.text ? (
              <p className="mt-2 font-serif text-[14px] leading-[1.75] text-[var(--ink-muted)]">
                {report.summary.text}
              </p>
            ) : (
              <p className="mt-2 text-sm text-[var(--ink-muted)]">
                Summary unavailable — the rest of the report and clause-level
                findings work normally.
              </p>
            )}
          </div>

          {/* What we marked */}
          <div className="space-y-2.5">
            <span className="label-caps block">WHAT WE MARKED</span>
            {report.findings.length === 0 ? (
              <Card>
                <CardContent className="p-4 text-sm text-[var(--ink-muted)]">
                  No risky clauses flagged.
                </CardContent>
              </Card>
            ) : (
              <div className="space-y-2.5">
                {report.findings.map((f, idx) => {
                  const st = circleStyle(f);
                  return (
                    <Link
                      key={f.finding_id}
                      href={`/report/${report.report_id}/finding/${f.finding_id}`}
                      className="paper-card flex items-center gap-3 border border-[var(--rule)] px-4 py-3.5 text-[var(--ink)] hover:border-[var(--ink)] transition-colors"
                    >
                      <span
                        className={cn(
                          "flex h-6 w-6 shrink-0 items-center justify-center rounded-full border-2 text-xs font-bold",
                          st.circle
                        )}
                      >
                        {idx + 1}
                      </span>
                      <span className="flex-1 text-sm font-medium leading-snug">
                        {f.title}
                      </span>
                      <span className={cn("shrink-0 text-xs font-medium", st.link)}>
                        Law &amp; action →
                      </span>
                    </Link>
                  );
                })}
              </div>
            )}
          </div>

          {/* Data-driven Caveat margin note (only if report.questions[0] exists) */}
          {firstQuestion && (
            <Link
              href={`/report/${report.report_id}/chat?q=${encodeURIComponent(firstQuestion)}`}
              aria-hidden="true"
              tabIndex={-1}
              className="font-hand block text-[22px] leading-[1.2] text-[var(--pen)] -rotate-2 hover:opacity-80"
            >
              Before you agree, ask: &ldquo;{firstQuestion}&rdquo;
            </Link>
          )}

          {/* Accessible normal-text list of Questions to ask */}
          {report.questions.length > 0 && (
            <Card>
              <CardContent className="p-5 space-y-2.5">
                <span className="label-caps block">QUESTIONS TO ASK</span>
                <ul className="space-y-2">
                  {report.questions.map((q) => (
                    <li key={q}>
                      <Link
                        href={`/report/${report.report_id}/chat?q=${encodeURIComponent(q)}`}
                        className="block border-b border-dashed border-[var(--rule)] pb-2 text-sm text-[var(--ink)] hover:text-[var(--pen)] last:border-b-0 last:pb-0"
                      >
                        {q}{" "}
                        <span className="text-xs font-medium text-[var(--pen)] underline underline-offset-4">
                          Ask →
                        </span>
                      </Link>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          )}
        </aside>
      </div>
    </div>
  );
}
