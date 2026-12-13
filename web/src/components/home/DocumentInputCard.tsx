"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { Camera, FileText, FileUp, Loader2, Lock } from "lucide-react";
import { Button } from "@/components/ui/button";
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

const DEMO_SAMPLES: { id: string; label: string; path: string }[] = [
  {
    id: "fair",
    label: "Fair streaming terms",
    path: "/samples/1_fair_streaming_terms.txt",
  },
  {
    id: "gym",
    label: "Gym membership",
    path: "/samples/2_moderate_gym_membership.txt",
  },
  {
    id: "bnpl",
    label: "BNPL loan",
    path: "/samples/3_predatory_bnpl_loan.txt",
  },
];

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

      const report = await analyzeDocument(baseReq);
      saveReport(report);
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

  async function handleLoadDemoSample(samplePath: string) {
    setErrorMsg(null);
    setTab("paste");
    try {
      const res = await fetch(samplePath);
      if (!res.ok) throw new Error(`HTTP_${res.status}`);
      const content = await res.text();
      setText(content);
    } catch {
      setErrorMsg({
        heading: "Could not load sample file",
        hint: "Please try pasting contract text directly.",
      });
    }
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
    <div className="rounded-[2px] border border-[var(--rule)] bg-[var(--paper-warm)] p-4 sm:p-5 shadow-[var(--paper-shadow)]">
      <form onSubmit={handleSubmit} className="space-y-4">
        <Tabs
          value={tab}
          onValueChange={(v) => {
            setTab(v as "paste" | "pdf" | "photo");
            setErrorMsg(null);
          }}
        >
          <TabsList aria-label="Document input format">
            <TabsTrigger value="paste">
              <FileText className="h-3.5 w-3.5" aria-hidden="true" />
              Paste text
            </TabsTrigger>
            <TabsTrigger value="pdf">
              <FileUp className="h-3.5 w-3.5" aria-hidden="true" />
              PDF
            </TabsTrigger>
            <TabsTrigger value="photo">
              <Camera className="h-3.5 w-3.5" aria-hidden="true" />
              Photo
            </TabsTrigger>
          </TabsList>

          <TabsContent value="paste">
            <label
              htmlFor="contract-text"
              className="mb-1.5 block text-xs font-medium text-[var(--ink-faint)]"
            >
              Paste app terms, subscription checkout rules, or a contract
            </label>
            <Textarea
              id="contract-text"
              rows={5}
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Paste the terms here…"
              className="min-h-[120px] font-sans text-sm"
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
              className={`flex min-h-[120px] cursor-pointer flex-col items-center justify-center rounded-[2px] border border-dashed px-4 py-6 text-center transition-colors ${
                isDragging
                  ? "border-[var(--pen)] bg-[var(--paper)]"
                  : "border-[var(--ink-faint)] bg-[var(--paper)] hover:border-[var(--ink)]"
              }`}
            >
              <FileUp
                className="mb-2 h-6 w-6 text-[var(--pen)]"
                aria-hidden="true"
              />
              <span className="text-sm font-medium text-[var(--ink)]">
                {pdfFile
                  ? `Selected: ${pdfFile.name}`
                  : "Drop a PDF here, or tap to choose a file"}
              </span>
              <span className="mt-1 text-xs text-[var(--ink-faint)]">
                Digital PDFs and scanned pages supported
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
              className={`flex min-h-[120px] cursor-pointer flex-col items-center justify-center rounded-[2px] border border-dashed px-4 py-6 text-center transition-colors ${
                isDragging
                  ? "border-[var(--pen)] bg-[var(--paper)]"
                  : "border-[var(--ink-faint)] bg-[var(--paper)] hover:border-[var(--ink)]"
              }`}
            >
              <Camera
                className="mb-2 h-6 w-6 text-[var(--pen)]"
                aria-hidden="true"
              />
              <span className="text-sm font-medium text-[var(--ink)]">
                {photoFile
                  ? `Selected: ${photoFile.name}`
                  : "Take a photo or drop a screenshot"}
              </span>
              <span className="mt-1 text-xs text-[var(--ink-faint)]">
                PNG, JPG, or WEBP — opens camera on mobile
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
          <div className="flex items-center justify-between gap-3 border-t border-dashed border-[var(--rule)] pt-3">
            <div className="flex items-start gap-2">
              <Lock
                className="mt-0.5 h-4 w-4 shrink-0 text-[var(--ink-muted)]"
                aria-hidden="true"
              />
              <div>
                <label
                  htmlFor="private-mode-switch"
                  className="text-xs font-semibold text-[var(--ink)] cursor-pointer"
                >
                  Private mode (local Ollama)
                </label>
                <p className="text-xs text-[var(--ink-faint)]">
                  Runs on your machine&apos;s local model (30–100 s); zero
                  external calls.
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
            className="rounded-[2px] border-2 border-[var(--pen)] bg-[var(--paper)] p-3 text-sm text-[var(--pen)]"
          >
            <p className="font-semibold">{errorMsg.heading}</p>
            {errorMsg.detail && (
              <p className="mt-0.5 text-xs text-[var(--ink)]">{errorMsg.detail}</p>
            )}
            {errorMsg.hint && (
              <p className="mt-0.5 text-xs text-[var(--ink-muted)]">
                {errorMsg.hint}
              </p>
            )}
          </div>
        )}

        <div className="flex flex-wrap items-center gap-2.5 pt-1">
          <Button type="submit" size="lg" disabled={submitting}>
            {submitting ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                Marking up…
              </>
            ) : (
              "Mark it up"
            )}
          </Button>

          <Button
            type="button"
            variant="outline"
            size="lg"
            disabled={submitting}
            onClick={handleTrySample}
          >
            Try a sample
            <SampleDataBadge className="ml-1" />
          </Button>
        </div>

        {/* Demo samples row */}
        <div className="space-y-1.5 border-t border-dashed border-[var(--rule)] pt-3">
          <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs">
            <span className="font-semibold text-[var(--ink-muted)]">
              Try a sample
            </span>
            <span className="text-[var(--ink-faint)]">
              · Sample terms written for the demo
            </span>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {DEMO_SAMPLES.map((s) => (
              <button
                key={s.id}
                type="button"
                disabled={submitting}
                data-demo-sample={s.id}
                onClick={() => handleLoadDemoSample(s.path)}
                className="rounded-[2px] border border-[var(--rule)] bg-[var(--paper)] px-2.5 py-1 text-xs font-medium text-[var(--ink)] hover:border-[var(--pen)] hover:text-[var(--pen)] transition-colors cursor-pointer disabled:opacity-50"
              >
                {s.label}
              </button>
            ))}
          </div>
        </div>

        <p className="text-xs text-[var(--ink-faint)]">
          We don&apos;t store your document. Reports stay only in your browser
          session.
        </p>
      </form>
    </div>
  );
}
