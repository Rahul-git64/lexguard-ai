import Link from "next/link";
import { ArrowRight, ExternalLink } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import type { CaseSummary } from "@/lib/api/types";
import {
  extractShortCaseHeading,
  formatValidCaseDate,
  parseCaseTitle,
} from "@/lib/utils";

export function UnverifiedCaseStamp() {
  return (
    <span className="inline-flex items-center rounded-[2px] border border-[var(--ink-faint)] bg-[var(--paper-muted)] px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-[0.08em] text-[var(--ink-faint)]">
      UNVERIFIED
    </span>
  );
}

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
  const validDate = formatValidCaseDate(item.date);
  const { title, unverified } = parseCaseTitle(item.title);
  const shortHeading = extractShortCaseHeading(title);
  const pct =
    item.relevance && item.relevance > 0
      ? Math.round(item.relevance * 100)
      : null;

  return (
    <div className="paper-card relative border border-[var(--rule)] p-5 pt-6 space-y-3.5">
      {/* Tape strip */}
      <span
        aria-hidden="true"
        className="absolute left-5 -top-2 h-3.5 w-10 rounded-[2px] bg-[var(--tape)]"
      />

      <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[var(--ink-faint)]">
        <div className="flex flex-wrap items-center gap-2">
          <span className="font-medium text-[var(--ink-muted)]">
            {item.forum}
          </span>
          {validDate && (
            <>
              <span>·</span>
              <span>{validDate}</span>
            </>
          )}
          {item.citation && (
            <Badge variant="outline" className="font-mono text-[11px]">
              {item.citation}
            </Badge>
          )}
          {unverified && <UnverifiedCaseStamp />}
        </div>
        {pct !== null && (
          <span className="font-medium text-[var(--ink)]">
            {pct}% match
          </span>
        )}
      </div>

      <div className="space-y-1">
        <h3 className="font-serif text-lg font-bold text-[var(--ink)] leading-snug">
          <Link
            href={detailHref}
            className="hover:text-[var(--pen)] hover:underline underline-offset-4"
          >
            {shortHeading ?? title}
          </Link>
        </h3>
        {shortHeading && (
          <p className="text-xs leading-relaxed text-[var(--ink-faint)]">
            {title}
          </p>
        )}
      </div>

      <blockquote className="border-y border-dashed border-[var(--rule)] bg-[var(--paper-warm)] px-3.5 py-2.5 font-serif text-[13.5px] leading-relaxed text-[var(--ink-muted)]">
        &ldquo;{item.matched_passage}&rdquo;
      </blockquote>

      {(item.outcome || item.penalty) && (
        <div className="grid gap-3 text-xs sm:grid-cols-2">
          {item.outcome && (
            <div className="bg-[var(--paper-muted)] p-3 border border-[var(--rule)]">
              <span className="label-caps block text-[10px]">OUTCOME</span>
              <span className="mt-1 block text-[var(--ink)]">{item.outcome}</span>
            </div>
          )}
          {item.penalty && (
            <div className="bg-[var(--paper-muted)] p-3 border border-[var(--rule)]">
              <span className="label-caps block text-[10px]">
                ORDER / PENALTY
              </span>
              <span className="mt-1 block text-[var(--ink)]">{item.penalty}</span>
            </div>
          )}
        </div>
      )}

      <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-dashed border-[var(--rule)]">
        {item.source_url ? (
          <a
            href={item.source_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 text-xs font-medium text-[var(--ink-muted)] hover:text-[var(--ink)] underline underline-offset-4"
          >
            Official order source
            <ExternalLink className="h-3 w-3" aria-hidden="true" />
          </a>
        ) : (
          <span />
        )}

        <Link
          href={detailHref}
          className="inline-flex items-center gap-1 text-sm font-medium text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)]"
        >
          Read full case summary
          <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
        </Link>
      </div>
    </div>
  );
}
