"use client";

import { CheckSquare, ClipboardList, Shield } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import type { Guidance } from "@/lib/api/types";

type SignedStatus = "not_yet" | "already_signed" | "unsure";

const OPTIONS: { value: SignedStatus; label: string }[] = [
  { value: "not_yet", label: "Not yet agreed" },
  { value: "already_signed", label: "Already signed / paid" },
  { value: "unsure", label: "Not sure" },
];

export function IfSignedSection({
  signed,
  onSignedChange,
  ifSigned,
  loading,
}: {
  signed: SignedStatus;
  onSignedChange: (value: SignedStatus) => void;
  ifSigned: Guidance["if_signed"] | undefined;
  loading: boolean;
}) {
  return (
    <section aria-labelledby="if-signed-heading" className="space-y-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <h2
          id="if-signed-heading"
          className="font-heading text-xl font-semibold text-ink"
        >
          Have you already signed or agreed?
        </h2>

        <div
          role="group"
          aria-label="Agreement status"
          className="inline-flex flex-wrap gap-1 rounded-lg border border-border bg-surface-muted p-1"
        >
          {OPTIONS.map((opt) => {
            const active = signed === opt.value;
            return (
              <button
                key={opt.value}
                type="button"
                aria-pressed={active}
                onClick={() => onSignedChange(opt.value)}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors cursor-pointer ${
                  active
                    ? "bg-surface text-ink shadow-xs"
                    : "text-ink-muted hover:text-ink"
                }`}
              >
                {opt.label}
              </button>
            );
          })}
        </div>
      </div>

      <Card>
        <CardContent className="p-5 sm:p-6 space-y-5">
          {loading || !ifSigned ? (
            <p className="text-sm text-ink-muted">Loading tailored steps...</p>
          ) : (
            <>
              {ifSigned.can_be_avoided && (
                <div className="rounded-lg border border-accent/25 bg-accent-soft/60 p-4">
                  <div className="flex items-center gap-2 text-sm font-semibold text-accent">
                    <Shield className="h-4 w-4" aria-hidden="true" />
                    How binding is this clause?
                  </div>
                  <p className="mt-1.5 text-sm text-ink leading-relaxed">
                    {ifSigned.can_be_avoided}
                  </p>
                </div>
              )}

              <div className="grid gap-5 md:grid-cols-2">
                {ifSigned.immediate_steps && ifSigned.immediate_steps.length > 0 && (
                  <div>
                    <h3 className="flex items-center gap-2 text-sm font-semibold text-ink">
                      <CheckSquare
                        className="h-4 w-4 text-accent"
                        aria-hidden="true"
                      />
                      Immediate steps
                    </h3>
                    <ul className="mt-2.5 space-y-2 text-sm text-ink-muted">
                      {ifSigned.immediate_steps.map((step, i) => (
                        <li key={i} className="flex items-start gap-2 leading-relaxed">
                          <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />
                          <span>{step}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {ifSigned.evidence_to_keep && ifSigned.evidence_to_keep.length > 0 && (
                  <div>
                    <h3 className="flex items-center gap-2 text-sm font-semibold text-ink">
                      <ClipboardList
                        className="h-4 w-4 text-accent"
                        aria-hidden="true"
                      />
                      Evidence to keep
                    </h3>
                    <ul className="mt-2.5 space-y-2 text-sm text-ink-muted">
                      {ifSigned.evidence_to_keep.map((item, i) => (
                        <li key={i} className="flex items-start gap-2 leading-relaxed">
                          <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />
                          <span>{item}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </>
          )}
        </CardContent>
      </Card>
    </section>
  );
}
