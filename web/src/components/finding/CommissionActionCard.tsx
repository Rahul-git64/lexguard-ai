"use client";

import * as React from "react";
import { ExternalLink } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import {
  CardFootnotes,
  collectCardFootnotes,
  RichRefText,
} from "@/components/finding/RichRefText";
import type {
  GuidanceAction,
  GuidanceReference,
  LawRef,
} from "@/lib/api/types";
import { cn } from "@/lib/utils";

function shortCommissionLabel(action: GuidanceAction): string {
  const id = action.forum_id.toLowerCase();
  if (id.includes("district")) return "District";
  if (id.includes("state")) return "State";
  if (id.includes("national")) return "National";
  return action.forum_name.split(" ")[0] || action.forum_name;
}

/**
 * Extracts the claim-value range phrase directly from the backend's `how_to_file`
 * text (never invents ranges).
 */
function extractRangeFromText(howToFile?: string): string {
  if (!howToFile) return "Depends on claim value";
  const cleaned = howToFile.replace(/\s*\[[A-Za-z0-9._-]+\]/g, "");
  const match = cleaned.match(
    /(up to [₹Rs.\s0-9a-zA-Z]+|above [₹Rs.\s0-9a-zA-Z]+(?:\s+and\s+up\s+to\s+[₹Rs.\s0-9a-zA-Z]+)?)/i
  );
  return match ? match[1].trim().replace(/[.)]+$/, "") : cleaned;
}

