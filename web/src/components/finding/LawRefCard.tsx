import { Check, Clock, ExternalLink, ShieldCheck } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import type { LawRef } from "@/lib/api/types";

const VERIFIED_META: Record<
  LawRef["verified"],
  { label: string; Icon: typeof Check; classes: string }
> = {
  checked_by_lawyer: {
    label: "Verified by lawyer",
    Icon: ShieldCheck,
    classes:
      "bg-[var(--risk-low-bg)] text-[var(--risk-low-ink)] border-[var(--risk-low-border)]",
  },
  checked_by_team: {
    label: "Checked by team",
    Icon: Check,
    classes: "bg-accent-soft text-accent border-accent/30",
  },
  pending: {
    label: "Verification pending",
    Icon: Clock,
    classes:
      "border-dashed border-border bg-surface-muted text-ink-muted",
  },
};

export function LawRefCard({ law }: { law: LawRef }) {
  const v = VERIFIED_META[law.verified];
  const Icon = v.Icon;

  return (
    <Card>
      <CardContent className="p-4 sm:p-5 space-y-2.5">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <Badge variant="outline" className="font-mono text-[11px]">
                {law.statute_id}
              </Badge>
              <span
                className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium ${v.classes}`}
              >
                <Icon className="h-3 w-3" aria-hidden="true" />
                {v.label}
              </span>
            </div>
            <h3 className="mt-2 text-base font-semibold text-ink">
              {law.name}
            </h3>
            <p className="text-xs font-medium text-accent">{law.provision}</p>
          </div>

          {law.source_url && (
            <a
              href={law.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 rounded-md border border-border px-2.5 py-1 text-xs font-medium text-ink hover:bg-surface-muted shrink-0"
            >
              Official source
              <ExternalLink className="h-3 w-3" aria-hidden="true" />
            </a>
          )}
        </div>

        <p className="text-sm text-ink-muted leading-relaxed">
          {law.plain_english}
        </p>
      </CardContent>
    </Card>
  );
}
