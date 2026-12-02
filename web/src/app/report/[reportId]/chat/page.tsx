"use client";

import * as React from "react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { Loader2, Send, Square, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input, Skeleton } from "@/components/ui/input";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { ReportNotFoundState } from "@/components/layout/ReportNotFoundState";
import { CitationDrawer } from "@/components/chat/CitationDrawer";
import { streamChatDocument } from "@/lib/api/client";
import type { ChatCitation, Finding } from "@/lib/api/types";
import { saveChatHistory, type StoredChatEntry } from "@/lib/storage";
import {
  useInitialChatHistory,
  useSessionReport,
  useStoredLlmMode,
} from "@/lib/useReportSession";

function renderMarkdownText(text: string): React.ReactNode[] {
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((part, i) => {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      return (
        <strong key={i} className="font-bold text-[var(--ink)]">
          {part.slice(2, -2)}
        </strong>
      );
    }
    return <React.Fragment key={i}>{part}</React.Fragment>;
  });
}

export default function ReportChatPage() {
  const params = useParams<{ reportId: string }>();
  const searchParams = useSearchParams();
  const router = useRouter();
  const reportId = params?.reportId ?? "";
  const findingParam = searchParams.get("finding");
  const initialQ = searchParams.get("q") ?? "";

  const report = useSessionReport(reportId);
  const initialHistory = useInitialChatHistory(reportId);
  const llmMode = useStoredLlmMode();
  const [messages, setMessages] =
    React.useState<StoredChatEntry[]>(initialHistory);
  const [input, setInput] = React.useState(initialQ);
  const [streamingText, setStreamingText] = React.useState("");
  const [isStreaming, setIsStreaming] = React.useState(false);
  const [streamError, setStreamError] = React.useState<string | null>(null);
  const [selectedCitation, setSelectedCitation] =
    React.useState<ChatCitation | null>(null);
  const abortRef = React.useRef<AbortController | null>(null);
  const bottomRef = React.useRef<HTMLDivElement | null>(null);
  const seqRef = React.useRef(0);

  const focusFinding: Finding | undefined = React.useMemo(() => {
    if (!report || !findingParam) return undefined;
    return report.findings.find((f) => f.finding_id === findingParam);
  }, [report, findingParam]);

  React.useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, streamingText]);

  if (report === undefined) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-24 w-full" />
        <Skeleton className="h-72 w-full" />
      </div>
    );
  }

  if (report === null) {
    return <ReportNotFoundState />;
  }

  const latestSuggestions =
    [...messages].reverse().find((m) => m.suggested_questions?.length)
      ?.suggested_questions ?? report.questions;

  async function sendQuestion(questionText: string) {
    const trimmed = questionText.trim();
    if (!trimmed || isStreaming || !report) return;

    setStreamError(null);
    seqRef.current += 1;
    const userEntry: StoredChatEntry = {
      id: `u-${seqRef.current}`,
      role: "user",
      content: trimmed,
    };

    const nextHistory = [...messages, userEntry];
    setMessages(nextHistory);
    saveChatHistory(report.report_id, nextHistory);
    setInput("");
    setStreamingText("");
    setIsStreaming(true);

    const controller = new AbortController();
    abortRef.current = controller;

    await streamChatDocument(
      {
        messages: nextHistory.map((m) => ({
          role: m.role,
          content: m.content,
        })),
        document: {
          clauses: (report.document?.clauses ?? []) as unknown as Record<
            string,
            never
          >[],
        },
        findings: report.findings,
        focus_finding_id: focusFinding?.finding_id,
        llm_mode: llmMode,
      },
      {
        signal: controller.signal,
        onToken: (chunk) => {
          setStreamingText((prev) => prev + chunk);
        },
        onFinal: (resp) => {
          seqRef.current += 1;
          const assistantEntry: StoredChatEntry = {
            id: `a-${seqRef.current}`,
            role: "assistant",
            content: resp.answer,
            citations: resp.citations,
            grounded: resp.grounded,
            refused_reason: resp.refused_reason,
            suggested_questions: resp.suggested_questions,
            stub: resp.stub,
          };
          const updated = [...nextHistory, assistantEntry];
          setMessages(updated);
          saveChatHistory(report.report_id, updated);
          setStreamingText("");
          setIsStreaming(false);
        },
        onError: (msg) => {
          setStreamError(msg);
          setStreamingText("");
          setIsStreaming(false);
        },
      }
    );
  }

  function handleStop() {
    abortRef.current?.abort();
    setIsStreaming(false);
    setStreamingText("");
  }

  return (
    <div className="space-y-6 max-w-4xl">
      <div className="space-y-2">
        <span className="label-caps block">MEMO &amp; Q&amp;A</span>
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="font-serif text-2xl font-bold text-[var(--ink)] sm:text-3xl">
            Ask About This Document
          </h1>
          {messages.some((m) => m.stub) && <SampleDataBadge />}
        </div>
        <p className="text-sm text-[var(--ink-muted)]">
          Answers cite only your document clauses, Indian statutes, forums, and
          real cases as footnotes.
        </p>
      </div>

      {focusFinding && (
        <div className="flex flex-wrap items-center justify-between gap-2 border border-[var(--rule)] bg-[var(--paper-warm)] px-4 py-3 text-sm">
          <div>
            <span className="text-[var(--ink-muted)]">Focused on mark: </span>
            <strong className="font-semibold text-[var(--ink)]">
              {focusFinding.title}
            </strong>
          </div>
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={() => router.push(`/report/${reportId}/chat`)}
          >
            <X className="h-3.5 w-3.5" aria-hidden="true" />
            Ask about whole document
          </Button>
        </div>
      )}

      {/* Memo conversation sheet */}
      <div className="paper-sheet border border-[var(--rule)] p-5 sm:p-8 space-y-5">
        {messages.length === 0 && !isStreaming && (
          <div className="border border-dashed border-[var(--rule)] bg-[var(--paper-warm)] p-6 text-center space-y-1.5">
            <p className="font-serif text-base font-bold text-[var(--ink)]">
              Ask a follow-up question about &ldquo;
              {report.document?.title || "your document"}&rdquo;
            </p>
            <p className="text-xs text-[var(--ink-faint)]">
              Pick a suggested question below or type your own below.
            </p>
          </div>
        )}

        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex flex-col ${
              msg.role === "user" ? "items-end" : "items-start"
            }`}
          >
            {msg.role === "user" ? (
              <div className="max-w-[88%] sm:max-w-[75%] rounded-[2px] bg-[var(--ink)] px-4 py-2.5 text-sm leading-relaxed text-[var(--paper)]">
                {msg.content}
              </div>
            ) : (
              <div className="max-w-[94%] sm:max-w-[82%] rounded-[2px] border border-[var(--rule)] border-t-[14px] border-t-[var(--paper-tab)] bg-[var(--paper-warm)] px-4 py-3.5 text-[var(--ink)]">
                {msg.grounded === false && (
                  <div className="mb-3 border border-[var(--amber-ink)] bg-[var(--amber-bg)] p-2.5 text-xs text-[var(--amber-text)]">
                    <strong>Couldn&apos;t find support for this</strong> in your
                    contract clauses or our legal library.
                  </div>
                )}

                {msg.refused_reason && (
                  <div className="mb-3 border-2 border-[var(--pen)] bg-[var(--paper)] p-2.5 text-xs text-[var(--pen)]">
                    Refused: {msg.refused_reason}
                  </div>
                )}

                <p className="font-serif text-[14px] leading-[1.75] text-[var(--ink-muted)] whitespace-pre-wrap">
                  {renderMarkdownText(msg.content)}
                  {msg.citations &&
                    msg.citations.map((cit, i) => (
                      <sup
                        key={`${cit.kind}-${cit.ref_id}-${i}`}
                        className="ml-0.5 font-sans font-semibold text-[var(--pen)]"
                      >
                        <button
                          type="button"
                          onClick={() => setSelectedCitation(cit)}
                          aria-label={`Open footnote ${i + 1}: ${cit.kind} ${cit.ref_id}`}
                          className="cursor-pointer hover:underline px-0.5"
                        >
                          {i + 1}
                        </button>
                      </sup>
                    ))}
                </p>

                {msg.citations && msg.citations.length > 0 && (
                  <div className="mt-3 border-t border-dashed border-[var(--rule)] pt-2.5 font-sans text-xs text-[var(--ink-faint)]">
                    <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
                      {msg.citations.map((cit, i) => (
                        <button
                          key={`${cit.kind}-${cit.ref_id}-${i}`}
                          type="button"
                          onClick={() => setSelectedCitation(cit)}
                          className="inline-flex items-baseline gap-1 text-left text-[var(--ink-muted)] hover:text-[var(--pen)] hover:underline underline-offset-4 cursor-pointer"
                        >
                          <sup className="font-semibold text-[var(--pen)]">
                            {i + 1}
                          </sup>
                          <span>
                            {cit.kind}: {cit.ref_id}
                          </span>
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}

        {isStreaming && (
          <div className="flex flex-col items-start" aria-live="polite">
            <div className="max-w-[94%] sm:max-w-[82%] rounded-[2px] border border-[var(--rule)] border-t-[14px] border-t-[var(--paper-tab)] bg-[var(--paper-warm)] px-4 py-3.5 text-sm text-[var(--ink)]">
              <div className="mb-2 flex items-center gap-2 text-xs text-[var(--ink-faint)]">
                <Loader2
                  className="h-3.5 w-3.5 animate-spin text-[var(--pen)]"
                  aria-hidden="true"
                />
                <span>
                  {llmMode === "local"
                    ? "Private mode (local Ollama) — may take 30–100 s…"
                    : "Checking sources and writing memo…"}
                </span>
              </div>
              {streamingText && (
                <p className="font-serif text-[14px] leading-[1.75] text-[var(--ink-muted)] whitespace-pre-wrap">
                  {renderMarkdownText(streamingText)}
                </p>
              )}
            </div>
          </div>
        )}

        {streamError && (
          <div
            role="alert"
            className="border-2 border-[var(--pen)] bg-[var(--paper)] p-3 text-xs text-[var(--pen)]"
          >
            {streamError}
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Suggested questions */}
      {latestSuggestions.length > 0 && (
        <div className="space-y-2">
          <span className="label-caps block">SUGGESTED QUESTIONS</span>
          <div className="flex flex-wrap gap-2">
            {latestSuggestions.slice(0, 4).map((q) => (
              <button
                key={q}
                type="button"
                disabled={isStreaming}
                onClick={() => sendQuestion(q)}
                className="rounded-[2px] border border-[var(--rule)] bg-[var(--paper)] px-3 py-1.5 text-xs text-[var(--ink)] hover:border-[var(--ink)] transition-colors cursor-pointer disabled:opacity-50"
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Composer */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          sendQuestion(input);
        }}
        className="flex gap-2.5"
      >
        <label htmlFor="chat-input" className="sr-only">
          Ask a question about your document
        </label>
        <Input
          id="chat-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about cancellation, refunds, arbitration, or where to file…"
          disabled={isStreaming}
          className="flex-1"
        />
        {isStreaming ? (
          <Button type="button" variant="outline" onClick={handleStop}>
            <Square className="h-4 w-4" aria-hidden="true" />
            Stop
          </Button>
        ) : (
          <Button type="submit" disabled={!input.trim()}>
            <Send className="h-4 w-4" aria-hidden="true" />
            Send
          </Button>
        )}
      </form>

      <CitationDrawer
        citation={selectedCitation}
        open={Boolean(selectedCitation)}
        onOpenChange={(open) => {
          if (!open) setSelectedCitation(null);
        }}
        report={report}
        focusFinding={focusFinding}
      />
    </div>
  );
}
