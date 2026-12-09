"use client";

import * as React from "react";
import { ArrowRight, Check, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { SeverityBadge } from "@/components/layout/SeverityBadge";
import type { DraftType, Finding } from "@/lib/api/types";
import { cn } from "@/lib/utils";

export const READY_DRAFT_CARDS: {
  id: DraftType;
  title: string;
  description: string;
  stepTag: string;
}[] = [
  {
    id: "grievance_officer_complaint",
    title: "Grievance officer complaint",
    description: "First step: write to the company's grievance officer.",
    stepTag: "STEP 1 · INTERNAL",
  },
  {
    id: "legal_notice",
    title: "Legal notice",
    description: "Formal warning before filing a case.",
    stepTag: "STEP 2 · FORMAL",
  },
  {
    id: "consumer_complaint",
    title: "Consumer complaint",
    description: "File with the Consumer Commission.",
    stepTag: "STEP 3 · COMMISSION",
  },
];

export function DraftStepChoose({
  availableTypes,
  selectedType,
  onSelectType,
  findings,
  selectedFindingIds,
  onToggleFinding,
  submitting,
  error,
  onContinue,
}: {
  availableTypes: DraftType[];
  selectedType: DraftType;
  onSelectType: (t: DraftType) => void;
  findings: Finding[];
  selectedFindingIds: string[];
  onToggleFinding: (id: string) => void;
  submitting: boolean;
  error: string | null;
  onContinue: () => void;
}) {
  const visibleCards = READY_DRAFT_CARDS.filter((c) =>
    availableTypes.includes(c.id)
  );

  return (
    <div className="space-y-8">
      {/* Document type cards */}
      <section aria-labelledby="choose-type-heading" className="space-y-3">
        <span id="choose-type-heading" className="label-caps block">
          1. CHOOSE A DOCUMENT
        </span>
        {visibleCards.length === 0 ? (
          <div className="rounded-[2px] border border-dashed border-[var(--rule)] bg-[var(--paper-warm)] p-6 text-sm text-[var(--ink-muted)]">
            No draft types are currently ready on this server.
          </div>
        ) : (
          <div
            role="radiogroup"
            aria-labelledby="choose-type-heading"
            className="grid gap-4 md:grid-cols-3"
          >
            {visibleCards.map((card) => {
              const isSelected = selectedType === card.id;
              return (
                <button
                  key={card.id}
                  type="button"
                  role="radio"
                  aria-checked={isSelected}
                  data-draft-type={card.id}
                  onClick={() => onSelectType(card.id)}
                  className={cn(
                    "paper-card relative flex flex-col justify-between border p-5 pt-6 text-left transition-colors cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--pen)]",
                    isSelected
                      ? "border-[var(--pen)] bg-[var(--paper-warm)] ring-1 ring-[var(--pen)]"
                      : "border-[var(--rule)] bg-[var(--paper)] hover:border-[var(--ink-muted)]"
                  )}
                >
                  <span
                    aria-hidden="true"
                    className="absolute left-5 -top-2 h-3.5 w-10 rounded-[2px] bg-[var(--tape)]"
                  />
                  <div className="space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <span className="label-caps text-[10px]">
                        {card.stepTag}
                      </span>
                      <span
                        aria-hidden="true"
                        className={cn(
                          "flex h-5 w-5 items-center justify-center rounded-full border",
                          isSelected
                            ? "border-[var(--pen)] bg-[var(--pen)] text-white"
                            : "border-[var(--rule)] bg-transparent"
                        )}
                      >
                        {isSelected && <Check className="h-3 w-3" />}
                      </span>
                    </div>
                    <h2 className="font-serif text-lg font-bold text-[var(--ink)] leading-snug">
                      {card.title}
                    </h2>
                    <p className="text-sm leading-relaxed text-[var(--ink-muted)]">
                      {card.description}
                    </p>
                  </div>
                </button>
              );
            })}
          </div>
        )}
      </section>

      {/* Select findings from report */}
      <section aria-labelledby="choose-findings-heading" className="space-y-3">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <span id="choose-findings-heading" className="label-caps block">
            2. CLAUSES TO INCLUDE ({selectedFindingIds.length} SELECTED)
          </span>
          <span className="text-xs text-[var(--ink-faint)]">
            Pick one or more marked clauses from your report.
          </span>
        </div>

        <div className="paper-sheet divide-y divide-dashed divide-[var(--rule)] border border-[var(--rule)]">
          {findings.map((f) => {
            const checked = selectedFindingIds.includes(f.finding_id);
            const isOnlyChecked = checked && selectedFindingIds.length === 1;
            return (
              <label
                key={f.finding_id}
                className={cn(
                  "flex items-start gap-3.5 p-4 cursor-pointer transition-colors",
                  checked ? "bg-[var(--paper-warm)]/60" : "hover:bg-[var(--paper-muted)]/50"
                )}
              >
                <input
                  type="checkbox"
                  checked={checked}
                  disabled={isOnlyChecked}
                  onChange={() => onToggleFinding(f.finding_id)}
                  className="mt-1 h-4 w-4 accent-[var(--pen)] cursor-pointer disabled:cursor-not-allowed"
                />
                <div className="min-w-0 flex-1 space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-serif text-sm font-bold text-[var(--ink)]">
                      {f.title}
                    </span>
                    <SeverityBadge severity={f.severity} />
                  </div>
                  <p className="text-xs text-[var(--ink-muted)] line-clamp-2 leading-relaxed">
                    &ldquo;{f.quote}&rdquo;
                  </p>
                </div>
              </label>
            );
          })}
        </div>
      </section>

      {error && (
        <div
          role="alert"
          className="rounded-[2px] border border-[var(--pen)] bg-[var(--paper-warm)] p-4 text-sm text-[var(--pen)]"
        >
          {error}
        </div>
      )}

      <div className="flex items-center justify-end">
        <Button
          type="button"
          onClick={onContinue}
          disabled={
            submitting ||
            visibleCards.length === 0 ||
            selectedFindingIds.length === 0
          }
        >
          {submitting ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              Checking required details…
            </>
          ) : (
            <>
              Continue to your details
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </>
          )}
        </Button>
      </div>
    </div>
  );
}
