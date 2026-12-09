"use client";

import * as React from "react";
import { ArrowLeft, ArrowRight, Loader2, Trash2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import type { MissingField, RemedyWanted } from "@/lib/api/types";
import { cn } from "@/lib/utils";

const REMEDY_OPTIONS: { id: RemedyWanted; label: string }[] = [
  { id: "refund", label: "Refund of amount paid" },
  { id: "cancel_subscription", label: "Cancel the subscription / stop renewals" },
  { id: "void_unfair_terms", label: "Remove or void the unfair clause" },
  { id: "stop_practice", label: "Stop the unfair practice" },
  { id: "fix_service", label: "Fix or deliver the promised service" },
  { id: "compensation", label: "Compensation for loss or harassment" },
];

const TEXTAREA_FIELDS = new Set(["facts", "remedy_details", "documents"]);
const NUMBER_FIELDS = new Set(["amount_inr", "reply_within_days"]);
const TOP_LEVEL_MANAGED = new Set(["remedy_wanted", "claim_value_inr"]);

export function DraftStepDetails({
  draftTypeLabel,
  missingFields,
  fields,
  onFieldChange,
  signed,
  onSignedChange,
  claimValueInr,
  onClaimValueChange,
  remedyWanted,
  onToggleRemedy,
  allowBlanks,
  onAllowBlanksChange,
  showRephraseOption,
  rephraseFacts,
  onRephraseFactsChange,
  submitting,
  validationNotice,
  onBack,
  onClearDetails,
  onSubmit,
}: {
  draftTypeLabel: string;
  missingFields: MissingField[];
  fields: Record<string, string>;
  onFieldChange: (field: string, value: string) => void;
  signed: boolean;
  onSignedChange: (signed: boolean) => void;
  claimValueInr: string;
  onClaimValueChange: (val: string) => void;
  remedyWanted: RemedyWanted[];
  onToggleRemedy: (r: RemedyWanted) => void;
  allowBlanks: boolean;
  onAllowBlanksChange: (val: boolean) => void;
  showRephraseOption: boolean;
  rephraseFacts: boolean;
  onRephraseFactsChange: (val: boolean) => void;
  submitting: boolean;
  validationNotice: string | null;
  onBack: () => void;
  onClearDetails: () => void;
  onSubmit: (e: React.FormEvent) => void;
}) {
  const detailMissing = missingFields.filter(
    (m) => !TOP_LEVEL_MANAGED.has(m.field)
  );
  const claimField = missingFields.find((m) => m.field === "claim_value_inr");
  const remedyField = missingFields.find((m) => m.field === "remedy_wanted");

  return (
    <form onSubmit={onSubmit} className="space-y-6 max-w-2xl">
      <div className="paper-sheet border border-[var(--rule)] p-5 sm:p-7 space-y-6">
        <div className="flex flex-wrap items-start justify-between gap-3 border-b border-dashed border-[var(--rule)] pb-4">
          <div className="space-y-1">
            <span className="label-caps block">YOUR DETAILS</span>
            <h2 className="font-serif text-xl font-bold text-[var(--ink)]">
              {draftTypeLabel}
            </h2>
            <p className="text-xs text-[var(--ink-muted)]">
              Your details stay in this browser tab only — they are never saved
              on our server or put in URLs.
            </p>
          </div>

          <button
            type="button"
            onClick={onClearDetails}
            className="inline-flex items-center gap-1 text-xs font-medium text-[var(--ink-muted)] underline underline-offset-4 hover:text-[var(--pen)] cursor-pointer"
          >
            <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
            Clear my details
          </button>
        </div>

        {validationNotice && (
          <div
            role="alert"
            className="rounded-[2px] border border-dashed border-[var(--pen)] bg-[var(--paper-warm)] p-4 text-sm text-[var(--pen)]"
          >
            {validationNotice}
          </div>
        )}

        {/* Dynamic backend-requested missing_fields */}
        {detailMissing.length > 0 && (
          <div className="space-y-4">
            {detailMissing.map((mf) => {
              const inputId = `draft-field-${mf.field}`;
              const val = fields[mf.field] ?? "";
              const isTextarea = TEXTAREA_FIELDS.has(mf.field);
              const isNumber = NUMBER_FIELDS.has(mf.field);
              return (
                <div key={mf.field} className="space-y-1.5">
                  <label
                    htmlFor={inputId}
                    className="block text-sm font-medium text-[var(--ink)]"
                  >
                    {mf.question}
                  </label>
                  {isTextarea ? (
                    <Textarea
                      id={inputId}
                      name={mf.field}
                      rows={3}
                      value={val}
                      onChange={(e) => onFieldChange(mf.field, e.target.value)}
                      className="min-h-[88px]"
                    />
                  ) : (
                    <Input
                      id={inputId}
                      name={mf.field}
                      type={
                        isNumber
                          ? "number"
                          : mf.field === "user_email"
                            ? "email"
                            : "text"
                      }
                      min={mf.field === "reply_within_days" ? 1 : 0}
                      max={mf.field === "reply_within_days" ? 365 : undefined}
                      value={val}
                      onChange={(e) => onFieldChange(mf.field, e.target.value)}
                    />
                  )}
                </div>
              );
            })}
          </div>
        )}

        {/* Signed yes/no */}
        <fieldset className="space-y-2 border-t border-dashed border-[var(--rule)] pt-4">
          <legend className="text-sm font-medium text-[var(--ink)]">
            Have you already signed or accepted this agreement?
          </legend>
          <div className="flex flex-wrap gap-2.5">
            {[
              { value: true, label: "Yes, already signed / accepted" },
              { value: false, label: "No, not yet" },
            ].map((opt) => {
              const active = signed === opt.value;
              return (
                <button
                  key={String(opt.value)}
                  type="button"
                  aria-pressed={active}
                  onClick={() => onSignedChange(opt.value)}
                  className={cn(
                    "rounded-[2px] border px-3.5 py-2 text-xs font-medium transition-colors cursor-pointer",
                    active
                      ? "border-[var(--pen)] bg-[var(--paper-warm)] text-[var(--pen)]"
                      : "border-[var(--rule)] bg-[var(--paper)] text-[var(--ink-muted)] hover:border-[var(--ink-muted)]"
                  )}
                >
                  {opt.label}
                </button>
              );
            })}
          </div>
        </fieldset>

        {/* Claim value INR */}
        <div className="space-y-1.5">
          <label
            htmlFor="draft-claim-value-inr"
            className="block text-sm font-medium text-[var(--ink)]"
          >
            {claimField
              ? claimField.question
              : "Disputed amount in INR (optional — used to pick the right Consumer Commission)"}
          </label>
          <Input
            id="draft-claim-value-inr"
            name="claim_value_inr"
            type="number"
            min={0}
            value={claimValueInr}
            onChange={(e) => onClaimValueChange(e.target.value)}
            className="max-w-xs"
          />
        </div>

        {/* Remedy wanted checkboxes */}
        <fieldset className="space-y-2.5 border-t border-dashed border-[var(--rule)] pt-4">
          <legend className="text-sm font-medium text-[var(--ink)]">
            {remedyField
              ? remedyField.question
              : "What are you asking the company or Commission to do?"}
          </legend>
          <div className="grid gap-2 sm:grid-cols-2">
            {REMEDY_OPTIONS.map((opt) => {
              const checked = remedyWanted.includes(opt.id);
              return (
                <label
                  key={opt.id}
                  className={cn(
                    "flex items-center gap-2.5 rounded-[2px] border px-3 py-2 text-xs cursor-pointer transition-colors",
                    checked
                      ? "border-[var(--pen)] bg-[var(--paper-warm)] text-[var(--ink)]"
                      : "border-[var(--rule)] bg-[var(--paper)] text-[var(--ink-muted)] hover:border-[var(--ink-muted)]"
                  )}
                >
                  <input
                    type="checkbox"
                    checked={checked}
                    onChange={() => onToggleRemedy(opt.id)}
                    className="h-3.5 w-3.5 accent-[var(--pen)] cursor-pointer"
                  />
                  <span>{opt.label}</span>
                </label>
              );
            })}
          </div>
        </fieldset>

        {/* Allow blanks & optional AI rephrase checkboxes */}
        <div className="space-y-3 border-t border-dashed border-[var(--rule)] pt-4">
          <label className="flex items-start gap-2.5 text-sm text-[var(--ink)] cursor-pointer">
            <input
              id="draft-allow-blanks"
              type="checkbox"
              checked={allowBlanks}
              onChange={(e) => onAllowBlanksChange(e.target.checked)}
              className="mt-1 h-4 w-4 accent-[var(--pen)] cursor-pointer"
            />
            <span>
              <strong className="font-medium">
                Draft with blanks for anything I skip
              </strong>
              <span className="block text-xs text-[var(--ink-muted)]">
                Leaves visible highlighted [PLACEHOLDERS] so you can fill them
                by hand later.
              </span>
            </span>
          </label>

          {showRephraseOption && (
            <label className="flex items-start gap-2.5 text-sm text-[var(--ink)] cursor-pointer">
              <input
                id="draft-rephrase-facts"
                type="checkbox"
                checked={rephraseFacts}
                onChange={(e) => onRephraseFactsChange(e.target.checked)}
                className="mt-1 h-4 w-4 accent-[var(--pen)] cursor-pointer"
              />
              <span>
                <strong className="font-medium">
                  Rephrase my facts in plain English
                </strong>
                <span className="block text-xs text-[var(--ink-muted)]">
                  Polishes only your facts paragraph — law sections are never
                  rewritten, and your original words are kept if any number,
                  name, or date would change.
                </span>
              </span>
            </label>
          )}
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <Button type="button" variant="outline" onClick={onBack}>
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          Back to document type
        </Button>

        <Button type="submit" disabled={submitting}>
          {submitting ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              Building your draft…
            </>
          ) : (
            <>
              Build draft
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </>
          )}
        </Button>
      </div>
    </form>
  );
}
