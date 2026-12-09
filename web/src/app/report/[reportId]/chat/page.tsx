"use client";

import * as React from "react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { Loader2, Send, Square, Trash2, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input, Skeleton } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { ReportNotFoundState } from "@/components/layout/ReportNotFoundState";
import { CitationDrawer } from "@/components/chat/CitationDrawer";
import { ChatModeCard } from "@/components/chat/ChatModeCard";
import { ChatAnswerCard } from "@/components/chat/ChatAnswerCard";
import { getConfig, streamChatDocument } from "@/lib/api/client";
import {
  LLM_API_PROVIDERS,
  type ChatCitation,
  type Config,
  type Finding,
  type LlmApiProvider,
} from "@/lib/api/types";
import {
  clearChatHistory,
  loadChatModeChoice,
  saveChatHistory,
  saveChatModeChoice,
  type ChatModeChoice,
  type StoredChatEntry,
} from "@/lib/storage";
import {
  useInitialChatHistory,
  useSessionReport,
} from "@/lib/useReportSession";

const STARTER_QUESTIONS = [
  "Can I cancel this?",
  "Is there a lawful way around this clause?",
  "Did signing give up my rights?",
  "Where can I complain?",
];

export default function ReportChatPage() {
  const params = useParams<{ reportId: string }>();
  const searchParams = useSearchParams();
  const router = useRouter();
  const reportId = params?.reportId ?? "";
  const findingParam = searchParams.get("finding");
  const initialQ = searchParams.get("q") ?? "";

  const report = useSessionReport(reportId);
  const initialHistory = useInitialChatHistory(reportId);
  const [config, setConfig] = React.useState<Config | null>(null);
  const [savedMode, setSavedMode] = React.useState<ChatModeChoice | null>(() =>
    loadChatModeChoice()
  );

  React.useEffect(() => {
    let active = true;
    getConfig().then((res) => {
      if (active) setConfig(res);
    });
    return () => {
      active = false;
    };
  }, []);

  const selectedMode: ChatModeChoice = React.useMemo(() => {
    if (!config) return "sources_only";
    if (savedMode === "api" && config.llm_modes.includes("api")) return "api";
    if (savedMode === "local" && config.llm_modes.includes("local")) {
      return "local";
    }
    return "sources_only";
  }, [config, savedMode]);

  const [messages, setMessages] =
    React.useState<StoredChatEntry[]>(initialHistory);
  const [input, setInput] = React.useState(initialQ);
  const [streamingText, setStreamingText] = React.useState("");
  const [isStreaming, setIsStreaming] = React.useState(false);
  const [waitSeconds, setWaitSeconds] = React.useState(0);
  const [streamError, setStreamError] = React.useState<string | null>(null);
  const [selectedCitation, setSelectedCitation] =
    React.useState<ChatCitation | null>(null);
  const abortRef = React.useRef<AbortController | null>(null);
  const bottomRef = React.useRef<HTMLDivElement | null>(null);
  const seqRef = React.useRef(initialHistory.length);

  const focusFinding: Finding | undefined = React.useMemo(() => {
    if (!report || !findingParam) return undefined;
    return report.findings.find((f) => f.finding_id === findingParam);
  }, [report, findingParam]);

  React.useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, streamingText]);

  React.useEffect(() => {
    if (!isStreaming) return;
    const timer = window.setInterval(() => {
      setWaitSeconds((s) => s + 1);
    }, 1000);
    return () => window.clearInterval(timer);
  }, [isStreaming]);

  if (report === undefined || config === null) {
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

  const providerKey = config.llm_api_provider as
    | LlmApiProvider
    | null
    | undefined;
  const providerName =
    (providerKey && LLM_API_PROVIDERS[providerKey]?.name) || "Hosted AI";

  const latestSuggestions =
    messages.length === 0
      ? STARTER_QUESTIONS
      : [...messages].reverse().find((m) => m.suggested_questions?.length)
          ?.suggested_questions ?? STARTER_QUESTIONS;

  function handleSelectMode(mode: ChatModeChoice) {
    setSavedMode(mode);
    saveChatModeChoice(mode);
  }

  function handleClearChat() {
    abortRef.current?.abort();
    clearChatHistory(reportId);
    setMessages([]);
    setStreamingText("");
    setIsStreaming(false);
    setWaitSeconds(0);
    setStreamError(null);
  }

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
    setWaitSeconds(0);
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
          clauses: report.document?.clauses ?? [],
        },
        findings: report.findings,
        focus_finding_id: focusFinding?.finding_id,
        // Omit llm_mode when "sources_only" so the server answers retrieval_only
        llm_mode: selectedMode === "sources_only" ? undefined : selectedMode,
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
            notes: resp.notes,
            metadata: resp.metadata,
            disclaimer: resp.disclaimer,
            stub: resp.stub,
          };
          const updated = [...nextHistory, assistantEntry];
          setMessages(updated);
          saveChatHistory(report.report_id, updated);
          setStreamingText("");
          setWaitSeconds(0);
          setIsStreaming(false);
        },
        onError: (msg) => {
          setStreamError(msg);
          setStreamingText("");
          setWaitSeconds(0);
          setIsStreaming(false);
        },
      }
    );
  }

  function handleCancel() {
    abortRef.current?.abort();
    setIsStreaming(false);
    setWaitSeconds(0);
    setStreamingText("");
  }

  return (
    <div className="space-y-6 max-w-5xl">
      {/* Header with mode switch & clear chat */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div className="space-y-1.5">
          <span className="label-caps block">MEMO &amp; Q&amp;A</span>
          <div className="flex flex-wrap items-center gap-3">
            <h1 className="font-serif text-2xl font-bold text-[var(--ink)] sm:text-3xl">
              Ask About This Document
            </h1>
            {messages.some((m) => m.stub) && <SampleDataBadge />}
          </div>
          <p className="text-sm text-[var(--ink-muted)]">
            Every legal sentence is checked against your clauses, Indian
            statutes, and team-checked cases before you see it.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <div className="w-48">
            <label htmlFor="chat-mode-select" className="sr-only">
              Answer mode
            </label>
            <Select
              id="chat-mode-select"
              value={selectedMode}
              disabled={isStreaming}
              onChange={(e) =>
                handleSelectMode(e.target.value as ChatModeChoice)
              }
            >
              {config.llm_modes.includes("api") && (
                <option value="api">Fast ({providerName})</option>
              )}
              {config.llm_modes.includes("local") && (
                <option value="local">Private (local model)</option>
              )}
              <option value="sources_only">Sources only (no AI)</option>
            </Select>
          </div>

          {messages.length > 0 && (
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={handleClearChat}
            >
              <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
              Clear chat
            </Button>
          )}
        </div>
      </div>

      {focusFinding && (
        <div className="flex flex-wrap items-center justify-between gap-2 border border-[var(--rule)] bg-[var(--paper-warm)] px-4 py-3 text-sm">
          <div>
            <span className="text-[var(--ink-muted)]">Focused on clause: </span>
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

      {/* Privacy-first mode choice card shown before first question */}
      {messages.length === 0 && !isStreaming && (
        <ChatModeCard
          config={config}
          selectedMode={selectedMode}
          onSelectMode={handleSelectMode}
        />
      )}

      {/* Memo conversation sheet */}
      <div className="paper-sheet border border-[var(--rule)] p-5 sm:p-8 space-y-5">
        {messages.length === 0 && !isStreaming && (
          <div className="border border-dashed border-[var(--rule)] bg-[var(--paper-warm)] p-6 text-center space-y-1.5">
            <p className="font-serif text-base font-bold text-[var(--ink)]">
              Ask a question about &ldquo;
              {report.document?.title || "your document"}&rdquo;
            </p>
            <p className="text-xs text-[var(--ink-faint)]">
              Pick a starter question below or type your own. Chat history stays
              only in this browser tab.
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
              <div className="max-w-[88%] sm:max-w-[72%] rounded-[2px] bg-[var(--ink)] px-4 py-2.5 text-sm leading-relaxed text-[var(--paper)]">
                {msg.content}
              </div>
            ) : (
              <ChatAnswerCard
                msg={msg}
                reportId={report.report_id}
                onInspectCitation={setSelectedCitation}
              />
            )}
          </div>
        ))}

        {isStreaming && (
          <div className="flex flex-col items-start" aria-live="polite">
            <div className="w-full max-w-2xl rounded-[2px] border border-[var(--rule)] border-t-[12px] border-t-[var(--paper-tab)] bg-[var(--paper-warm)] p-4 sm:p-5 space-y-3 text-sm text-[var(--ink)]">
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[var(--ink-faint)]">
                <div className="flex items-center gap-2">
                  <Loader2
                    className="h-3.5 w-3.5 animate-spin text-[var(--pen)]"
                    aria-hidden="true"
                  />
                  <span>
                    {waitSeconds >= 10
                      ? selectedMode === "local"
                        ? "The private model is thinking on a laptop CPU — this can take up to 2 minutes"
                        : "Still working…"
                      : "Checking sources…"}
                  </span>
                </div>
                {waitSeconds >= 10 && (
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={handleCancel}
                  >
                    Cancel
                  </Button>
                )}
              </div>
              {streamingText && (
                <p className="font-serif text-[14.5px] leading-[1.8] text-[var(--ink)] whitespace-pre-wrap">
                  {streamingText}
                </p>
              )}
            </div>
          </div>
        )}

        {streamError && (
          <div
            role="alert"
            className="rounded-[2px] border border-dashed border-[var(--pen)] bg-[var(--paper-warm)] p-3.5 text-xs font-medium text-[var(--pen)]"
          >
            {streamError}
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Starter / suggested question chips */}
      {latestSuggestions.length > 0 && (
        <div className="space-y-2">
          <span className="label-caps block">
            {messages.length === 0 ? "STARTER QUESTIONS" : "SUGGESTED QUESTIONS"}
          </span>
          <div className="flex flex-wrap gap-2">
            {latestSuggestions.slice(0, 4).map((q) => (
              <button
                key={q}
                type="button"
                disabled={isStreaming}
                data-suggested-question
                onClick={() => sendQuestion(q)}
                className="rounded-[2px] border border-[var(--rule)] bg-[var(--paper)] px-3 py-1.5 text-xs text-[var(--ink)] hover:border-[var(--pen)] hover:text-[var(--pen)] transition-colors cursor-pointer disabled:opacity-50"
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
          placeholder="Ask about cancellation, refunds, arbitration, or where to complain…"
          disabled={isStreaming}
          className="flex-1"
        />
        {isStreaming ? (
          <Button type="button" variant="outline" onClick={handleCancel}>
            <Square className="h-4 w-4" aria-hidden="true" />
            Cancel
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
