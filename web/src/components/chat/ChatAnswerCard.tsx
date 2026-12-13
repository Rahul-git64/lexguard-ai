"use client";

import * as React from "react";
import Link from "next/link";
import { ExternalLink } from "lucide-react";
import {
  LLM_API_PROVIDERS,
  type ChatCitation,
  type ChatMetadata,
  type ChatRefusedReason,
  type LlmApiProvider,
} from "@/lib/api/types";
import type { StoredChatEntry } from "@/lib/storage";
import { cn } from "@/lib/utils";

function renderInlineBold(text: string): React.ReactNode[] {
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((part, i) => {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      return (
        <strong key={i} className="font-semibold text-[var(--ink)]">
          {part.slice(2, -2)}
        </strong>
      );
    }
    return <React.Fragment key={i}>{part}</React.Fragment>;
  });
}

function renderMarkdownAnswer(text: string): React.ReactNode {
  const blocks = text.split(/\n{2,}/);
  return (
    <div className="space-y-3 font-serif text-[14.5px] leading-[1.8] text-[var(--ink)]">
      {blocks.map((block, bIdx) => {
        const lines = block.split("\n").filter((l) => l.trim().length > 0);
        if (lines.length === 0) return null;

        const allBullets = lines.every((l) => /^\s*[-*•]\s+/.test(l));
        if (allBullets) {
          return (
            <ul key={bIdx} className="space-y-1.5 pl-4 list-disc">
              {lines.map((ln, lIdx) => (
                <li key={lIdx} className="leading-relaxed">
                  {renderInlineBold(ln.replace(/^\s*[-*•]\s+/, ""))}
                </li>
              ))}
            </ul>
          );
        }

        return (
          <p key={bIdx} className="whitespace-pre-wrap">
            {renderInlineBold(block)}
          </p>
        );
      })}
    </div>
  );
}

function getModeStamp(metadata?: ChatMetadata): {
  label: string;
  classes: string;
} | null {
  const mode = metadata?.mode;
  if (!mode || mode === "none") return null;
  if (mode === "retrieval_only") {
    return {
      label: "Sources only",
      classes: "border-[var(--ink-faint)] text-[var(--ink-muted)]",
    };
  }
  if (mode === "llm_local") {
    return {
      label: "AI · private",
      classes: "border-[var(--green-ink)] text-[var(--green-ink)]",
    };
  }
  if (mode === "llm_api") {
    const provKey = metadata?.provider as LlmApiProvider | undefined;
    const provName =
      (provKey && LLM_API_PROVIDERS[provKey]?.name) ||
      metadata?.provider ||
      "hosted";
    return {
      label: `AI · ${provName}`,
      classes: "border-[var(--pen)] text-[var(--pen)]",
    };
  }
  return null;
}

const REFUSAL_STAMPS: Record<
  ChatRefusedReason,
  { label: string; helper: string; classes: string }
> = {
  unlawful_request: {
    label: "We can't help with that",
    helper: "We can only explain lawful consumer options.",
    classes: "border-[var(--pen)] text-[var(--pen)] bg-[var(--paper)]",
  },
  off_topic: {
    label: "Ask about your document",
    helper: "This chat answers questions about the contract you uploaded.",
    classes: "border-[var(--amber-ink)] text-[var(--amber-text)] bg-[var(--amber-bg)]",
  },
  no_question: {
    label: "Type a question to begin",
    helper: "Ask about a clause, cancellation, fees, or where to complain.",
    classes: "border-[var(--rule)] text-[var(--ink-muted)] bg-[var(--paper)]",
  },
};

const KIND_LABELS: Record<ChatCitation["kind"], string> = {
  clause: "Your document",
  statute: "Law",
  case: "Case",
  forum: "Forum",
};

function normalizeNoteText(s: string): string {
  return s
    .trim()
    .replace(/^[_*]+|[_*]+$/g, "")
    .replace(/\s+/g, " ")
    .toLowerCase();
}

