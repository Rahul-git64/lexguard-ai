"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import {
  AlertCircle,
  Camera,
  FileText,
  FileUp,
  FlaskConical,
  Loader2,
  Lock,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Switch } from "@/components/ui/switch";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/input";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import {
  analyzeDocument,
  ApiRefusalError,
  getConfig,
} from "@/lib/api/client";
import type { Config, LlmMode, Refusal } from "@/lib/api/types";
import { saveLlmMode, saveReport } from "@/lib/storage";
import { startBackgroundSummary } from "@/lib/summaryQueue";
import { useStoredLlmMode } from "@/lib/useReportSession";
import { SAMPLE_CONTRACT_TEXT } from "@fixtures/report";

const REFUSAL_COPY: Record<
  Refusal["reason"],
  { heading: string; hint: string }
> = {
  not_a_contract: {
    heading: "This doesn't look like a contract or terms document",
    hint: "Paste or upload app terms of service, subscription conditions, refund rules, or a privacy/user agreement.",
  },
  prompt_injection: {
    heading: "Input looks like instructions rather than contract terms",
    hint: "Please paste only the agreement text you want checked.",
  },
  unreadable: {
    heading: "We couldn't read enough text from this file",
    hint: "Try a sharper, well-lit photo or upload the original digital PDF.",
  },
  too_long: {
    heading: "This document is too long for a single scan",
    hint: "Try pasting the key sections (billing, cancellation, refunds, data sharing, dispute resolution).",
  },
  empty: {
    heading: "Nothing to analyse yet",
    hint: "Paste contract text or choose a PDF or photo first.",
  },
};

function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = typeof reader.result === "string" ? reader.result : "";
      const base64 = result.includes(",") ? result.split(",")[1] : result;
      resolve(base64);
    };
    reader.onerror = () => reject(new Error("Could not read file."));
    reader.readAsDataURL(file);
  });
}

