"use client";

import * as React from "react";
import Link from "next/link";
import { useParams, useSearchParams } from "next/navigation";
import { ArrowLeft, Calendar, ExternalLink, Gavel } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/input";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { getCaseDetail } from "@/lib/api/client";
import type { CaseDetail } from "@/lib/api/types";
import { formatDate } from "@/lib/utils";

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
        <Skeleton className="h-32 w-full rounded-xl" />
        <Skeleton className="h-48 w-full rounded-xl" />
      </div>
    );
  }

  if (detail === null) {
    return (
      <Card className="mx-auto max-w-lg">
        <CardContent className="p-8 text-center space-y-4">
          <h1 className="font-heading text-2xl font-bold text-ink">
            Case not found
          </h1>
          <p className="text-sm text-ink-muted">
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

  const isSample = detail.title.startsWith("SAMPLE CASE");

  return (
    <div className="space-y-6">
      <div>
        <Link
          href={fromReport ? `/report/${fromReport}/cases` : "/"}
          className="inline-flex items-center gap-1.5 text-sm font-medium text-accent hover:underline"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          {fromReport ? "Back to similar cases" : "Back to Home"}
        </Link>
      </div>

      <Card>
        <CardContent className="p-6 space-y-4">
          <div className="flex flex-wrap items-center gap-2">
            {isSample && <SampleDataBadge />}
            {detail.citation && (
              <Badge variant="outline" className="font-mono text-xs">
                {detail.citation}
              </Badge>
            )}
            <Badge variant="default" className="font-mono text-xs">
              {Math.round(detail.relevance * 100)}% relevance
            </Badge>
          </div>

          <h1 className="font-heading text-2xl font-bold text-ink sm:text-3xl">
            {detail.title}
          </h1>

          <div className="flex flex-wrap items-center gap-4 text-sm text-ink-muted">
            <span className="inline-flex items-center gap-1.5 text-ink font-medium">
              <Gavel className="h-4 w-4 text-accent" aria-hidden="true" />
              {detail.forum}
            </span>
            <span className="inline-flex items-center gap-1.5">
              <Calendar className="h-4 w-4" aria-hidden="true" />
              {formatDate(detail.date)}
            </span>
          </div>

          {(detail.outcome || detail.penalty) && (
            <div className="grid gap-3 rounded-xl bg-surface-muted/60 p-4 sm:grid-cols-2">
              {detail.outcome && (
                <div>
                  <span className="text-xs font-semibold uppercase tracking-wide text-ink-muted block">
                    Outcome
                  </span>
                  <p className="mt-1 text-sm text-ink">{detail.outcome}</p>
                </div>
              )}
              {detail.penalty && (
                <div>
                  <span className="text-xs font-semibold uppercase tracking-wide text-ink-muted block">
                    Order / Penalty
                  </span>
                  <p className="mt-1 text-sm text-ink">{detail.penalty}</p>
                </div>
              )}
            </div>
          )}

          {detail.source_url && (
            <div>
              <a
                href={detail.source_url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1.5 text-sm font-semibold text-accent hover:underline"
              >
                View official order / judgment source
                <ExternalLink className="h-4 w-4" aria-hidden="true" />
              </a>
            </div>
          )}
        </CardContent>
      </Card>

      {detail.summary && (
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="font-heading text-lg">Case Summary</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="max-w-prose text-sm sm:text-base text-ink leading-relaxed">
              {detail.summary}
            </p>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="font-heading text-lg">
            Key Verbatim Passages
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {(detail.key_passages && detail.key_passages.length > 0
            ? detail.key_passages
            : [detail.matched_passage]
          ).map((passage, i) => (
            <blockquote
              key={i}
              className="rounded-lg border-l-3 border-accent bg-surface-muted/60 px-4 py-3 text-sm text-ink leading-relaxed"
            >
              &ldquo;{passage}&rdquo;
            </blockquote>
          ))}
        </CardContent>
      </Card>

      {((detail.statute_ids && detail.statute_ids.length > 0) ||
        (detail.clause_types && detail.clause_types.length > 0)) && (
        <Card>
          <CardContent className="p-5 flex flex-wrap gap-6">
            {detail.statute_ids && detail.statute_ids.length > 0 && (
              <div>
                <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-ink-muted">
                  Statutes referenced
                </p>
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
                <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-ink-muted">
                  Related clause categories
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {detail.clause_types.map((ct) => (
                    <Badge key={ct} variant="secondary" className="font-mono text-xs">
                      {ct}
                    </Badge>
                  ))}
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
