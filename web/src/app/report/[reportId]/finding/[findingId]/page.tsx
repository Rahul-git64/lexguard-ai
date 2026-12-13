"use client";

import * as React from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowRight, ExternalLink } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input, Skeleton } from "@/components/ui/input";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { SeverityBadge } from "@/components/layout/SeverityBadge";
import { ReportNotFoundState } from "@/components/layout/ReportNotFoundState";
import { LawRefCard } from "@/components/finding/LawRefCard";
import { ActionCard } from "@/components/finding/ActionCard";
import { CommissionActionCard } from "@/components/finding/CommissionActionCard";
import { IfSignedSection } from "@/components/finding/IfSignedSection";
import {
  CardFootnotes,
  collectCardFootnotes,
  RichRefText,
} from "@/components/finding/RichRefText";
import { getFindingGuidance, searchCases } from "@/lib/api/client";
import type {
  CaseSummary,
  Finding,
  Guidance,
  ReportClause,
} from "@/lib/api/types";
import { useFirstView } from "@/lib/useFirstView";
import { useSessionReport } from "@/lib/useReportSession";
import {
  extractShortCaseHeading,
  formatValidCaseDate,
  parseCaseTitle,
} from "@/lib/utils";
import { UnverifiedCaseStamp } from "@/components/cases/CaseCard";

const SECTION_LINKS = [
  { id: "section-clause", label: "Clause" },
  { id: "section-laws", label: "Laws" },
  { id: "section-actions", label: "What you can do" },
  { id: "section-if-signed", label: "If you signed" },
  { id: "section-tips", label: "Tips" },
  { id: "section-cases", label: "Cases" },
] as const;

function shortenForMarginNote(text: string): string {
  const clean = text.trim();
  if (!clean) return "";
  if (clean.length <= 105) return clean;
  const cut = clean.slice(0, 102);
  const lastSpace = cut.lastIndexOf(" ");
  return `${lastSpace > 40 ? cut.slice(0, lastSpace) : cut}…`;
}

