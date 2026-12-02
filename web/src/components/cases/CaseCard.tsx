import Link from "next/link";
import { ArrowRight, Calendar, ExternalLink, Gavel } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import type { CaseSummary } from "@/lib/api/types";
import { formatDate } from "@/lib/utils";

export function CaseCard({
  item,
  fromReportId,
}: {
  item: CaseSummary;
  fromReportId?: string;
}) {
  const detailHref = fromReportId
    ? `/cases/${item.case_id}?fromReport=${encodeURIComponent(fromReportId)}`
    : `/cases/${item.case_id}`;

  return (
    <Card className="transition-colors hover:border-accent/50">
      <CardContent className="p-5 sm:p-6 space-y-3.5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-2 text-xs text-ink-muted">
            <span className="inline-flex items-center gap-1 font-medium text-ink">
              <Gavel className="h-3.5 w-3.5 text-accent" aria-hidden="true" />
              {item.forum}
            </span>
            <span>·</span>
            <span className="inline-flex items-center gap-1">
              <Calendar className="h-3.5 w-3.5" aria-hidden="true" />
              {formatDate(item.date)}
            </span>
            {item.citation && (
              <Badge variant="outline" className="font-mono text-[11px]">
                {item.citation}
              </Badge>
            )}
          </div>
          <Badge variant="default" className="font-mono text-xs">
            {Math.round(item.relevance * 100)}% relevance
          </Badge>
        </div>

        <h3 className="font-heading text-lg font-semibold text-ink leading-snug">
          <Link href={detailHref} className="hover:text-accent hover:underline">
            {item.title}
          </Link>
        </h3>

        <blockquote className="rounded-lg border-l-3 border-accent/60 bg-surface-muted/70 px-3.5 py-2.5 text-xs sm:text-sm text-ink leading-relaxed">
          &ldquo;{item.matched_passage}&rdquo;
        </blockquote>

        <div className="grid gap-2 text-xs sm:grid-cols-2">
          {item.outcome && (
            <div className="rounded-md bg-surface-muted/50 p-2.5">
              <span className="font-semibold text-ink block">Outcome</span>
              <span className="text-ink-muted">{item.outcome}</span>
            </div>
          )}
          {item.penalty && (
            <div className="rounded-md bg-surface-muted/50 p-2.5">
              <span className="font-semibold text-ink block">Order / Penalty</span>
              <span className="text-ink-muted">{item.penalty}</span>
            </div>
          )}
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-border/70">
          {item.source_url ? (
            <a
              href={item.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 text-xs font-medium text-ink-muted hover:text-ink hover:underline"
            >
              Official order source
              <ExternalLink className="h-3 w-3" aria-hidden="true" />
            </a>
          ) : (
            <span />
          )}

          <Link
            href={detailHref}
            className="inline-flex items-center gap-1 text-sm font-semibold text-accent hover:underline"
          >
            Read full case summary
            <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        </div>
      </CardContent>
    </Card>
  );
}
