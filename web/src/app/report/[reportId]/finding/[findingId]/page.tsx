"use client";

import * as React from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowRight,
  FilePenLine,
  Lightbulb,
  MessageSquare,
  Scale,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Skeleton } from "@/components/ui/input";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { SeverityBadge } from "@/components/layout/SeverityBadge";
import { ReportNotFoundState } from "@/components/layout/ReportNotFoundState";
import { LawRefCard } from "@/components/finding/LawRefCard";
import { ActionCard } from "@/components/finding/ActionCard";
import { IfSignedSection } from "@/components/finding/IfSignedSection";
import { getFindingGuidance, searchCases } from "@/lib/api/client";
import type {
  CaseSummary,
  Finding,
  Guidance,
  ReportClause,
} from "@/lib/api/types";
import { useSessionReport } from "@/lib/useReportSession";
import { formatDate } from "@/lib/utils";

const SECTION_LINKS = [
  { id: "section-clause", label: "Clause" },
  { id: "section-laws", label: "Laws" },
  { id: "section-actions", label: "What you can do" },
  { id: "section-if-signed", label: "If you signed" },
  { id: "section-tips", label: "Tips" },
  { id: "section-cases", label: "Cases" },
] as const;

export default function FindingDetailPage() {
  const params = useParams<{ reportId: string; findingId: string }>();
  const reportId = params?.reportId ?? "";
  const findingId = params?.findingId ?? "";

  const report = useSessionReport(reportId);
  const [signed, setSigned] = React.useState<
    "not_yet" | "already_signed" | "unsure"
  >("already_signed");
  const [claimValueInput, setClaimValueInput] = React.useState<string>("");
  const [guidanceState, setGuidanceState] = React.useState<{
    key: string;
    data: Guidance;
  } | null>(null);
  const [casesState, setCasesState] = React.useState<{
    key: string;
    results: CaseSummary[];
    stub: boolean;
  } | null>(null);

  const finding: Finding | undefined = React.useMemo(
    () => report?.findings.find((f) => f.finding_id === findingId),
    [report, findingId]
  );

  const parsedClaim = Number(claimValueInput);
  const claimValueInr =
    claimValueInput.trim() !== "" && !Number.isNaN(parsedClaim) && parsedClaim > 0
      ? parsedClaim
      : undefined;
  const guidanceKey = finding
    ? `${finding.finding_id}:${signed}:${claimValueInr ?? ""}`
    : null;

  React.useEffect(() => {
    if (!finding || !guidanceKey) return;
    let active = true;

    getFindingGuidance({
      finding,
      signed,
      claim_value_inr: claimValueInr,
    }).then((res) => {
      if (active) setGuidanceState({ key: guidanceKey, data: res });
    });

    return () => {
      active = false;
    };
  }, [finding, guidanceKey, signed, claimValueInr]);

  const casesKey = finding ? finding.finding_id : null;

  React.useEffect(() => {
    if (!finding || !casesKey) return;
    let active = true;
    searchCases({ finding, top_k: 3 }).then((res) => {
      if (active) {
        setCasesState({
          key: casesKey,
          results: res.results,
          stub: Boolean(res.stub),
        });
      }
    });

    return () => {
      active = false;
    };
  }, [finding, casesKey]);

  const guidance =
    guidanceKey && guidanceState?.key === guidanceKey
      ? guidanceState.data
      : null;
  const guidanceLoading = Boolean(guidanceKey && !guidance);
  const cases =
    casesKey && casesState?.key === casesKey ? casesState.results : [];
  const casesStub =
    casesKey && casesState?.key === casesKey ? casesState.stub : false;
  const casesLoading = Boolean(casesKey && casesState?.key !== casesKey);

  if (report === undefined) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-36 w-full rounded-xl" />
        <Skeleton className="h-48 w-full rounded-xl" />
      </div>
    );
  }

  if (report === null) {
    return <ReportNotFoundState />;
  }

  if (!finding) {
    return (
      <ReportNotFoundState title="We couldn't find that clause finding in this report" />
    );
  }

  const clauses: ReportClause[] = report.document?.clauses ?? [];
  const clauseIdx = clauses.findIndex((c) => c.clause_id === finding.clause_id);
  const contextClauses = clauses.slice(
    Math.max(0, clauseIdx - 1),
    clauseIdx >= 0 ? clauseIdx + 2 : 0
  );

  return (
    <div className="space-y-8">
      <div className="space-y-4">
        <div className="flex flex-wrap items-center gap-2">
          <SeverityBadge severity={finding.severity} />
          <Badge variant="secondary" className="font-mono text-xs">
            {finding.clause_type}
          </Badge>
          {guidance?.stub && <SampleDataBadge />}
        </div>

        <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <h1 className="font-heading text-2xl font-bold text-ink sm:text-3xl max-w-2xl">
            {finding.title}
          </h1>
          <div className="flex flex-wrap gap-2.5 shrink-0">
            <Button asChild>
              <Link
                href={`/report/${report.report_id}/draft?finding=${finding.finding_id}`}
              >
                <FilePenLine className="h-4 w-4" aria-hidden="true" />
                Draft complaint / notice / email
              </Link>
            </Button>
            <Button variant="outline" asChild>
              <Link
                href={`/report/${report.report_id}/chat?finding=${finding.finding_id}`}
              >
                <MessageSquare className="h-4 w-4" aria-hidden="true" />
                Ask about this clause
              </Link>
            </Button>
          </div>
        </div>
      </div>

      {/* In-page section navigation: sticky on desktop, compact horizontal strip on mobile */}
      <nav
        aria-label="Finding sections"
        className="sticky top-[57px] z-30 -mx-4 border-y border-border bg-bg/95 px-4 py-2 backdrop-blur-sm sm:mx-0 sm:rounded-xl sm:border sm:bg-surface/95 sm:px-3"
      >
        <ul className="flex items-center gap-1 overflow-x-auto text-xs sm:text-sm">
          {SECTION_LINKS.map((item) => (
            <li key={item.id} className="shrink-0">
              <a
                href={`#${item.id}`}
                className="inline-flex items-center rounded-md px-2.5 py-1.5 font-medium text-ink-muted hover:bg-surface-muted hover:text-accent transition-colors"
              >
                {item.label}
              </a>
            </li>
          ))}
        </ul>
      </nav>

      {/* Quote in context + Why + SHAP reasons */}
      <Card id="section-clause" className="scroll-mt-28">
        <CardHeader className="pb-3">
          <CardTitle className="font-heading text-lg">
            Clause in Context &amp; Why It Matters
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          {contextClauses.length > 0 ? (
            <div className="space-y-2 rounded-xl border border-border bg-surface-muted/50 p-4">
              {contextClauses.map((c) => {
                const isTarget = c.clause_id === finding.clause_id;
                return (
                  <p
                    key={c.clause_id}
                    className={`rounded-md px-3 py-2 font-mono text-xs leading-relaxed ${
                      isTarget
                        ? "border-l-4 border-[var(--risk-high-ink)] bg-surface text-ink font-medium shadow-2xs"
                        : "text-ink-muted"
                    }`}
                  >
                    <span className="mr-2 font-semibold">[{c.clause_id}]</span>
                    {c.text}
                  </p>
                );
              })}
            </div>
          ) : (
            <blockquote className="rounded-lg border-l-4 border-accent bg-surface-muted/60 p-4 font-mono text-xs text-ink leading-relaxed">
              &ldquo;{finding.quote}&rdquo;
            </blockquote>
          )}

          <p className="max-w-prose text-sm sm:text-base text-ink leading-relaxed">
            {finding.why}
          </p>

          {finding.reasons && finding.reasons.length > 0 && (
            <div className="pt-2 border-t border-border/70">
              <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-ink-muted">
                Signals that triggered this flag
              </p>
              <div className="flex flex-wrap gap-2">
                {finding.reasons.map((r, i) => (
                  <Badge key={i} variant="outline" className="font-mono text-xs">
                    {r.feature}
                    {r.contribution !== undefined
                      ? ` (+${r.contribution.toFixed(2)})`
                      : ""}
                  </Badge>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Laws involved */}
      <section
        id="section-laws"
        aria-labelledby="laws-heading"
        className="space-y-4 scroll-mt-28"
      >
        <div className="flex items-center justify-between gap-2">
          <h2
            id="laws-heading"
            className="font-heading text-xl font-semibold text-ink"
          >
            Indian Laws Involved
          </h2>
          {guidance?.stub && <SampleDataBadge />}
        </div>

        {guidanceLoading ? (
          <div className="space-y-3">
            <Skeleton className="h-28 w-full rounded-xl" />
            <Skeleton className="h-28 w-full rounded-xl" />
          </div>
        ) : (
          <div className="grid gap-3">
            {(guidance?.laws ?? []).map((law) => (
              <LawRefCard key={law.statute_id} law={law} />
            ))}
          </div>
        )}
      </section>

      {/* What you can do */}
      <section
        id="section-actions"
        aria-labelledby="actions-heading"
        className="space-y-4 scroll-mt-28"
      >
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h2
              id="actions-heading"
              className="font-heading text-xl font-semibold text-ink"
            >
              What You Can Do &amp; Where to File
            </h2>
            <p className="text-sm text-ink-muted">
              Optional: enter your disputed amount to match the right Consumer
              Commission tier.
            </p>
          </div>
          <div className="w-full sm:w-56">
            <label
              htmlFor="claim-value-inr"
              className="mb-1 block text-xs font-medium text-ink-muted"
            >
              Claim value (INR, optional)
            </label>
            <Input
              id="claim-value-inr"
              type="number"
              min={0}
              placeholder="e.g. 15000"
              value={claimValueInput}
              onChange={(e) => setClaimValueInput(e.target.value)}
            />
          </div>
        </div>

        {guidanceLoading ? (
          <Skeleton className="h-48 w-full rounded-xl" />
        ) : (
          <div className="space-y-4">
            {(guidance?.possible_actions ?? []).map((act) => (
              <ActionCard key={`${act.forum_id}-${act.action}`} action={act} />
            ))}
          </div>
        )}
      </section>

      {/* Have you already signed? */}
      <div id="section-if-signed" className="scroll-mt-28">
        <IfSignedSection
          signed={signed}
          onSignedChange={setSigned}
          ifSigned={guidance?.if_signed}
          loading={guidanceLoading}
        />
      </div>

      {/* Negotiation tips */}
      {guidance?.negotiation_tips && guidance.negotiation_tips.length > 0 && (
        <Card id="section-tips" className="scroll-mt-28">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 font-heading text-lg">
              <Lightbulb className="h-5 w-5 text-accent" aria-hidden="true" />
              Negotiation &amp; Opt-Out Tips
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2 text-sm text-ink">
              {guidance.negotiation_tips.map((tip, i) => (
                <li key={i} className="flex items-start gap-2.5 leading-relaxed">
                  <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />
                  <span>{tip}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      )}

      {/* 3 Related Cases Preview */}
      <section
        id="section-cases"
        aria-labelledby="related-cases-heading"
        className="space-y-4 scroll-mt-28"
      >
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <h2
              id="related-cases-heading"
              className="font-heading text-xl font-semibold text-ink"
            >
              Related Cases &amp; Regulator Orders
            </h2>
            {casesStub && <SampleDataBadge />}
          </div>
          <Link
            href={`/report/${report.report_id}/cases?finding=${finding.finding_id}`}
            className="inline-flex items-center gap-1 text-sm font-semibold text-accent hover:underline"
          >
            See all similar cases
            <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        </div>

        {casesLoading ? (
          <div className="grid gap-4 md:grid-cols-3">
            <Skeleton className="h-40 rounded-xl" />
            <Skeleton className="h-40 rounded-xl" />
            <Skeleton className="h-40 rounded-xl" />
          </div>
        ) : cases.length === 0 ? (
          <Card>
            <CardContent className="p-5 text-sm text-ink-muted">
              No close matches in our library for this clause yet.
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-4 md:grid-cols-3">
            {cases.slice(0, 3).map((c) => (
              <Card key={c.case_id} className="flex flex-col justify-between">
                <CardContent className="p-4 space-y-2.5">
                  <div className="flex items-center justify-between gap-2 text-xs text-ink-muted">
                    <span className="inline-flex items-center gap-1 font-medium">
                      <Scale className="h-3.5 w-3.5 text-accent" aria-hidden="true" />
                      {formatDate(c.date)}
                    </span>
                    <span className="font-mono">
                      {Math.round(c.relevance * 100)}% match
                    </span>
                  </div>
                  <h3 className="text-sm font-semibold text-ink leading-snug">
                    <Link
                      href={`/cases/${c.case_id}?fromReport=${report.report_id}`}
                      className="hover:text-accent hover:underline"
                    >
                      {c.title}
                    </Link>
                  </h3>
                  <p className="text-xs text-ink-muted line-clamp-3 leading-relaxed">
                    &ldquo;{c.matched_passage}&rdquo;
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
