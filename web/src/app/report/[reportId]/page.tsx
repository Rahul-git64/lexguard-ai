"use client";

import * as React from "react";
import Link from "next/link";
import { useParams, useSearchParams } from "next/navigation";
import {
  BookOpen,
  FileText,
  HelpCircle,
  Loader2,
  MessageSquare,
  Scale,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/input";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { BandBadge } from "@/components/layout/SeverityBadge";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { ReportNotFoundState } from "@/components/layout/ReportNotFoundState";
import { ScoreDial } from "@/components/report/ScoreDial";
import { FindingCard } from "@/components/report/FindingCard";
import { DocumentViewer } from "@/components/report/DocumentViewer";
import { useSummaryPending } from "@/lib/summaryQueue";
import { useSessionReport } from "@/lib/useReportSession";

export default function ReportPage() {
  const params = useParams<{ reportId: string }>();
  const searchParams = useSearchParams();
  const reportId = params?.reportId ?? "";
  const initialTab =
    searchParams.get("tab") === "document" ? "document" : "findings";
  const focusClause = searchParams.get("clause");

  const report = useSessionReport(reportId);
  const summaryPending = useSummaryPending(reportId);
  const [activeTab, setActiveTab] = React.useState<"findings" | "document">(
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
      <div className="space-y-6">
        <Skeleton className="h-40 w-full rounded-xl" />
        <Skeleton className="h-28 w-full rounded-xl" />
        <Skeleton className="h-48 w-full rounded-xl" />
      </div>
    );
  }

  if (report === null) {
    return <ReportNotFoundState />;
  }

  const clauses = report.document?.clauses ?? [];

  return (
    <div className="space-y-8">
      <Card>
        <CardContent className="p-6">
          <div className="flex flex-col gap-6 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex flex-col gap-5 sm:flex-row sm:items-center">
              <ScoreDial score={report.score} band={report.band} />
              <div className="space-y-2">
                <div className="flex flex-wrap items-center gap-2">
                  <BandBadge band={report.band} label={report.band_label} />
                  {report.meta?.stub && <SampleDataBadge />}
                </div>
                <h1 className="font-heading text-2xl font-bold text-ink">
                  {report.document?.title || "Contract Risk Report"}
                </h1>
                <p className="text-xs text-ink-muted">
                  {report.findings.length} flagged clause
                  {report.findings.length === 1 ? "" : "s"} ·{" "}
                  {clauses.length} total clauses
                  {report.meta?.pages ? ` · ${report.meta.pages} pages` : ""}
                </p>
              </div>
            </div>

            <div className="flex flex-wrap gap-2.5 sm:flex-col sm:items-end">
              <Button asChild>
                <Link href={`/report/${report.report_id}/chat`}>
                  <MessageSquare className="h-4 w-4" aria-hidden="true" />
                  Ask about this document
                </Link>
              </Button>
              <Button variant="outline" asChild>
                <Link href={`/report/${report.report_id}/cases`}>
                  <Scale className="h-4 w-4" aria-hidden="true" />
                  Similar real cases
                </Link>
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="font-heading text-lg">
            Plain-English Summary
          </CardTitle>
        </CardHeader>
        <CardContent>
          {summaryPending ? (
            <div
              className="flex items-center gap-3 rounded-lg bg-surface-muted p-4 text-sm text-ink-muted"
              aria-live="polite"
            >
              <Loader2 className="h-4 w-4 animate-spin text-accent" aria-hidden="true" />
              <span>
                Writing a plain-English summary… You can read the flagged
                clauses below meanwhile.
              </span>
            </div>
          ) : report.summary?.status === "ready" && report.summary.text ? (
            <p className="max-w-prose text-sm sm:text-base text-ink leading-relaxed">
              {report.summary.text}
            </p>
          ) : report.summary?.status === "skipped" ? (
            <p className="text-sm text-ink-muted">
              Summary unavailable — skipped for this scan. All detected clause
              findings and guidance are ready below.
            </p>
          ) : (
            <p className="text-sm text-[var(--risk-medium-ink)]">
              Summary unavailable — the rest of the report and clause-level
              findings work normally below.
            </p>
          )}
        </CardContent>
      </Card>

      <Tabs
        value={activeTab}
        onValueChange={(v) => setActiveTab(v as "findings" | "document")}
      >
        <TabsList aria-label="Report sections">
          <TabsTrigger value="findings">
            <BookOpen className="h-4 w-4" aria-hidden="true" />
            Findings ({report.findings.length})
          </TabsTrigger>
          <TabsTrigger value="document">
            <FileText className="h-4 w-4" aria-hidden="true" />
            Document ({clauses.length})
          </TabsTrigger>
        </TabsList>

        <TabsContent value="findings" className="space-y-4">
          {report.findings.length === 0 ? (
            <Card>
              <CardContent className="p-6 text-sm text-ink-muted">
                No predatory clauses were flagged in this document. You can
                still ask follow-up questions in Chat or inspect the full
                document tab.
              </CardContent>
            </Card>
          ) : (
            report.findings.map((finding) => (
              <FindingCard
                key={finding.finding_id}
                reportId={report.report_id}
                finding={finding}
              />
            ))
          )}
        </TabsContent>

        <TabsContent value="document">
          <DocumentViewer
            reportId={report.report_id}
            clauses={clauses}
            findings={report.findings}
            highlightClauseId={focusClause}
          />
        </TabsContent>
      </Tabs>

      {report.questions.length > 0 && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 font-heading text-lg">
              <HelpCircle className="h-5 w-5 text-accent" aria-hidden="true" />
              Questions to ask before you agree
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2.5">
              {report.questions.map((q) => (
                <li key={q}>
                  <Link
                    href={`/report/${report.report_id}/chat?q=${encodeURIComponent(q)}`}
                    className="flex items-center justify-between gap-3 rounded-lg border border-border bg-surface-muted/50 px-4 py-3 text-sm text-ink hover:border-accent/60 hover:bg-accent-soft/40 transition-colors"
                  >
                    <span>{q}</span>
                    <span className="shrink-0 text-xs font-semibold text-accent">
                      Ask in chat →
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
