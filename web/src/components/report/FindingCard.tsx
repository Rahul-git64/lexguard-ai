import Link from "next/link";
import { ArrowRight, CheckCircle2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { SeverityBadge } from "@/components/layout/SeverityBadge";
import type { Finding } from "@/lib/api/types";

export function FindingCard({
  reportId,
  finding,
}: {
  reportId: string;
  finding: Finding;
}) {
  return (
    <Card className="transition-colors hover:border-accent/50">
      <CardContent className="p-5 sm:p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-2">
            <SeverityBadge severity={finding.severity} />
            <Badge variant="secondary" className="font-mono text-[11px]">
              {finding.clause_id}
            </Badge>
            {finding.mitigated && (
              <Badge variant="outline" className="text-[var(--risk-low-ink)]">
                <CheckCircle2 className="h-3 w-3" aria-hidden="true" />
                Mitigated by context
              </Badge>
            )}
          </div>
          <span className="text-xs text-ink-muted">
            Detected by {finding.source.replaceAll("_", " ")}
          </span>
        </div>

        <h3 className="mt-3 text-base font-semibold text-ink sm:text-lg">
          <Link
            href={`/report/${reportId}/finding/${finding.finding_id}`}
            className="hover:text-accent hover:underline"
          >
            {finding.title}
          </Link>
        </h3>

        <blockquote className="mt-3 rounded-lg border-l-3 border-accent/60 bg-surface-muted/70 px-3.5 py-2.5 font-mono text-xs text-ink leading-relaxed">
          &ldquo;{finding.quote}&rdquo;
        </blockquote>

        <p className="mt-3 text-sm text-ink-muted leading-relaxed">
          {finding.why}
        </p>

        <div className="mt-4 flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-border/70">
          <div className="flex flex-wrap gap-1.5">
            {(finding.statute_ids ?? []).slice(0, 3).map((sid) => (
              <Badge key={sid} variant="outline" className="font-mono text-[11px]">
                {sid}
              </Badge>
            ))}
          </div>
          <Link
            href={`/report/${reportId}/finding/${finding.finding_id}`}
            className="inline-flex items-center gap-1.5 text-sm font-semibold text-accent hover:underline"
          >
            Law, actions &amp; if you signed
            <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        </div>
      </CardContent>
    </Card>
  );
}