function stripDuplicateNotesAndDisclaimer(
  raw: string,
  notes: string[],
  hasDisclaimerBelow: boolean
): string {
  const noteSet = new Set(notes.map(normalizeNoteText).filter(Boolean));
  const lines = raw.split(/\r?\n/);
  const kept = lines.filter((line) => {
    const norm = normalizeNoteText(line);
    if (!norm) return true;
    if (noteSet.has(norm)) return false;
    if (/^\d+\s+sentence\(s\)\s+removed/i.test(norm) && noteSet.size > 0) {
      return false;
    }
    if (hasDisclaimerBelow && /^not legal advice\.?$/i.test(norm)) {
      return false;
    }
    return true;
  });
  return kept
    .join("\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

export function ChatAnswerCard({
  msg,
  reportId,
  onInspectCitation,
}: {
  msg: StoredChatEntry;
  reportId: string;
  onInspectCitation: (cit: ChatCitation) => void;
}) {
  const modeStamp = getModeStamp(msg.metadata);
  const refusal = msg.refused_reason ? REFUSAL_STAMPS[msg.refused_reason] : null;
  const citations = msg.citations ?? [];
  const notes = msg.notes ?? [];
  const cleanedContent = stripDuplicateNotesAndDisclaimer(
    msg.content,
    notes,
    Boolean(msg.disclaimer)
  );

  return (
    <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_210px] lg:items-start w-full">
      <div className="rounded-[2px] border border-[var(--rule)] border-t-[12px] border-t-[var(--paper-tab)] bg-[var(--paper-warm)] p-4 sm:p-5 space-y-3.5 text-[var(--ink)]">
        {/* Top stamps row */}
        {(modeStamp || refusal) && (
          <div className="flex flex-wrap items-center gap-2">
            {refusal && (
              <span
                data-refusal-stamp={msg.refused_reason}
                className={cn(
                  "inline-flex items-center rounded-[2px] border-2 px-2 py-0.5 text-[10px] font-bold uppercase tracking-[0.09em]",
                  refusal.classes
                )}
              >
                {refusal.label}
              </span>
            )}
            {modeStamp && (
              <span
                data-mode-stamp={msg.metadata?.mode}
                className={cn(
                  "inline-flex items-center rounded-[2px] border bg-[var(--paper)] px-2 py-0.5 text-[10px] font-semibold uppercase tracking-[0.08em]",
                  modeStamp.classes
                )}
              >
                {modeStamp.label}
              </span>
            )}
          </div>
        )}

        {msg.grounded === false && !refusal && (
          <div className="border border-dashed border-[var(--amber-ink)] bg-[var(--amber-bg)] p-2.5 text-xs text-[var(--amber-text)]">
            <strong>Couldn&apos;t find support for this</strong> in your
            contract clauses or our legal library.
          </div>
        )}

        {/* Answer markdown + inline superscript footnote pointers */}
        <div>
          {renderMarkdownAnswer(cleanedContent)}
          {citations.length > 0 && (
            <div className="mt-1.5 flex flex-wrap items-center gap-1 text-xs text-[var(--ink-faint)]">
              <span className="font-sans text-[11px]">Sources:</span>
              {citations.map((cit, i) => (
                <sup
                  key={`${cit.kind}-${cit.ref_id}-${i}`}
                  className="font-sans text-[11px] font-semibold text-[var(--pen)]"
                >
                  <button
                    type="button"
                    onClick={() => onInspectCitation(cit)}
                    aria-label={`Inspect footnote ${i + 1}: ${cit.kind} ${cit.ref_id}`}
                    className="cursor-pointer hover:underline px-0.5"
                  >
                    {i + 1}
                  </button>
                </sup>
              ))}
            </div>
          )}
        </div>

        {/* Footnotes list — matches finding & drafter page style */}
        {citations.length > 0 && (
          <ol
            data-chat-footnotes
            className="space-y-1.5 border-t border-dashed border-[var(--rule)] pt-3 text-xs text-[var(--ink-faint)]"
          >
            {citations.map((cit, i) => {
              const isCase = cit.kind === "case";
              const isLawOrForum = cit.kind === "statute" || cit.kind === "forum";
              return (
                <li
                  key={`${cit.kind}-${cit.ref_id}-${i}`}
                  className="flex flex-wrap items-center gap-x-2 gap-y-1 leading-snug"
                >
                  <span className="font-semibold text-[var(--pen)]">
                    {i + 1}.
                  </span>
                  <span className="text-[var(--ink-muted)]">
                    {KIND_LABELS[cit.kind]} ·{" "}
                    <span className="font-mono text-[11px]">{cit.ref_id}</span>
                  </span>

                  {isCase && (
                    <span className="rounded-[2px] border border-[var(--green-ink)] px-1.5 py-0.5 text-[9px] font-semibold uppercase tracking-[0.1em] text-[var(--green-ink)]">
                      CHECKED BY TEAM
                    </span>
                  )}
                  {isLawOrForum && (
                    <span className="rounded-[2px] border border-[var(--amber-ink)] px-1.5 py-0.5 text-[9px] font-semibold uppercase tracking-[0.1em] text-[var(--amber-ink)]">
                      PENDING CHECK
                    </span>
                  )}

                  {isCase ? (
                    <Link
                      href={`/cases/${encodeURIComponent(cit.ref_id)}?fromReport=${encodeURIComponent(reportId)}`}
                      className="font-medium text-[var(--pen)] underline underline-offset-2 hover:text-[var(--pen-hover)]"
                    >
                      View case
                    </Link>
                  ) : cit.source_url ? (
                    <a
                      href={cit.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-0.5 font-medium text-[var(--pen)] underline underline-offset-2 hover:text-[var(--pen-hover)]"
                    >
                      Source
                      <ExternalLink
                        className="h-2.5 w-2.5"
                        aria-hidden="true"
                      />
                    </a>
                  ) : (
                    <button
                      type="button"
                      onClick={() => onInspectCitation(cit)}
                      className="font-medium text-[var(--pen)] underline underline-offset-2 hover:text-[var(--pen-hover)] cursor-pointer"
                    >
                      View quote
                    </button>
                  )}
                </li>
              );
            })}
          </ol>
        )}

        {msg.disclaimer && (
          <p className="border-t border-dashed border-[var(--rule)] pt-2.5 text-[11px] text-[var(--ink-faint)]">
            {msg.disclaimer}
          </p>
        )}
      </div>

      {/* Caveat margin notes */}
      {notes.length > 0 && (
        <aside aria-label="Answer notes" className="space-y-2 lg:pt-2">
          {notes.map((n, idx) => (
            <p
              key={idx}
              className="border-l-2 border-dashed border-[var(--pen)] pl-2.5 font-hand text-[19px] leading-[1.2] text-[var(--pen)]"
            >
              {n}
            </p>
          ))}
        </aside>
      )}
    </div>
  );
}