export default function FindingDetailPage() {
  const params = useParams<{ reportId: string; findingId: string }>();
  const reportId = params?.reportId ?? "";
  const findingId = params?.findingId ?? "";

  const report = useSessionReport(reportId);
  const firstView = useFirstView(`finding:${reportId}:${findingId}`);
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
    note?: string;
    stub: boolean;
  } | null>(null);
  const [showContext, setShowContext] = React.useState(false);
  const [showAllGuidelines, setShowAllGuidelines] = React.useState(false);

  const finding: Finding | undefined = React.useMemo(
    () => report?.findings.find((f) => f.finding_id === findingId),
    [report, findingId]
  );

  const parsedClaim = Number(claimValueInput);
  const claimValueInr =
    claimValueInput.trim() !== "" &&
    !Number.isNaN(parsedClaim) &&
    parsedClaim > 0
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
          note: res.note,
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
  const casesNote =
    casesKey && casesState?.key === casesKey ? casesState.note : undefined;
  const casesStub =
    casesKey && casesState?.key === casesKey ? casesState.stub : false;
  const casesLoading = Boolean(casesKey && casesState?.key !== casesKey);

  if (report === undefined) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-36 w-full" />
        <Skeleton className="h-48 w-full" />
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
  const marginNoteText = shortenForMarginNote(finding.why);
  const references = guidance?.references ?? [];
  const laws = guidance?.laws ?? [];
  const relatedGuidelines = guidance?.related_guidelines ?? [];
  const visibleGuidelines = showAllGuidelines
    ? relatedGuidelines
    : relatedGuidelines.slice(0, 2);
  const clauseSteps = guidance?.steps ?? [];
  const clauseStepsRefs = collectCardFootnotes(clauseSteps, references, laws);
  const tipsRefs = collectCardFootnotes(
    guidance?.negotiation_tips ?? [],
    references,
    laws
  );

  const allActions = guidance?.possible_actions ?? [];
  const commissionActions = allActions.filter((a) =>
    a.forum_id.toLowerCase().includes("commission")
  );
  const otherActions = allActions.filter(
    (a) => !a.forum_id.toLowerCase().includes("commission")
  );

  return (
    <div className="grid gap-8 lg:grid-cols-[160px_minmax(0,1fr)] lg:items-start">
      {/* Left "ON THIS PAGE" index (sticky on desktop, horizontal scroller on mobile) */}
      <nav
        aria-label="Finding sections"
        className="sticky top-[57px] z-30 -mx-4 border-y border-[var(--rule)] bg-[var(--desk)]/95 px-4 py-2 backdrop-blur-sm lg:static lg:mx-0 lg:border-0 lg:bg-transparent lg:p-0 lg:sticky lg:top-20"
      >
        <span className="label-caps mb-2 hidden lg:block">ON THIS PAGE</span>
        <ul className="flex items-center gap-3 overflow-x-auto text-sm lg:flex-col lg:items-start lg:gap-2.5">
          {SECTION_LINKS.map((item, idx) => (
            <li key={item.id} className="shrink-0">
              <a
                href={`#${item.id}`}
                className={
                  idx === 0
                    ? "font-semibold text-[var(--pen)] hover:underline underline-offset-4"
                    : "text-[var(--ink-muted)] hover:text-[var(--ink)] hover:underline underline-offset-4"
                }
              >
                {idx === 0 ? `● ${item.label}` : item.label}
              </a>
            </li>
          ))}
        </ul>
      </nav>

      {/* Main Content Column */}
      <div className="space-y-8 min-w-0">
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-2.5">
            <SeverityBadge severity={finding.severity} />
            <Badge variant="outline" className="font-mono text-xs">
              {finding.clause_type}
            </Badge>
            {guidance?.stub === true && <SampleDataBadge />}
          </div>

          <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
            <h1 className="font-serif text-2xl font-bold leading-[1.2] text-[var(--ink)] sm:text-[32px] max-w-2xl">
              {finding.title}
            </h1>
            <div className="flex flex-wrap gap-2.5 shrink-0">
              <Button asChild>
                <Link
                  href={`/report/${report.report_id}/draft?finding=${finding.finding_id}`}
                >
                  Draft a complaint
                </Link>
              </Button>
              <Button variant="outline" asChild>
                <Link
                  href={`/report/${report.report_id}/chat?finding=${finding.finding_id}`}
                >
                  Ask about this
                </Link>
              </Button>
            </div>
          </div>
        </div>

        {/* The clause */}
        <section
          id="section-clause"
          aria-labelledby="clause-heading"
          className="scroll-mt-24 space-y-3"
        >
          <span id="clause-heading" className="label-caps block">
            THE CLAUSE
          </span>
          <div className="paper-sheet border border-[var(--rule)] p-5 sm:p-7 space-y-4">
            <div className="flex flex-col gap-5 lg:flex-row lg:items-start">
              <div className="flex-1 font-serif text-[15px] leading-[1.9] text-[var(--ink-muted)]">
                &ldquo;
                <span className="border-b-[2.5px] border-[var(--pen)] text-[var(--ink)]">
                  {finding.quote}
                </span>
                &rdquo;{" "}
                <span className="font-sans text-xs text-[var(--ink-faint)]">
                  — your document, §{finding.clause_id}
                </span>
              </div>

              {marginNoteText && (
                <div
                  aria-hidden="true"
                  className="font-hand hidden lg:block lg:w-52 shrink-0 text-[21px] leading-[1.15] text-[var(--pen)] -rotate-2"
                >
                  {marginNoteText}
                </div>
              )}
            </div>

            <p className="max-w-prose text-sm leading-relaxed text-[var(--ink)]">
              {finding.why}
            </p>

            {contextClauses.length > 1 && (
              <div>
                <button
                  type="button"
                  onClick={() => setShowContext((v) => !v)}
                  className="text-xs font-medium text-[var(--pen)] underline underline-offset-4 cursor-pointer"
                >
                  {showContext
                    ? "Hide surrounding clauses"
                    : "Show surrounding clauses"}
                </button>

                {showContext && (
                  <div className="mt-3 space-y-2 border-t border-dashed border-[var(--rule)] pt-3 font-serif text-[13.5px] leading-relaxed text-[var(--ink-muted)]">
                    {contextClauses.map((c) => (
                      <p
                        key={c.clause_id}
                        className={
                          c.clause_id === finding.clause_id
                            ? "text-[var(--ink)] font-medium"
                            : ""
                        }
                      >
                        <span className="mr-2 font-sans text-xs text-[var(--ink-faint)]">
                          §{c.clause_id}
                        </span>
                        {c.text}
                      </p>
                    ))}
                  </div>
                )}
              </div>
            )}

            {finding.reasons && finding.reasons.length > 0 && (
              <div className="border-t border-dashed border-[var(--rule)] pt-3">
                <span className="label-caps mb-2 block">
                  SIGNALS THAT TRIGGERED THIS MARK
                </span>
                <div className="flex flex-wrap gap-1.5">
                  {finding.reasons.map((r, i) => (
                    <Badge
                      key={i}
                      variant="secondary"
                      className="font-mono text-xs"
                    >
                      {r.feature}
                      {r.contribution !== undefined
                        ? ` (+${r.contribution.toFixed(2)})`
                        : ""}
                    </Badge>
                  ))}
                </div>
              </div>
            )}
          </div>
        </section>

        {/* The law */}
        <section
          id="section-laws"
          aria-labelledby="laws-heading"
          className="scroll-mt-24 space-y-4"
        >
          <div className="flex items-center justify-between gap-2">
            <span id="laws-heading" className="label-caps">
              THE LAW
            </span>
            {guidance?.stub === true && <SampleDataBadge />}
          </div>

          {guidanceLoading ? (
            <div className="grid gap-3.5 md:grid-cols-2">
              <Skeleton className="h-32 w-full" />
              <Skeleton className="h-32 w-full" />
            </div>
          ) : (
            <>
              {guidance?.note && (
                <div className="border border-dashed border-[var(--amber-ink)] bg-[var(--paper-warm)] p-4 text-sm text-[var(--ink)] leading-relaxed">
                  {guidance.note}
                </div>
              )}

              {laws.length > 0 && (
                <div className="grid gap-3.5 md:grid-cols-2">
                  {laws.map((law) => (
                    <LawRefCard key={law.statute_id} law={law} />
                  ))}
                </div>
              )}

              {/* Separate, visually quieter block for related regulator guidelines */}
              {relatedGuidelines.length > 0 && (
                <div className="space-y-2.5 pt-2">
                  <div className="flex items-center justify-between gap-2">
                    <span className="label-caps">
                      RELATED REGULATOR GUIDELINES
                    </span>
                    {relatedGuidelines.length > 2 && (
                      <button
                        type="button"
                        onClick={() => setShowAllGuidelines((v) => !v)}
                        className="text-xs font-medium text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)] cursor-pointer"
                      >
                        {showAllGuidelines
                          ? "Show fewer"
                          : `Show all (${relatedGuidelines.length})`}
                      </button>
                    )}
                  </div>
                  <div className="grid gap-3 md:grid-cols-2">
                    {visibleGuidelines.map((g, idx) => (
                      <div
                        key={g.dark_pattern_id ?? idx}
                        className="rounded-[2px] border border-dashed border-[var(--rule)] bg-[var(--paper-muted)] p-4 space-y-2"
                      >
                        <div className="flex items-start justify-between gap-2">
                          <div>
                            <h3 className="font-serif text-sm font-bold text-[var(--ink-muted)]">
                              {g.name}
                            </h3>
                            {g.annexure_ref && (
                              <p className="text-xs text-[var(--ink-faint)]">
                                {g.annexure_ref}
                              </p>
                            )}
                          </div>
                          {g.label && (
                            <span className="shrink-0 rounded-[2px] border border-[var(--amber-ink)] bg-[var(--paper)] px-1.5 py-0.5 text-[10px] font-medium uppercase tracking-[0.08em] text-[var(--amber-ink)]">
                              {g.label}
                            </span>
                          )}
                        </div>
                        {g.definition && (
                          <p className="text-xs leading-relaxed text-[var(--ink-faint)] line-clamp-4">
                            {g.definition}
                          </p>
                        )}
                        {g.source_url && (
                          <a
                            href={g.source_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 text-xs font-medium text-[var(--ink-muted)] underline underline-offset-4 hover:text-[var(--pen)]"
                          >
                            Guideline source
                            <ExternalLink
                              className="h-3 w-3"
                              aria-hidden="true"
                            />
                          </a>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          )}
        </section>

        {/* What you can do */}
        <section
          id="section-actions"
          aria-labelledby="actions-heading"
          className="scroll-mt-24 space-y-4"
        >
          <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <span id="actions-heading" className="label-caps block">
                WHAT YOU CAN DO
              </span>
              <p className="mt-1 text-sm text-[var(--ink-muted)]">
                Optional: enter your disputed amount to highlight the matching
                Consumer Commission level.
              </p>
            </div>
            <div className="w-full sm:w-56">
              <label
                htmlFor="claim-value-inr"
                className="mb-1 block text-xs text-[var(--ink-faint)]"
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
            <Skeleton className="h-48 w-full" />
          ) : (
            <div className="space-y-4">
              {clauseSteps.length > 0 && (
                <Card>
                  <CardContent className="p-5 sm:p-6 space-y-2.5">
                    <span className="label-caps block">
                      PRACTICAL STEPS FOR THIS CLAUSE
                    </span>
                    <ul className="space-y-2 text-sm text-[var(--ink)]">
                      {clauseSteps.map((step, i) => (
                        <li
                          key={i}
                          className="flex items-start gap-2.5 leading-relaxed"
                        >
                          <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[var(--pen)]" />
                          <span>
                            <RichRefText
                              text={step}
                              numberById={clauseStepsRefs.numberById}
                              footnotes={clauseStepsRefs.footnotes}
                            />
                          </span>
                        </li>
                      ))}
                    </ul>
                    <CardFootnotes footnotes={clauseStepsRefs.footnotes} />
                  </CardContent>
                </Card>
              )}

              {commissionActions.length > 0 && (
                <CommissionActionCard
                  actions={commissionActions}
                  claimValueInr={claimValueInr}
                  animate={firstView}
                  references={references}
                  laws={laws}
                />
              )}

              {otherActions.map((act) => (
                <ActionCard
                  key={`${act.forum_id}-${act.action}`}
                  action={act}
                  animate={firstView}
                  references={references}
                  laws={laws}
                />
              ))}
            </div>
          )}
        </section>

        {/* Have you already signed? */}
        <div id="section-if-signed" className="scroll-mt-24">
          <IfSignedSection
            signed={signed}
            onSignedChange={setSigned}
            ifSigned={guidance?.if_signed}
            beforeSigning={guidance?.before_signing}
            references={references}
            laws={laws}
            loading={guidanceLoading}
          />
        </div>

        {/* Negotiation tips */}
        {guidance?.negotiation_tips && guidance.negotiation_tips.length > 0 && (
          <section id="section-tips" className="scroll-mt-24 space-y-3">
            <span className="label-caps block">
              NEGOTIATION &amp; OPT-OUT TIPS
            </span>
            <Card>
              <CardContent className="p-5 sm:p-6 space-y-3">
                <ul className="space-y-2 text-sm text-[var(--ink)]">
                  {guidance.negotiation_tips.map((tip, i) => (
                    <li
                      key={i}
                      className="flex items-start gap-2.5 leading-relaxed"
                    >
                      <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[var(--pen)]" />
                      <span>
                        <RichRefText
                          text={tip}
                          numberById={tipsRefs.numberById}
                          footnotes={tipsRefs.footnotes}
                        />
                      </span>
                    </li>
                  ))}
                </ul>
                <CardFootnotes footnotes={tipsRefs.footnotes} />
              </CardContent>
            </Card>
          </section>
        )}

        {/* Similar cases */}
        <section
          id="section-cases"
          aria-labelledby="related-cases-heading"
          className="scroll-mt-24 space-y-3"
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <span id="related-cases-heading" className="label-caps">
                SIMILAR CASES
              </span>
              {casesStub && <SampleDataBadge />}
            </div>
            <Link
              href={`/report/${report.report_id}/cases?finding=${finding.finding_id}`}
              className="inline-flex items-center gap-1 text-sm font-medium text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)]"
            >
              See all similar cases
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </Link>
          </div>

          {casesLoading ? (
            <div className="grid gap-4 md:grid-cols-2">
              <Skeleton className="h-36" />
              <Skeleton className="h-36" />
            </div>
          ) : cases.length === 0 ? (
            <div className="rounded-[2px] border border-dashed border-[var(--rule)] bg-[var(--paper-warm)] p-5 sm:p-6 space-y-2">
              <p className="font-serif text-base font-bold text-[var(--ink)]">
                {casesNote || "No close matches in our library for this clause."}
              </p>
              <p className="max-w-prose text-sm leading-relaxed text-[var(--ink-muted)]">
                LexGuard only cites verified Indian consumer orders and court
                judgments — we never invent filler cases. Use the statutes and
                filing steps above for this clause, or{" "}
                <Link
                  href={`/report/${report.report_id}/cases?finding=${finding.finding_id}`}
                  className="font-medium text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)]"
                >
                  search the case library
                </Link>
                .
              </p>
            </div>
          ) : (
            <div className="grid gap-4 md:grid-cols-3 pt-2">
              {cases.slice(0, 3).map((c) => {
                const validDate = formatValidCaseDate(c.date);
                const { title, unverified } = parseCaseTitle(c.title);
                const shortHeading = extractShortCaseHeading(title);
                const pct =
                  c.relevance && c.relevance > 0
                    ? Math.round(c.relevance * 100)
                    : null;
                const metaParts = [
                  validDate,
                  pct !== null ? `${pct}% match` : null,
                ].filter(Boolean);
                return (
                  <div
                    key={c.case_id}
                    className="paper-card relative border border-[var(--rule)] p-4 pt-5 flex flex-col gap-1.5"
                  >
                    <span
                      aria-hidden="true"
                      className="absolute left-4 -top-2 h-3.5 w-9 rounded-[2px] bg-[var(--tape)]"
                    />
                    {(metaParts.length > 0 || unverified) && (
                      <div className="flex flex-wrap items-center gap-2 text-xs text-[var(--ink-faint)]">
                        {metaParts.length > 0 && (
                          <span>{metaParts.join(" · ")}</span>
                        )}
                        {unverified && <UnverifiedCaseStamp />}
                      </div>
                    )}
                    <div className="space-y-0.5">
                      <h3 className="font-serif text-sm font-bold text-[var(--ink)] leading-snug">
                        <Link
                          href={`/cases/${c.case_id}?fromReport=${report.report_id}`}
                          className="hover:text-[var(--pen)] hover:underline underline-offset-4"
                        >
                          {shortHeading ?? title}
                        </Link>
                      </h3>
                      {shortHeading && (
                        <p className="text-[11px] leading-snug text-[var(--ink-faint)] line-clamp-2">
                          {title}
                        </p>
                      )}
                    </div>
                    <p className="text-xs text-[var(--ink-muted)] line-clamp-3 leading-relaxed">
                      &ldquo;{c.matched_passage}&rdquo;
                    </p>
                  </div>
                );
              })}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
