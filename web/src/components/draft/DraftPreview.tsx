"use client";

import * as React from "react";
import { Check, Copy, Download, FileDown } from "lucide-react";
import { Button } from "@/components/ui/button";
import { LawRefCard } from "@/components/finding/LawRefCard";
import type { DraftResponse } from "@/lib/api/types";
import { downloadDocxFile, downloadTextFile } from "@/lib/docx";

function renderWithHighlightedPlaceholders(text: string): React.ReactNode[] {
  const parts = text.split(/(\[[A-Z0-9 _/'.-]+\])/g);
  return parts.map((part, idx) => {
    if (/^\[[A-Z0-9 _/'.-]+\]$/.test(part)) {
      return (
        <mark
          key={idx}
          className="border-b-2 border-[var(--pen)] bg-[var(--paper-warm)] px-1.5 py-0.5 font-sans text-xs font-semibold text-[var(--pen)]"
        >
          {part}
        </mark>
      );
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
}

export function DraftPreview({ draft }: { draft: DraftResponse }) {
  const [copied, setCopied] = React.useState(false);

  async function handleCopy() {
    await navigator.clipboard.writeText(
      `${draft.title}\n\n${draft.body_markdown}\n\n---\n${draft.disclaimer}`
    );
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  function handleDownloadTxt() {
    const slug = draft.title
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "");
    downloadTextFile(
      `${slug || "lexguard-draft"}.txt`,
      `${draft.title}\n\n${draft.body_markdown}\n\n---\n${draft.disclaimer}`
    );
  }

  async function handleDownloadDocx() {
    const slug = draft.title
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "");
    await downloadDocxFile(
      `${slug || "lexguard-draft"}.docx`,
      draft.title,
      draft.body_markdown,
      draft.disclaimer
    );
  }

  return (
    <div className="space-y-6">
      {/* Paper letter sheet */}
      <div className="paper-sheet border border-[var(--rule)] p-6 sm:p-9 space-y-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between border-b border-[var(--rule)] pb-4">
          <h2 className="font-serif text-xl font-bold text-[var(--ink)]">
            {draft.title}
          </h2>
          <div className="flex flex-wrap gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={handleCopy}
            >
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
              onClick={handleDownloadTxt}
            >
              <Download className="h-3.5 w-3.5" aria-hidden="true" />
              .txt
            </Button>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={handleDownloadDocx}
            >
              <FileDown className="h-3.5 w-3.5" aria-hidden="true" />
              .docx
            </Button>
          </div>
        </div>

        {draft.placeholders.length > 0 && (
          <div className="border border-dashed border-[var(--amber-ink)] bg-[var(--amber-bg)] p-3.5">
            <p className="text-xs font-semibold text-[var(--amber-text)] mb-2">
              Blanks to fill before sending ({draft.placeholders.length}):
            </p>
            <div className="flex flex-wrap gap-2">
              {draft.placeholders.map((ph, i) => (
                <span
                  key={`${ph}-${i}`}
                  className="border-b-2 border-[var(--pen)] bg-[var(--paper)] px-1.5 py-0.5 text-[11px] font-semibold text-[var(--pen)]"
                >
                  {ph}
                </span>
              ))}
            </div>
          </div>
        )}

        <div className="font-serif text-[14px] leading-[1.9] text-[var(--ink)] whitespace-pre-wrap">
          {renderWithHighlightedPlaceholders(draft.body_markdown)}
        </div>

        <p className="border-t border-dashed border-[var(--rule)] pt-3 text-xs text-[var(--ink-faint)]">
          {draft.disclaimer}
        </p>
      </div>

      {draft.citations.length > 0 && (
        <section aria-labelledby="draft-citations-heading" className="space-y-3">
          <span id="draft-citations-heading" className="label-caps block">
            LEGAL REFERENCES CITED
          </span>
          <div className="grid gap-3.5 md:grid-cols-2">
            {draft.citations.map((law) => (
              <LawRefCard key={law.statute_id} law={law} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
