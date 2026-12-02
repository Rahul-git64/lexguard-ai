"use client";

import * as React from "react";
import { Check, Copy, Download, FileDown } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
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
          className="rounded bg-[var(--risk-medium-bg)] px-1.5 py-0.5 font-mono text-xs font-semibold text-[var(--risk-medium-ink)] border border-[var(--risk-medium-border)]"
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
      <Card>
        <CardHeader className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between border-b border-border/70 pb-4">
          <CardTitle className="font-heading text-xl">{draft.title}</CardTitle>
          <div className="flex flex-wrap gap-2">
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
        </CardHeader>

        <CardContent className="pt-5 space-y-5">
          {draft.placeholders.length > 0 && (
            <div className="rounded-lg border border-[var(--risk-medium-border)] bg-[var(--risk-medium-bg)]/60 p-3.5">
              <p className="text-xs font-semibold text-[var(--risk-medium-ink)] mb-2">
                Fields to fill before sending ({draft.placeholders.length}):
              </p>
              <div className="flex flex-wrap gap-1.5">
                {draft.placeholders.map((ph, i) => (
                  <Badge
                    key={`${ph}-${i}`}
                    variant="outline"
                    className="font-mono text-[11px] bg-surface"
                  >
                    {ph}
                  </Badge>
                ))}
              </div>
            </div>
          )}

          <div className="rounded-xl border border-border bg-surface-muted/40 p-5 text-sm text-ink leading-relaxed whitespace-pre-wrap">
            {renderWithHighlightedPlaceholders(draft.body_markdown)}
          </div>

          <p className="text-xs text-ink-muted">{draft.disclaimer}</p>
        </CardContent>
      </Card>

      {draft.citations.length > 0 && (
        <section aria-labelledby="draft-citations-heading" className="space-y-3">
          <h2
            id="draft-citations-heading"
            className="font-heading text-lg font-semibold text-ink"
          >
            Legal References Cited in This Draft
          </h2>
          <div className="grid gap-3">
            {draft.citations.map((law) => (
              <LawRefCard key={law.statute_id} law={law} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
