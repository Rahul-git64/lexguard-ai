"use client";

import * as React from "react";
import Link from "next/link";
import { useParams, useSearchParams } from "next/navigation";
import { ArrowLeft, ExternalLink } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/input";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { UnverifiedCaseStamp } from "@/components/cases/CaseCard";
import { getCaseDetail } from "@/lib/api/client";
import type { CaseDetail } from "@/lib/api/types";
import {
  extractShortCaseHeading,
  formatValidCaseDate,
  parseCaseTitle,
} from "@/lib/utils";

export default function CaseDetailPage() {
  const params = useParams<{ caseId: string }>();
  const searchParams = useSearchParams();
  const caseId = params?.caseId ?? "";
  const fromReport = searchParams.get("fromReport");

  const [detail, setDetail] = React.useState<CaseDetail | null | undefined>(
    undefined
  );

  React.useEffect(() => {
    let active = true;
    getCaseDetail(caseId).then((res) => {
      if (active) setDetail(res);
    });
    return () => {
      active = false;
    };
  }, [caseId]);

  if (detail === undefined) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-36 w-full" />
        <Skeleton className="h-48 w-full" />
      </div>
    );
  }

  if (detail === null) {
    return (
      <Card className="mx-auto max-w-lg">
        <CardContent className="p-8 text-center space-y-4">
          <h1 className="font-serif text-2xl font-bold text-[var(--ink)]">
            Case not found
          </h1>
          <p className="text-sm text-[var(--ink-muted)]">
            We couldn&apos;t find a record for case ID &ldquo;{caseId}&rdquo;.
          </p>
          <Button asChild>
            <Link href={fromReport ? `/report/${fromReport}/cases` : "/"}>
              Go back
            </Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  const { title, unverified, sample: isSample } = parseCaseTitle(detail.title);
  const shortHeading = extractShortCaseHeading(title);
  const validDate = formatValidCaseDate(detail.date);

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <Link
          href={fromReport ? `/report/${fromReport}/cases` : "/"}
          className="inline-flex items-center gap-1.5 text-sm font-medium text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)]"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          {fromReport ? "Back to similar cases" : "Back to Home"}
        </Link>
      </div>

      {/* Main taped paper case sheet */}
      <div className="paper-sheet relative border border-[var(--rule)] p-6 pt-8 sm:p-10 space-y-5">
        <span
          aria-hidden="true"
          className="absolute left-8 -top-2.5 h-4 w-12 rounded-[2px] bg-[var(--tape)]"
        />

        <div className="flex flex-wrap items-center gap-2.5">
          {isSample ? (
            <SampleDataBadge />
          ) : unverified ? (
            <UnverifiedCaseStamp />
          ) : (
            <span className="inline-flex items-center rounded-[2px] border border-[var(--ok-ink)] bg-[var(--paper-warm)] px-2 py-0.5 text-[10px] font-semibold uppercase tracking-[0.08em] text-[var(--ok-ink)]">
              CHECKED BY TEAM
            </span>
          )}
          {detail.citation && (
            <Badge variant="outline" className="font-mono text-xs">
              {detail.citation}
            </Badge>
          )}
        </div>

        <div className="space-y-1.5">
          <h1 className="font-serif text-2xl font-bold text-[var(--ink)] sm:text-3xl leading-snug">
            {shortHeading ?? title}
          </h1>
          {shortHeading && (
            <p className="text-sm leading-relaxed text-[var(--ink-muted)]">
              {title}
            </p>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-3 text-sm text-[var(--ink-muted)]">
          <span className="font-medium text-[var(--ink)]">{detail.forum}</span>
          {validDate && (
            <>
              <span>·</span>
              <span>{validDate}</span>
            </>
          )}
        </div>

        {(detail.outcome || detail.penalty) && (
          <div className="grid gap-4 border border-[var(--rule)] bg-[var(--paper-warm)] p-4 sm:grid-cols-2">
            {detail.outcome && (
              <div>
                <span className="label-caps block">OUTCOME</span>
                <p className="mt-1 text-sm text-[var(--ink)] leading-relaxed">
                  {detail.outcome}
                </p>
              </div>
            )}
            {detail.penalty && (
              <div>
                <span className="label-caps block">ORDER / PENALTY</span>
                <p className="mt-1 text-sm text-[var(--ink)] leading-relaxed">
                  {detail.penalty}
                </p>
              </div>
            )}
          </div>
        )}

        {detail.summary && (
          <div className="space-y-1.5 border-t border-dashed border-[var(--rule)] pt-4">
            <span className="label-caps block">CASE SUMMARY</span>
            <p className="max-w-prose text-sm sm:text-base text-[var(--ink)] leading-relaxed">
              {detail.summary}
            </p>
          </div>
        )}

        <div className="space-y-3 border-t border-dashed border-[var(--rule)] pt-4">
          <span className="label-caps block">KEY VERBATIM PASSAGES</span>
          {(detail.key_passages && detail.key_passages.length > 0
            ? detail.key_passages
            : [detail.matched_passage]
          ).map((passage, i) => (
            <blockquote
              key={i}
              className="border-y border-dashed border-[var(--rule)] bg-[var(--paper-warm)] px-4 py-3 font-serif text-sm text-[var(--ink)] leading-relaxed"
            >
              &ldquo;{passage}&rdquo;
            </blockquote>
          ))}
        </div>

        {detail.source_url && (
          <div className="pt-2">
            <a
              href={detail.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 text-sm font-semibold text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)]"
            >
              View official order / judgment source
              <ExternalLink className="h-4 w-4" aria-hidden="true" />
            </a>
          </div>
        )}

        {((detail.statute_ids && detail.statute_ids.length > 0) ||
          (detail.clause_types && detail.clause_types.length > 0)) && (
          <div className="flex flex-wrap gap-6 border-t border-dashed border-[var(--rule)] pt-4">
            {detail.statute_ids && detail.statute_ids.length > 0 && (
              <div>
                <span className="label-caps mb-2 block">
                  STATUTES REFERENCED
                </span>
                <div className="flex flex-wrap gap-1.5">
                  {detail.statute_ids.map((s) => (
                    <Badge key={s} variant="outline" className="font-mono text-xs">
                      {s}
                    </Badge>
                  ))}
                </div>
              </div>
            )}
            {detail.clause_types && detail.clause_types.length > 0 && (
              <div>
                <span className="label-caps mb-2 block">CLAUSE CATEGORIES</span>
                <div className="flex flex-wrap gap-1.5">
                  {detail.clause_types.map((ct) => (
                    <Badge
                      key={ct}
                      variant="secondary"
                      className="font-mono text-xs"
                    >
                      {ct}
                    </Badge>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