export function CommissionActionCard({
  actions,
  claimValueInr,
  animate = false,
  references = [],
  laws = [],
}: {
  actions: GuidanceAction[];
  claimValueInr?: number;
  animate?: boolean;
  references?: GuidanceReference[];
  laws?: LawRef[];
}) {
  const matchedAction = React.useMemo(() => {
    if (claimValueInr !== undefined) {
      return (
        actions.find((a) =>
          a.how_to_file?.toLowerCase().includes("matching level")
        ) ?? actions[0]
      );
    }
    return (
      actions.find((a) => a.forum_id.toLowerCase().includes("district")) ??
      actions[0]
    );
  }, [actions, claimValueInr]);

  const [manualSelection, setManualSelection] = React.useState<{
    claimKey: number | undefined;
    forumId: string;
  } | null>(null);

  const manualForumId =
    manualSelection && manualSelection.claimKey === claimValueInr
      ? manualSelection.forumId
      : null;

  const selected =
    actions.find((a) => a.forum_id === manualForumId) ?? matchedAction;

  if (!selected) return null;

  const isHighlighted =
    claimValueInr !== undefined && selected.forum_id === matchedAction?.forum_id;

  const { numberById, footnotes } = collectCardFootnotes(
    [
      selected.how_to_file,
      selected.deadline,
      selected.cost_note,
      ...selected.steps,
    ],
    references,
    laws
  );

  const deadlineLaw = selected.deadline_provision_id
    ? laws.find((l) => l.statute_id === selected.deadline_provision_id)
    : undefined;
  const deadlineRef = selected.deadline_provision_id
    ? references.find((r) => r.id === selected.deadline_provision_id)
    : undefined;

  return (
    <Card
      className={cn(
        isHighlighted &&
          "border-2 border-[var(--ink)] bg-[var(--paper)] shadow-[var(--sheet-shadow)]"
      )}
    >
      <CardContent className="p-5 sm:p-6 space-y-4">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="font-serif text-base font-bold text-[var(--ink)]">
                {selected.action}
              </h3>
              {isHighlighted && (
                <span className="rounded-[2px] border-[1.5px] border-[var(--green-ink)] bg-[var(--paper)] px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-[var(--green-ink)]">
                  MATCHES YOUR CLAIM VALUE
                </span>
              )}
            </div>
            {claimValueInr === undefined && actions.length > 1 && (
              <p className="text-xs text-[var(--ink-faint)]">
                Which Commission? It depends on the amount — enter it above.
              </p>
            )}
          </div>

          {selected.link && (
            <a
              href={selected.link}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 text-[13px] font-semibold text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)] shrink-0"
            >
              Open portal
              <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
            </a>
          )}
        </div>

        {/* Compact 3-tier value range table when claim value isn't entered */}
        {claimValueInr === undefined && actions.length > 1 && (
          <div className="overflow-x-auto border border-[var(--rule)] bg-[var(--paper-warm)]">
            <table className="w-full text-left text-xs">
              <tbody>
                {actions.map((a) => (
                  <tr
                    key={a.forum_id}
                    className="border-b border-dashed border-[var(--rule)] last:border-b-0"
                  >
                    <th className="px-3 py-1.5 font-semibold text-[var(--ink)] whitespace-nowrap">
                      {shortCommissionLabel(a)} Commission
                    </th>
                    <td className="px-3 py-1.5 text-[var(--ink-muted)]">
                      {extractRangeFromText(a.how_to_file)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Paper folder tabs for District / State / National */}
        {actions.length > 1 && (
          <div
            role="tablist"
            aria-label="Consumer Commission level"
            className="flex flex-wrap items-end gap-1.5 border-b border-[var(--ink)]"
          >
            {actions.map((act) => {
              const active = act.forum_id === selected.forum_id;
              return (
                <button
                  key={act.forum_id}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  onClick={() =>
                    setManualSelection({
                      claimKey: claimValueInr,
                      forumId: act.forum_id,
                    })
                  }
                  className={cn(
                    "rounded-t-[2px] border border-b-0 px-3.5 py-1.5 text-[13px] transition-colors cursor-pointer",
                    active
                      ? "border-[var(--ink)] border-b border-b-[var(--paper)] bg-[var(--paper)] font-semibold text-[var(--ink)] -mb-px"
                      : "border-[var(--rule)] bg-[var(--paper-muted)] font-medium text-[var(--ink-muted)] hover:text-[var(--ink)]"
                  )}
                >
                  {shortCommissionLabel(act)}
                </button>
              );
            })}
          </div>
        )}

        <div className="space-y-4">
          <div className="space-y-1">
            <p className="text-sm font-medium text-[var(--ink)]">
              {selected.forum_name}
            </p>
            {selected.how_to_file && (
              <p className="text-xs leading-relaxed text-[var(--ink-faint)]">
                How to file:{" "}
                <RichRefText
                  text={selected.how_to_file}
                  numberById={numberById}
                  footnotes={footnotes}
                />
              </p>
            )}
          </div>

          {selected.steps.length > 0 && (
            <ul className="space-y-2">
              {selected.steps.map((step, idx) => (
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
                      numberById={numberById}
                      footnotes={footnotes}
                    />
                  </span>
                </li>
              ))}
            </ul>
          )}

          {selected.remedies && selected.remedies.length > 0 && (
            <div className="border-t border-dashed border-[var(--rule)] pt-3 space-y-2">
              <span className="label-caps block">REMEDIES YOU CAN ASK FOR</span>
              <ul className="grid gap-x-6 gap-y-1.5 sm:grid-cols-2 text-xs leading-relaxed">
                {selected.remedies.map((rem, idx) => (
                  <li
                    key={rem.remedy_id ?? idx}
                    className="flex items-start gap-2 text-[var(--ink-muted)]"
                  >
                    <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-[var(--pen)]" />
                    <span>
                      <strong className="font-semibold text-[var(--ink)]">
                        {rem.name}
                      </strong>
                      {rem.plain_english ? ` — ${rem.plain_english}` : ""}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {(selected.deadline || selected.cost_note) && (
            <div className="flex flex-wrap gap-x-6 gap-y-2 border-t border-dashed border-[var(--rule)] pt-3 text-[13px] text-[var(--ink-faint)]">
              {selected.deadline && (
                <span className="inline-flex flex-wrap items-center gap-1.5">
                  <strong className="font-medium text-[var(--ink-muted)]">
                    Deadline:
                  </strong>
                  <span>
                    <RichRefText
                      text={selected.deadline}
                      numberById={numberById}
                      footnotes={footnotes}
                    />
                  </span>
                  {selected.deadline_provision_id &&
                    (deadlineLaw ? (
                      <a
                        href={`#law-${deadlineLaw.statute_id}`}
                        className="inline-flex items-center rounded-[2px] border border-[var(--pen)] bg-[var(--paper-warm)] px-1.5 py-0.5 font-mono text-[10px] font-medium text-[var(--pen)] hover:underline underline-offset-2"
                      >
                        {selected.deadline_provision_id} ↑
                      </a>
                    ) : deadlineRef?.source_url ? (
                      <a
                        href={deadlineRef.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 rounded-[2px] border border-[var(--pen)] bg-[var(--paper-warm)] px-1.5 py-0.5 font-mono text-[10px] font-medium text-[var(--pen)] hover:underline underline-offset-2"
                      >
                        {selected.deadline_provision_id}
                        <ExternalLink
                          className="h-2.5 w-2.5"
                          aria-hidden="true"
                        />
                      </a>
                    ) : (
                      <Badge
                        variant="outline"
                        className="font-mono text-[10px]"
                      >
                        {selected.deadline_provision_id}
                      </Badge>
                    ))}
                </span>
              )}
              {selected.cost_note && (
                <span>
                  <strong className="font-medium text-[var(--ink-muted)]">
                    Cost:
                  </strong>{" "}
                  <RichRefText
                    text={selected.cost_note}
                    numberById={numberById}
                    footnotes={footnotes}
                  />
                </span>
              )}
            </div>
          )}

          <CardFootnotes footnotes={footnotes} />
        </div>
      </CardContent>
    </Card>
  );
}
