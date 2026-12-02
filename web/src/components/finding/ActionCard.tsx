import { ExternalLink } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import type { GuidanceAction } from "@/lib/api/types";

export function ActionCard({
  action,
  animate = false,
}: {
  action: GuidanceAction;
  animate?: boolean;
}) {
  return (
    <Card>
      <CardContent className="p-5 sm:p-6 space-y-4">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <div className="space-y-1">
            <h3 className="font-serif text-base font-bold text-[var(--ink)]">
              {action.action}
            </h3>
            <p className="text-sm font-medium text-[var(--ink-muted)]">
              {action.forum_name}
            </p>
            {action.how_to_file && (
              <p className="text-xs text-[var(--ink-faint)]">
                How to file: {action.how_to_file}
              </p>
            )}
          </div>

          {action.link && (
            <a
              href={action.link}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 text-[13px] font-semibold text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)] shrink-0"
            >
              Open portal
              <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
            </a>
          )}
        </div>

        {action.steps.length > 0 && (
          <ul className="space-y-2.5">
            {action.steps.map((step, idx) => (
              <li
                key={idx}
                className="flex items-start gap-3 text-sm leading-relaxed text-[var(--ink)]"
              >
                <svg
                  width="20"
                  height="20"
                  viewBox="0 0 20 20"
                  aria-hidden="true"
                  className="mt-0.5 shrink-0"
                >
                  <rect
                    x="1.5"
                    y="1.5"
                    width="17"
                    height="17"
                    fill="none"
                    stroke="var(--ink)"
                    strokeWidth="1.5"
                  />
                  <path
                    d="M5 10.5l3.5 3.5L15 6"
                    fill="none"
                    stroke="var(--pen)"
                    strokeWidth="2.2"
                    className={animate ? "animate-tick" : undefined}
                    style={
                      animate
                        ? { animationDelay: `${(0.2 + idx * 0.25).toFixed(2)}s` }
                        : undefined
                    }
                  />
                </svg>
                <span>{step}</span>
              </li>
            ))}
          </ul>
        )}

        {(action.deadline || action.cost_note) && (
          <div className="flex flex-wrap gap-x-6 gap-y-2 border-t border-dashed border-[var(--rule)] pt-3 text-[13px] text-[var(--ink-faint)]">
            {action.deadline && (
              <span className="inline-flex flex-wrap items-center gap-1.5">
                <strong className="font-medium text-[var(--ink-muted)]">
                  Deadline:
                </strong>
                {action.deadline}
                {action.deadline_provision_id && (
                  <Badge variant="outline" className="font-mono text-[10px]">
                    {action.deadline_provision_id}
                  </Badge>
                )}
              </span>
            )}
            {action.cost_note && (
              <span>
                <strong className="font-medium text-[var(--ink-muted)]">
                  Cost:
                </strong>{" "}
                {action.cost_note}
              </span>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
