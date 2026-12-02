import {
  Building2,
  CalendarClock,
  ExternalLink,
  IndianRupee,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import type { GuidanceAction } from "@/lib/api/types";

export function ActionCard({ action }: { action: GuidanceAction }) {
  return (
    <Card>
      <CardContent className="p-5 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="space-y-1">
            <h3 className="text-base font-semibold text-ink">
              {action.action}
            </h3>
            <div className="flex items-center gap-1.5 text-sm font-medium text-accent">
              <Building2 className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{action.forum_name}</span>
            </div>
            {action.how_to_file && (
              <p className="text-xs text-ink-muted">
                How to file: {action.how_to_file}
              </p>
            )}
          </div>

          {action.link && (
            <a
              href={action.link}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 rounded-lg bg-accent px-3 py-1.5 text-xs font-medium text-accent-fg hover:opacity-90 shrink-0"
            >
              Open portal
              <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
            </a>
          )}
        </div>

        {(action.deadline || action.cost_note) && (
          <div className="grid gap-2.5 rounded-lg bg-surface-muted/70 p-3.5 text-xs sm:grid-cols-2">
            {action.deadline && (
              <div className="flex items-start gap-2">
                <CalendarClock
                  className="mt-0.5 h-4 w-4 shrink-0 text-accent"
                  aria-hidden="true"
                />
                <div className="space-y-1">
                  <span className="font-semibold text-ink block">Deadline</span>
                  <span className="text-ink-muted">{action.deadline}</span>
                  {action.deadline_provision_id && (
                    <div>
                      <Badge
                        variant="outline"
                        className="mt-1 font-mono text-[10px]"
                      >
                        {action.deadline_provision_id}
                      </Badge>
                    </div>
                  )}
                </div>
              </div>
            )}

            {action.cost_note && (
              <div className="flex items-start gap-2">
                <IndianRupee
                  className="mt-0.5 h-4 w-4 shrink-0 text-accent"
                  aria-hidden="true"
                />
                <div>
                  <span className="font-semibold text-ink block">Fee / Cost</span>
                  <span className="text-ink-muted">{action.cost_note}</span>
                </div>
              </div>
            )}
          </div>
        )}

        {action.steps.length > 0 && (
          <div>
            <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-ink-muted">
              Steps
            </p>
            <ol className="space-y-1.5 pl-4 text-sm text-ink list-decimal">
              {action.steps.map((step, idx) => (
                <li key={idx} className="leading-relaxed">
                  {step}
                </li>
              ))}
            </ol>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
