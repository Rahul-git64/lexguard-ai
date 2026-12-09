"use client";

import * as React from "react";
import {
  Check,
  Copy,
  FileDown,
  Loader2,
  Pencil,
  Printer,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  CardFootnotes,
  type ResolvedFootnote,
} from "@/components/finding/RichRefText";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { downloadDraftDocx } from "@/lib/api/client";
import type {
  DraftRequest,
  DraftResponse,
  MissingField,
} from "@/lib/api/types";

function renderWithHighlightedPlaceholders(text: string): React.ReactNode[] {
  const parts = text.split(/(\[[A-Z0-9 _/'.,-]+\])/g);
  return parts.map((part, idx) => {
    if (/^\[[A-Z0-9 _/'.,-]+\]$/.test(part)) {
      return (
        <mark
          key={idx}
          className="rounded-[2px] border-b-2 border-[var(--amber-ink)] bg-[var(--amber-bg)] px-1.5 py-0.5 font-sans text-xs font-semibold text-[var(--ink)]"
        >
          {part}
        </mark>
      );
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
}

function buildDraftFootnotes(draft: DraftResponse): {
  numberById: Map<string, number>;
  footnotes: ResolvedFootnote[];
} {
  const pendingSet = new Set(draft.metadata?.pending_check ?? []);
  const citationMap = new Map(draft.citations.map((c) => [c.statute_id, c]));

  const numberById = new Map<string, number>();
  const footnotes: ResolvedFootnote[] = [];

  const register = (id: string) => {
    if (numberById.has(id)) return;
    const law = citationMap.get(id);
    const num = footnotes.length + 1;
    numberById.set(id, num);
    footnotes.push({
      num,
      id,
      title: law ? `${law.name} — ${law.provision}` : id,
      source_url: law?.source_url,
      verified: pendingSet.has(id) ? "pending" : law?.verified,
    });
  };

  for (const sec of draft.sections ?? []) {
    for (const cid of sec.citation_ids ?? []) {
      register(cid);
    }
  }
  for (const law of draft.citations) {
    register(law.statute_id);
  }

  return { numberById, footnotes };
}

export function DraftLetterView({
  draft,
  draftRequest,
  onEditDetails,
}: {
  draft: DraftResponse;
  draftRequest: DraftRequest;
  onEditDetails: () => void;
}) {
  const [copied, setCopied] = React.useState(false);
  const [downloadingDocx, setDownloadingDocx] = React.useState(false);
  const [docxError, setDocxError] = React.useState<{
    message: string;
    missingFields?: MissingField[];
  } | null>(null);

  const { numberById, footnotes } = React.useMemo(
    () => buildDraftFootnotes(draft),
    [draft]
  );

  const footnoteByNum = React.useMemo(() => {
    const map = new Map<number, ResolvedFootnote>();
    for (const fn of footnotes) map.set(fn.num, fn);
    return map;
  }, [footnotes]);

  const sections = draft.sections ?? [];
  const warnings = draft.warnings ?? [];
  const disclaimerText =
    draft.disclaimer?.trim() || "Not legal advice — review before sending.";

  async function handleCopy() {
    await navigator.clipboard.writeText(draft.body_markdown);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  async function handleDownloadWord() {
    setDownloadingDocx(true);
    setDocxError(null);
    try {
      const result = await downloadDraftDocx(draftRequest);
      if (result.ok) {
        const url = URL.createObjectURL(result.blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = result.filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
      } else if ("missing_fields" in result) {
        setDocxError({
          message: result.message,
          missingFields: result.missing_fields,
        });
      } else {
        setDocxError({ message: result.message });
      }
    } finally {
      setDownloadingDocx(false);
    }
  }

  return (
    <div className="space-y-5">
      {/* Top action bar (hidden in print) */}
      <div className="flex flex-wrap items-center justify-between gap-3 print:hidden">
        <div className="flex flex-wrap items-center gap-2">
          {draft.stub && <SampleDataBadge />}
          <Button type="button" variant="outline" size="sm" onClick={onEditDetails}>
            <Pencil className="h-3.5 w-3.5" aria-hidden="true" />
            Edit details
          </Button>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Button
            type="button"
            size="sm"
            onClick={handleDownloadWord}
            disabled={downloadingDocx}
          >
            {downloadingDocx ? (
              <>
                <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
                Building Word file…
              </>
            ) : (
              <>
                <FileDown className="h-3.5 w-3.5" aria-hidden="true" />
                Download Word
              </>
            )}
          </Button>
          <Button type="button" variant="outline" size="sm" onClick={handleCopy}>
            {copied ? (
              <>
                <Check className="h-3.5 w-3.5" aria-hidden="true" />
                Copied
              </>
            ) : (
              <>
                <Copy className="h-3.5 w-3.5" aria-hidden="true" />
                Copy text
              </>
            )}
          </Button>
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={() => window.print()}
          >
            <Printer className="h-3.5 w-3.5" aria-hidden="true" />
            Print
          </Button>
        </div>
      </div>

      {docxError && (
        <div
          role="alert"
          className="rounded-[2px] border border-dashed border-[var(--pen)] bg-[var(--paper-warm)] p-4 text-sm text-[var(--pen)] space-y-2 print:hidden"
        >
          <p className="font-medium">{docxError.message}</p>
          {docxError.missingFields && docxError.missingFields.length > 0 && (
            <ul className="list-disc pl-5 text-xs space-y-1 text-[var(--ink)]">
              {docxError.missingFields.map((mf) => (
                <li key={mf.field}>{mf.question}</li>
              ))}
            </ul>
          )}
        </div>
      )}

      {/* Paper letter + right-hand margin notes */}
      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_240px] lg:items-start">
        <article className="paper-sheet relative border border-[var(--rule)] p-6 pt-8 sm:p-10 space-y-6 print:border-0 print:p-0 print:shadow-none">
          <span
            aria-hidden="true"
            className="absolute left-8 -top-2.5 h-4 w-12 rounded-[2px] bg-[var(--tape)] print:hidden"
          />

          <header className="space-y-2 border-b border-[var(--rule)] pb-4">
            <h2 className="font-serif text-xl font-bold text-[var(--ink)] sm:text-2xl leading-snug">
              {draft.title}
            </h2>
            {draft.placeholders.length > 0 && (
              <p className="text-xs text-[var(--amber-text)]">
                {draft.placeholders.length} highlighted blank
                {draft.placeholders.length === 1 ? "" : "s"} to fill before
                sending.
              </p>
            )}
          </header>

          {sections.length > 0 ? (
            <div className="space-y-5">
              {sections.map((sec, idx) => {
                const nums = (sec.citation_ids ?? [])
                  .map((id) => numberById.get(id))
                  .filter((n): n is number => n !== undefined);
                return (
                  <section
                    key={`${sec.heading}-${idx}`}
                    data-draft-section={sec.heading}
                    className="space-y-1.5"
                  >
                    <h3 className="font-sans text-xs font-semibold uppercase tracking-[0.1em] text-[var(--ink-muted)]">
                      {sec.heading}
                      {nums.length > 0 && (
                        <span className="ml-1">
                          {nums.map((num) => {
                            const fn = footnoteByNum.get(num);
                            return (
                              <sup
                                key={num}
                                className="ml-0.5 font-sans text-[11px] font-semibold text-[var(--pen)]"
                              >
                                {fn?.source_url ? (
                                  <a
                                    href={fn.source_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    title={fn.title}
                                    aria-label={`Source ${num}: ${fn.title}`}
                                    className="hover:underline px-0.5"
                                  >
                                    {num}
                                  </a>
                                ) : (
                                  num
                                )}
                              </sup>
                            );
                          })}
                        </span>
                      )}
                    </h3>
                    <div className="font-serif text-[14.5px] leading-[1.85] text-[var(--ink)] whitespace-pre-wrap">
                      {renderWithHighlightedPlaceholders(sec.body)}
                    </div>
                  </section>
                );
              })}
            </div>
          ) : (
            <div className="font-serif text-[14.5px] leading-[1.85] text-[var(--ink)] whitespace-pre-wrap">
              {renderWithHighlightedPlaceholders(draft.body_markdown)}
            </div>
          )}

          {/* Footnotes list — identical style to finding page */}
          {footnotes.length > 0 && (
            <div id="draft-footnotes" className="pt-2">
              <span className="label-caps mb-2 block">LEGAL REFERENCES</span>
              <CardFootnotes footnotes={footnotes} />
            </div>
          )}

          {/* Single disclaimer */}
          <p className="border-t border-dashed border-[var(--rule)] pt-4 text-xs font-medium text-[var(--ink-muted)]">
            {disclaimerText}
          </p>
        </article>

        {/* Margin notes (warnings) */}
        {warnings.length > 0 && (
          <aside
            aria-label="Draft review notes"
            className="space-y-4 lg:pt-4 print:hidden"
          >
            <span className="label-caps block">MARGIN NOTES</span>
            <ul className="space-y-3">
              {warnings.map((w, i) => (
                <li
                  key={i}
                  className="border-l-2 border-dashed border-[var(--pen)] pl-3 font-hand text-[20px] leading-[1.2] text-[var(--pen)]"
                >
                  {w}
                </li>
              ))}
            </ul>
          </aside>
        )}
      </div>
    </div>
  );
}
