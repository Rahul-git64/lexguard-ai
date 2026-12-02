"use client";

import * as React from "react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import {
  AlertTriangle,
  Building2,
  FileText,
  Gavel,
  Loader2,
  Scale,
  Send,
  ShieldAlert,
  Square,
  X,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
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

const CITATION_ICON: Record<ChatCitation["kind"], typeof FileText> = {
  clause: FileText,
  statute: Scale,
  case: Gavel,
  forum: Building2,
};

function renderMarkdownText(text: string): React.ReactNode[] {
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((part, i) => {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      return (
        <strong key={i} className="font-semibold text-ink">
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
        <Skeleton className="h-24 w-full rounded-xl" />
        <Skeleton className="h-72 w-full rounded-xl" />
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
        messages: nextHistory.map((m) => ({ role: m.role, content: m.content })),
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
    <div className="space-y-6">
      <div className="space-y-2">
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="font-heading text-2xl font-bold text-ink sm:text-3xl">
            Ask About This Document
          </h1>
          {(report.meta?.stub || messages.some((m) => m.stub)) && (
            <SampleDataBadge />
          )}
        </div>
        <p className="text-sm text-ink-muted">
          Answers cite only your document clauses, Indian statutes, forums, and
          real cases in our library.
        </p>
      </div>

      {focusFinding && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-accent/30 bg-accent-soft/60 px-4 py-3 text-sm">
          <div>
            <span className="text-ink-muted">Focused on clause: </span>
            <strong className="font-semibold text-ink">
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

      {/* Conversation thread */}
      <Card>
        <CardContent className="p-4 sm:p-6 space-y-5">
          {messages.length === 0 && !isStreaming && (
            <div className="rounded-xl border border-dashed border-border bg-surface-muted/40 p-6 text-center space-y-2">
              <p className="text-sm font-medium text-ink">
                Ask a follow-up question about &ldquo;
                {report.document?.title || "your document"}&rdquo;
              </p>
              <p className="text-xs text-ink-muted">
                Tap a suggested question below or type your own question.
              </p>
            </div>
          )}

          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex flex-col gap-2 ${
                msg.role === "user" ? "items-end" : "items-start"
              }`}
            >
              <div
                className={`max-w-[92%] sm:max-w-[82%] rounded-xl px-4 py-3 text-sm leading-relaxed ${
                  msg.role === "user"
                    ? "bg-accent text-accent-fg"
                    : "border border-border bg-surface-muted/50 text-ink"
                }`}
              >
                {msg.role === "assistant" && msg.grounded === false && (
                  <div className="mb-3 flex items-start gap-2 rounded-lg border border-[var(--risk-medium-border)] bg-[var(--risk-medium-bg)] p-2.5 text-xs text-[var(--risk-medium-ink)]">
                    <AlertTriangle
                      className="mt-0.5 h-4 w-4 shrink-0"
                      aria-hidden="true"
                    />
                    <span>
                      <strong>Couldn&apos;t find support for this</strong> in
                      your contract clauses or our legal library.
                    </span>
                  </div>
                )}

                {msg.role === "assistant" && msg.refused_reason && (
                  <div className="mb-3 flex items-start gap-2 rounded-lg border border-[var(--risk-high-border)] bg-[var(--risk-high-bg)] p-2.5 text-xs text-[var(--risk-high-ink)]">
                    <ShieldAlert
                      className="mt-0.5 h-4 w-4 shrink-0"
                      aria-hidden="true"
                    />
                    <span>Refused: {msg.refused_reason}</span>
                  </div>
                )}

                <p className="whitespace-pre-wrap">
                  {msg.role === "assistant"
                    ? renderMarkdownText(msg.content)
                    : msg.content}
                </p>

                {msg.role === "assistant" &&
                  msg.citations &&
                  msg.citations.length > 0 && (
                    <div className="mt-3 pt-2.5 border-t border-border/70">
                      <p className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
                        Sources cited (click to inspect)
                      </p>
                      <div className="flex flex-wrap gap-1.5">
                        {msg.citations.map((cit, i) => {
                          const Icon = CITATION_ICON[cit.kind];
                          return (
                            <button
                              key={`${cit.kind}-${cit.ref_id}-${i}`}
                              type="button"
                              onClick={() => setSelectedCitation(cit)}
                              className="inline-flex items-center gap-1.5 rounded-full border border-border bg-surface px-2.5 py-1 text-xs font-medium text-ink hover:border-accent hover:text-accent cursor-pointer"
                            >
                              <Icon
                                className="h-3.5 w-3.5 text-accent"
                                aria-hidden="true"
                              />
                              <span className="capitalize">{cit.kind}:</span>
                              <span className="font-mono text-[11px]">
                                {cit.ref_id}
                              </span>
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  )}
              </div>
            </div>
          ))}

          {isStreaming && (
            <div className="flex flex-col items-start gap-2" aria-live="polite">
              <div className="max-w-[92%] sm:max-w-[82%] rounded-xl border border-border bg-surface-muted/50 px-4 py-3 text-sm text-ink leading-relaxed">
                <div className="mb-2 flex items-center gap-2 text-xs text-ink-muted">
                  <Loader2
                    className="h-3.5 w-3.5 animate-spin text-accent"
                    aria-hidden="true"
                  />
                  <span>
                    {llmMode === "local"
                      ? "Private mode (local Ollama) — may take 30–100 s..."
                      : "Checking sources and drafting grounded answer..."}
                  </span>
                </div>
                {streamingText && (
                  <p className="whitespace-pre-wrap">
                    {renderMarkdownText(streamingText)}
                  </p>
                )}
              </div>
            </div>
          )}

          {streamError && (
            <div
              role="alert"
              className="rounded-lg border border-[var(--risk-high-border)] bg-[var(--risk-high-bg)] p-3 text-xs text-[var(--risk-high-ink)]"
            >
              {streamError}
            </div>
          )}

          <div ref={bottomRef} />
        </CardContent>
      </Card>

      {/* Suggested questions */}
      {latestSuggestions.length > 0 && (
        <div className="space-y-2">
          <p className="text-xs font-semibold uppercase tracking-wide text-ink-muted">
            Suggested questions
          </p>
          <div className="flex flex-wrap gap-2">
            {latestSuggestions.slice(0, 4).map((q) => (
              <button
                key={q}
                type="button"
                disabled={isStreaming}
                onClick={() => sendQuestion(q)}
                className="rounded-full border border-border bg-surface px-3 py-1.5 text-xs text-ink hover:border-accent hover:bg-accent-soft/50 transition-colors cursor-pointer disabled:opacity-50"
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
        className="flex gap-2"
      >
        <label htmlFor="chat-input" className="sr-only">
          Ask a question about your document
        </label>
        <Input
          id="chat-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about cancellation, refunds, arbitration, or where to file..."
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
