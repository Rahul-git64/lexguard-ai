import { ExternalLink } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { RichRefText } from "@/components/finding/RichRefText";
import type {
  GuidanceAction,
  GuidanceReference,
  LawRef,
} from "@/lib/api/types";
import { cn } from "@/lib/utils";

export function ActionCard({
  action,
  animate = false,
  references = [],
  laws = [],
  highlighted = false,
}: {
  action: GuidanceAction;
  animate?: boolean;
  references?: GuidanceReference[];
  laws?: LawRef[];
  highlighted?: boolean;
}) {
  const deadlineLaw = action.deadline_provision_id
    ? laws.find((l) => l.statute_id === action.deadline_provision_id)
    : undefined;
  const deadlineRef = action.deadline_provision_id
    ? references.find((r) => r.id === action.deadline_provision_id)
    : undefined;

  return (
    <Card
      className={cn(
        highlighted &&
          "border-2 border-[var(--ink)] bg-[var(--paper)] shadow-[var(--sheet-shadow)]"
      )}
    >
      <CardContent className="p-5 sm:p-6 space-y-4">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="font-serif text-base font-bold text-[var(--ink)]">
                {action.action}
              </h3>
              {highlighted && (
                <span className="rounded-[2px] border-[1.5px] border-[var(--green-ink)] bg-[var(--paper)] px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-[var(--green-ink)]">
                  MATCHES YOUR CLAIM VALUE
                </span>
              )}
            </div>
            <p className="text-sm font-medium text-[var(--ink-muted)]">
              {action.forum_name}
            </p>
            {action.how_to_file && (
              <p className="text-xs leading-relaxed text-[var(--ink-faint)]">
                How to file:{" "}
                <RichRefText
                  text={action.how_to_file}
                  references={references}
                  laws={laws}
                />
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
                        ? {
                            animationDelay: `${(0.2 + idx * 0.25).toFixed(2)}s`,
                          }
                        : undefined
                    }
                  />
                </svg>
                <span>
                  <RichRefText
                    text={step}
                    references={references}
                    laws={laws}
                  />
                </span>
              </li>
            ))}
          </ul>
        )}

        {action.remedies && action.remedies.length > 0 && (
          <div className="border-t border-dashed border-[var(--rule)] pt-3 space-y-2">
            <span className="label-caps block">REMEDIES YOU CAN ASK FOR</span>
            <ul className="grid gap-2 sm:grid-cols-2">
              {action.remedies.map((rem, idx) => (
                <li
                  key={rem.remedy_id ?? idx}
                  className="border border-[var(--rule)] bg-[var(--paper-warm)] p-3 space-y-1"
                >
                  <p className="text-xs font-semibold text-[var(--ink)]">
                    {rem.name}
                  </p>
                  {rem.plain_english && (
                    <p className="text-xs leading-relaxed text-[var(--ink-muted)]">
                      {rem.plain_english}
                    </p>
                  )}
                </li>
              ))}
            </ul>
          </div>
        )}

        {(action.deadline || action.cost_note) && (
          <div className="flex flex-wrap gap-x-6 gap-y-2 border-t border-dashed border-[var(--rule)] pt-3 text-[13px] text-[var(--ink-faint)]">
            {action.deadline && (
              <span className="inline-flex flex-wrap items-center gap-1.5">
                <strong className="font-medium text-[var(--ink-muted)]">
                  Deadline:
                </strong>
                <span>
                  <RichRefText
                    text={action.deadline}
                    references={references}
                    laws={laws}
                  />
                </span>
                {action.deadline_provision_id &&
                  (deadlineLaw ? (
                    <a
                      href={`#law-${deadlineLaw.statute_id}`}
                      className="inline-flex items-center rounded-[2px] border border-[var(--pen)] bg-[var(--paper-warm)] px-1.5 py-0.5 font-mono text-[10px] font-medium text-[var(--pen)] hover:underline underline-offset-2"
                    >
                      {action.deadline_provision_id} ↑
                    </a>
                  ) : deadlineRef?.source_url ? (
                    <a
                      href={deadlineRef.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1 rounded-[2px] border border-[var(--pen)] bg-[var(--paper-warm)] px-1.5 py-0.5 font-mono text-[10px] font-medium text-[var(--pen)] hover:underline underline-offset-2"
                    >
                      {action.deadline_provision_id}
                      <ExternalLink className="h-2.5 w-2.5" aria-hidden="true" />
                    </a>
                  ) : (
                    <Badge variant="outline" className="font-mono text-[10px]">
                      {action.deadline_provision_id}
                    </Badge>
                  ))}
              </span>
            )}
            {action.cost_note && (
              <span>
                <strong className="font-medium text-[var(--ink-muted)]">
                  Cost:
                </strong>{" "}
                <RichRefText
                  text={action.cost_note}
                  references={references}
                  laws={laws}
                />
              </span>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
