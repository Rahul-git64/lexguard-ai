import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { SeverityBadge } from "@/components/layout/SeverityBadge";
import type { Finding, ReportClause } from "@/lib/api/types";

export function DocumentViewer({
  reportId,
  clauses,
  findings,
  highlightClauseId,
}: {
  reportId: string;
  clauses: ReportClause[];
  findings: Finding[];
  highlightClauseId?: string | null;
}) {
  const findingsByClause = new Map<string, Finding[]>();
  for (const f of findings) {
    const existing = findingsByClause.get(f.clause_id) ?? [];
    existing.push(f);
    findingsByClause.set(f.clause_id, existing);
  }

  if (clauses.length === 0) {
    return (
      <p className="rounded-lg border border-border bg-surface p-6 text-sm text-ink-muted">
        No clause text was returned for this document.
      </p>
    );
  }

  return (
    <div className="space-y-3">
      {clauses.map((clause) => {
        const linkedFindings = findingsByClause.get(clause.clause_id) ?? [];
        const isFlagged = linkedFindings.length > 0;
        const isFocused = highlightClauseId === clause.clause_id;

        return (
          <div
            key={clause.clause_id}
            id={`clause-${clause.clause_id}`}
            className={`rounded-xl border p-4 transition-colors ${
              isFlagged
                ? "border-[var(--risk-medium-border)] bg-[var(--risk-medium-bg)]/50"
                : "border-border bg-surface"
            } ${isFocused ? "ring-2 ring-accent" : ""}`}
          >
            <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
              <Badge variant="secondary" className="font-mono text-[11px]">
                {clause.clause_id}
              </Badge>
              {isFlagged && (
                <div className="flex flex-wrap items-center gap-2">
                  {linkedFindings.map((f) => (
                    <Link
                      key={f.finding_id}
                      href={`/report/${reportId}/finding/${f.finding_id}`}
                      className="inline-flex items-center gap-1.5 text-xs font-semibold text-accent hover:underline"
                    >
                      <SeverityBadge severity={f.severity} />
                      <span>{f.title}</span>
                      <ArrowUpRight className="h-3.5 w-3.5" aria-hidden="true" />
                    </Link>
                  ))}
                </div>
              )}
            </div>
            <p className="font-mono text-xs sm:text-sm text-ink leading-relaxed whitespace-pre-wrap">
              {clause.text}
            </p>
          </div>
        );
      })}
    </div>
  );
}