export function DocumentInputCard() {
  const router = useRouter();
  const [tab, setTab] = React.useState<"paste" | "pdf" | "photo">("paste");
  const [text, setText] = React.useState("");
  const [pdfFile, setPdfFile] = React.useState<File | null>(null);
  const [photoFile, setPhotoFile] = React.useState<File | null>(null);
  const storedLlmMode = useStoredLlmMode();
  const [llmModeOverride, setLlmModeOverride] = React.useState<LlmMode | null>(
    null
  );
  const [config, setConfig] = React.useState<Config | null>(null);
  const [isDragging, setIsDragging] = React.useState(false);
  const [submitting, setSubmitting] = React.useState(false);
  const [errorMsg, setErrorMsg] = React.useState<{
    heading: string;
    detail?: string;
    hint?: string;
  } | null>(null);

  React.useEffect(() => {
    getConfig()
      .then((cfg) => {
        setConfig(cfg);
      })
      .catch(() => {});
  }, []);

  const localAvailable = Boolean(config?.llm_modes.includes("local"));
  const llmMode: LlmMode = localAvailable
    ? (llmModeOverride ?? storedLlmMode)
    : "api";

  function handleModeChange(checked: boolean) {
    const next: LlmMode = checked ? "local" : "api";
    setLlmModeOverride(next);
    saveLlmMode(next);
  }

  async function runAnalysis(payload: {
    text?: string;
    file?: File | null;
  }) {
    setErrorMsg(null);
    setSubmitting(true);
    try {
      let fileB64: string | undefined;
      let filename: string | undefined;
      if (payload.file) {
        fileB64 = await fileToBase64(payload.file);
        filename = payload.file.name;
      }

      const baseReq = {
        text: payload.text,
        file_b64: fileB64,
        filename,
        doc_type: "consumer_online" as const,
        include_summary: false,
        llm_mode: llmMode,
      };

      // Step 1: fast analyze without LLM summary so the report renders at once
      const report = await analyzeDocument(baseReq);
      saveReport(report);

      // Step 2: fetch plain-English summary in background (persists in sessionStorage even if user navigates away)
      startBackgroundSummary(report.report_id, baseReq);

      router.push(`/report/${report.report_id}`);
    } catch (err) {
      if (err instanceof ApiRefusalError) {
        const copy = REFUSAL_COPY[err.refusal.reason];
        setErrorMsg({
          heading: copy.heading,
          detail: err.refusal.message,
          hint: copy.hint,
        });
      } else {
        setErrorMsg({
          heading: "Unable to analyse this document right now",
          detail: err instanceof Error ? err.message : undefined,
        });
      }
    } finally {
      setSubmitting(false);
    }
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (tab === "paste") {
      if (!text.trim()) {
        setErrorMsg(REFUSAL_COPY.empty);
        return;
      }
      await runAnalysis({ text });
    } else if (tab === "pdf") {
      if (!pdfFile) {
        setErrorMsg({
          heading: "No PDF selected",
          hint: "Drop a PDF file or tap the upload box to choose one.",
        });
        return;
      }
      await runAnalysis({ file: pdfFile });
    } else {
      if (!photoFile) {
        setErrorMsg({
          heading: "No photo selected",
          hint: "Take a photo or choose an image of the terms first.",
        });
        return;
      }
      await runAnalysis({ file: photoFile });
    }
  }

  async function handleTrySample() {
    setTab("paste");
    setText(SAMPLE_CONTRACT_TEXT);
    await runAnalysis({ text: SAMPLE_CONTRACT_TEXT });
  }

  function handleDrop(
    e: React.DragEvent<HTMLLabelElement>,
    kind: "pdf" | "photo"
  ) {
    e.preventDefault();
    setIsDragging(false);
    const dropped = e.dataTransfer.files?.[0];
    if (!dropped) return;
    if (kind === "pdf") setPdfFile(dropped);
    else setPhotoFile(dropped);
    setErrorMsg(null);
  }

  return (
    <Card className="border-border shadow-sm">
      <CardContent className="p-5 sm:p-7">
        <form onSubmit={handleSubmit} className="space-y-5">
          <Tabs
            value={tab}
            onValueChange={(v) => {
              setTab(v as "paste" | "pdf" | "photo");
              setErrorMsg(null);
            }}
          >
            <div className="flex flex-wrap items-center justify-between gap-3">
              <TabsList aria-label="Document input format">
                <TabsTrigger value="paste">
                  <FileText className="h-4 w-4" aria-hidden="true" />
                  Paste text
                </TabsTrigger>
                <TabsTrigger value="pdf">
                  <FileUp className="h-4 w-4" aria-hidden="true" />
                  PDF
                </TabsTrigger>
                <TabsTrigger value="photo">
                  <Camera className="h-4 w-4" aria-hidden="true" />
                  Photo
                </TabsTrigger>
              </TabsList>

              <span className="text-xs text-ink-muted">
                Scope: App, subscription &amp; e-commerce terms (India)
              </span>
            </div>

            <TabsContent value="paste">
              <label htmlFor="contract-text" className="sr-only">
                Paste terms and conditions text
              </label>
              <Textarea
                id="contract-text"
                rows={8}
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder="Paste the app terms, subscription checkout policy, or refund clause you are about to agree to..."
                className="min-h-[200px] font-sans text-sm"
              />
            </TabsContent>

            <TabsContent value="pdf">
              <label
                htmlFor="pdf-upload"
                onDragOver={(e) => {
                  e.preventDefault();
                  setIsDragging(true);
                }}
                onDragLeave={() => setIsDragging(false)}
                onDrop={(e) => handleDrop(e, "pdf")}
                className={`flex min-h-[200px] cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-8 text-center transition-colors ${
                  isDragging
                    ? "border-accent bg-accent-soft/60"
                    : "border-border bg-surface-muted/50 hover:bg-surface-muted"
                }`}
              >
                <FileUp
                  className="mb-3 h-8 w-8 text-accent"
                  aria-hidden="true"
                />
                <span className="text-sm font-medium text-ink">
                  {pdfFile
                    ? `Selected: ${pdfFile.name}`
                    : "Drop a PDF here, or tap to choose a file"}
                </span>
                <span className="mt-1 text-xs text-ink-muted">
                  Extracted locally — digital PDFs and scanned pages supported
                </span>
                <input
                  id="pdf-upload"
                  type="file"
                  accept="application/pdf,.pdf"
                  className="sr-only"
                  onChange={(e) => setPdfFile(e.target.files?.[0] ?? null)}
                />
              </label>
            </TabsContent>

            <TabsContent value="photo">
              <label
                htmlFor="photo-upload"
                onDragOver={(e) => {
                  e.preventDefault();
                  setIsDragging(true);
                }}
                onDragLeave={() => setIsDragging(false)}
                onDrop={(e) => handleDrop(e, "photo")}
                className={`flex min-h-[200px] cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-8 text-center transition-colors ${
                  isDragging
                    ? "border-accent bg-accent-soft/60"
                    : "border-border bg-surface-muted/50 hover:bg-surface-muted"
                }`}
              >
                <Camera
                  className="mb-3 h-8 w-8 text-accent"
                  aria-hidden="true"
                />
                <span className="text-sm font-medium text-ink">
                  {photoFile
                    ? `Selected: ${photoFile.name}`
                    : "Take a photo or drop an image / screenshot"}
                </span>
                <span className="mt-1 text-xs text-ink-muted">
                  PNG, JPG, or WEBP — opens camera automatically on mobile
                </span>
                <input
                  id="photo-upload"
                  type="file"
                  accept="image/*"
                  capture="environment"
                  className="sr-only"
                  onChange={(e) => setPhotoFile(e.target.files?.[0] ?? null)}
                />
              </label>
            </TabsContent>
          </Tabs>

          {localAvailable && (
            <div className="flex flex-col gap-3 rounded-xl border border-border bg-surface-muted/60 p-4 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex items-start gap-3">
                <Lock
                  className="mt-0.5 h-4 w-4 shrink-0 text-accent"
                  aria-hidden="true"
                />
                <div>
                  <label
                    htmlFor="private-mode-switch"
                    className="text-sm font-semibold text-ink cursor-pointer"
                  >
                    Private mode (local Ollama)
                  </label>
                  <p className="text-xs text-ink-muted">
                    Runs summaries and chat on your machine&apos;s local Ollama
                    model — slower (30–100s), zero external calls.
                  </p>
                </div>
              </div>
              <Switch
                id="private-mode-switch"
                checked={llmMode === "local"}
                onCheckedChange={handleModeChange}
                aria-label="Toggle Private mode"
              />
            </div>
          )}

          {errorMsg && (
            <div
              role="alert"
              className="flex items-start gap-2.5 rounded-lg border border-[var(--risk-high-border)] bg-[var(--risk-high-bg)] p-3.5 text-sm text-[var(--risk-high-ink)]"
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
              <div className="space-y-1">
                <p className="font-semibold">{errorMsg.heading}</p>
                {errorMsg.detail && <p className="text-xs">{errorMsg.detail}</p>}
                {errorMsg.hint && (
                  <p className="text-xs opacity-90">{errorMsg.hint}</p>
                )}
              </div>
            </div>
          )}

          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex flex-wrap items-center gap-3">
              <Button
                type="submit"
                size="lg"
                disabled={submitting}
                className="w-full sm:w-auto"
              >
                {submitting ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                    Analysing document...
                  </>
                ) : (
                  <>
                    <Sparkles className="h-4 w-4" aria-hidden="true" />
                    Check these terms
                  </>
                )}
              </Button>

              <Button
                type="button"
                variant="outline"
                size="lg"
                disabled={submitting}
                onClick={handleTrySample}
                className="w-full sm:w-auto"
              >
                <FlaskConical className="h-4 w-4" aria-hidden="true" />
                Try a sample document
                <SampleDataBadge className="ml-1" />
              </Button>
            </div>

            <div className="flex items-center gap-1.5 text-xs text-ink-muted">
              <ShieldCheck
                className="h-4 w-4 shrink-0 text-[var(--risk-low-ink)]"
                aria-hidden="true"
              />
              <span>We don&apos;t store your document.</span>
            </div>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
