import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { SeverityBadge } from "@/components/layout/SeverityBadge";
import type { Finding } from "@/lib/api/types";
import { cn } from "@/lib/utils";

function markCircleClass(finding: Finding): string {
  if (finding.mitigated) {
    return "border-[var(--green-ink)] text-[var(--green-ink)]";
  }
  if (finding.severity === "low") {
    return "border-[var(--ink-faint)] text-[var(--ink-faint)]";
  }
  if (finding.severity === "medium") {
    return "border-[var(--amber-ink)] text-[var(--amber-ink)]";
  }
  return "border-[var(--pen)] text-[var(--pen)]";
}

export function FindingCard({
  reportId,
  finding,
  markNumber,
}: {
  reportId: string;
  finding: Finding;
  markNumber?: number;
}) {
  return (
    <Card className="transition-colors hover:border-[var(--ink)]">
      <CardContent className="p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-2.5">
            {markNumber !== undefined && (
              <span
                aria-hidden="true"
                className={cn(
                  "inline-flex h-6 w-6 items-center justify-center rounded-full border-2 font-sans text-xs font-bold",
                  markCircleClass(finding)
                )}
              >
                {markNumber}
              </span>
            )}
            <SeverityBadge severity={finding.severity} />
            <Badge variant="outline" className="font-mono text-[11px]">
              {finding.clause_id}
            </Badge>
            {finding.mitigated && (
              <Badge
                variant="outline"
                className="border-[var(--green-ink)] text-[var(--green-ink)] text-[11px]"
              >
                Safeguards found
              </Badge>
            )}
          </div>
          <span className="text-xs text-[var(--ink-faint)]">
            Detected by {finding.source.replaceAll("_", " ")}
          </span>
        </div>

        <h3 className="font-serif text-base font-bold text-[var(--ink)] sm:text-lg">
          <Link
            href={`/report/${reportId}/finding/${finding.finding_id}`}
            className="hover:text-[var(--pen)] hover:underline underline-offset-4"
          >
            {finding.title}
          </Link>
        </h3>

        <blockquote className="border-y border-dashed border-[var(--rule)] bg-[var(--paper-warm)] px-3.5 py-2.5 font-serif text-[13.5px] leading-relaxed text-[var(--ink)]">
          &ldquo;{finding.quote}&rdquo;
        </blockquote>

        <p className="text-sm text-[var(--ink-muted)] leading-relaxed">
          {finding.why}
        </p>

        <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-[var(--rule)]">
          <div className="flex flex-wrap gap-1.5">
            {(finding.statute_ids ?? []).slice(0, 3).map((sid) => (
              <Badge key={sid} variant="secondary" className="font-mono text-[11px]">
                {sid}
              </Badge>
            ))}
          </div>
          <Link
            href={`/report/${reportId}/finding/${finding.finding_id}`}
            className="inline-flex items-center gap-1 text-sm font-medium text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)]"
          >
            Law &amp; what to do
            <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
          </Link>
        </div>
      </CardContent>
    </Card>
  );
}
