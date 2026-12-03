"use client";

import { Card, CardContent } from "@/components/ui/card";
import {
  CardFootnotes,
  collectCardFootnotes,
  RichRefText,
} from "@/components/finding/RichRefText";
import type { Guidance, GuidanceReference, LawRef } from "@/lib/api/types";

type SignedStatus = "not_yet" | "already_signed" | "unsure";

const OPTIONS: { value: SignedStatus; label: string }[] = [
  { value: "not_yet", label: "Not yet" },
  { value: "already_signed", label: "Yes, I've paid" },
  { value: "unsure", label: "Not sure" },
];

export function IfSignedSection({
  signed,
  onSignedChange,
  ifSigned,
  beforeSigning,
  references = [],
  laws = [],
  loading,
}: {
  signed: SignedStatus;
  onSignedChange: (value: SignedStatus) => void;
  ifSigned: Guidance["if_signed"] | undefined;
  beforeSigning?: string[];
  references?: GuidanceReference[];
  laws?: LawRef[];
  loading: boolean;
}) {
  const showBeforeSigning =
    (signed === "not_yet" || signed === "unsure") &&
    Boolean(beforeSigning && beforeSigning.length > 0);

  const { numberById, footnotes } = collectCardFootnotes(
    [
      ...(showBeforeSigning && beforeSigning ? beforeSigning : []),
      ifSigned?.can_be_avoided,
      ...(ifSigned?.immediate_steps ?? []),
      ...(ifSigned?.evidence_to_keep ?? []),
    ],
    references,
    laws
  );

  return (
    <section aria-labelledby="if-signed-heading" className="space-y-3">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <span id="if-signed-heading" className="label-caps">
          HAVE YOU ALREADY SIGNED?
        </span>

        <div role="group" aria-label="Agreement status" className="inline-flex">
          {OPTIONS.map((opt) => {
            const active = signed === opt.value;
            return (
              <button
                key={opt.value}
                type="button"
                aria-pressed={active}
                onClick={() => onSignedChange(opt.value)}
                className={`px-4 py-2 text-[13px] border transition-colors cursor-pointer ${
                  active
                    ? "border-[var(--ink)] bg-[var(--ink)] font-semibold text-[var(--paper)]"
                    : "border-[var(--rule)] bg-[var(--paper-muted)] font-medium text-[var(--ink-muted)] hover:text-[var(--ink)]"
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
            <p className="text-sm text-[var(--ink-muted)]">
              Loading tailored steps…
            </p>
          ) : (
            <>
              {showBeforeSigning && beforeSigning && (
                <div className="border border-[var(--rule)] bg-[var(--paper-warm)] p-4 space-y-2">
                  <span className="label-caps block">BEFORE YOU SIGN</span>
                  <ul className="space-y-1.5 text-sm text-[var(--ink)]">
                    {beforeSigning.map((item, i) => (
                      <li
                        key={i}
                        className="flex items-start gap-2.5 leading-relaxed"
                      >
                        <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[var(--pen)]" />
                        <span>
                          <RichRefText
                            text={item}
                            numberById={numberById}
                            footnotes={footnotes}
                          />
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {ifSigned.can_be_avoided && (
                <div className="border border-[var(--rule)] bg-[var(--paper-warm)] p-4">
                  <span className="label-caps block">HOW BINDING IS THIS</span>
                  <p className="mt-1.5 text-sm text-[var(--ink)] leading-relaxed">
                    <RichRefText
                      text={ifSigned.can_be_avoided}
                      numberById={numberById}
                      footnotes={footnotes}
                    />
                  </p>
                </div>
              )}

              <div className="grid gap-6 md:grid-cols-2">
                {ifSigned.immediate_steps &&
                  ifSigned.immediate_steps.length > 0 && (
                    <div>
                      <span className="label-caps block">IMMEDIATE STEPS</span>
                      <ul className="mt-2.5 space-y-2 text-sm text-[var(--ink-muted)]">
                        {ifSigned.immediate_steps.map((step, i) => (
                          <li
                            key={i}
                            className="flex items-start gap-2.5 leading-relaxed"
                          >
                            <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[var(--pen)]" />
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
                    </div>
                  )}

                {ifSigned.evidence_to_keep &&
                  ifSigned.evidence_to_keep.length > 0 && (
                    <div>
                      <span className="label-caps block">EVIDENCE TO KEEP</span>
                      <ul className="mt-2.5 space-y-2 text-sm text-[var(--ink-muted)]">
                        {ifSigned.evidence_to_keep.map((item, i) => (
                          <li
                            key={i}
                            className="flex items-start gap-2.5 leading-relaxed"
                          >
                            <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[var(--ink)]" />
                            <span>
                              <RichRefText
                                text={item}
                                numberById={numberById}
                                footnotes={footnotes}
                              />
                            </span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
              </div>

              <CardFootnotes footnotes={footnotes} />
            </>
          )}
        </CardContent>
      </Card>
    </section>
  );
}
