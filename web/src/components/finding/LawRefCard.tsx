"use client";

import * as React from "react";
import { ExternalLink } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import type { LawRef } from "@/lib/api/types";
import { cn } from "@/lib/utils";

const VERIFIED_STAMP: Record<
  LawRef["verified"],
  { label: string; classes: string }
> = {
  checked_by_lawyer: {
    label: "VERIFIED BY LAWYER",
    classes: "border-[var(--green-ink)] text-[var(--green-ink)] -rotate-3",
  },
  checked_by_team: {
    label: "CHECKED BY TEAM",
    classes: "border-[var(--green-ink)] text-[var(--green-ink)] -rotate-3",
  },
  pending: {
    label: "PENDING CHECK",
    classes: "border-[var(--amber-ink)] text-[var(--amber-ink)] rotate-3",
  },
};

type LawRefWithOptionalQuote = LawRef & {
  quote?: string;
  source_quote?: string;
};

export function LawRefCard({ law }: { law: LawRef }) {
  const stamp = VERIFIED_STAMP[law.verified];
  const extended = law as LawRefWithOptionalQuote;
  const exactQuote = extended.source_quote || extended.quote || null;
  const [showExact, setShowExact] = React.useState(false);

  return (
    <Card id={`law-${law.statute_id}`} className="relative scroll-mt-24">
      <CardContent className="p-5 space-y-2.5">
        <div className="flex items-start justify-between gap-3">
          <div className="space-y-1 pr-2">
            <h3 className="font-serif text-[15px] font-bold text-[var(--ink)] leading-snug">
              {law.name}
            </h3>
            <p className="text-[13px] text-[var(--ink-faint)]">
              {law.provision}
            </p>
          </div>
          <span
            className={cn(
              "shrink-0 rounded-[2px] border-[1.5px] bg-[var(--paper)] px-1.5 py-0.5 text-[11px] font-semibold uppercase tracking-[0.12em]",
              stamp.classes
            )}
          >
            {stamp.label}
          </span>
        </div>

        <p className="text-sm leading-[1.6] text-[var(--ink-muted)]">
          {law.plain_english}
        </p>

        {exactQuote && (
          <div>
            <button
              type="button"
              onClick={() => setShowExact((v) => !v)}
              className="text-xs font-medium text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)] cursor-pointer"
            >
              {showExact ? "Hide the exact words" : "Show the exact words"}
            </button>
            {showExact && (
              <blockquote className="mt-2 border-y border-dashed border-[var(--rule)] bg-[var(--paper-warm)] px-3.5 py-2.5 font-serif text-[13px] leading-relaxed text-[var(--ink)]">
                &ldquo;{exactQuote}&rdquo;
              </blockquote>
            )}
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
          {law.source_url ? (
            <a
              href={law.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 text-[13px] font-medium text-[var(--pen)] underline underline-offset-4 hover:text-[var(--pen-hover)]"
            >
              Official source
              <ExternalLink className="h-3 w-3" aria-hidden="true" />
            </a>
          ) : (
            <span />
          )}
          <span className="font-mono text-[11px] text-[var(--ink-faint)]">
            {law.statute_id}
          </span>
        </div>
      </CardContent>
    </Card>
  );
}
