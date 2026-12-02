"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { FileQuestion, FlaskConical, Home } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { analyzeDocument } from "@/lib/api/client";
import { saveReport } from "@/lib/storage";
import { startBackgroundSummary } from "@/lib/summaryQueue";
import { SAMPLE_CONTRACT_TEXT } from "@fixtures/report";

export function ReportNotFoundState({
  title = "This report isn't on this device any more",
}: {
  title?: string;
}) {
  const router = useRouter();
  const [loadingSample, setLoadingSample] = React.useState(false);

  async function handleTrySample() {
    setLoadingSample(true);
    try {
      const baseReq = {
        text: SAMPLE_CONTRACT_TEXT,
        doc_type: "consumer_online" as const,
        include_summary: false,
        llm_mode: "api" as const,
      };
      const report = await analyzeDocument(baseReq);
      saveReport(report);
      startBackgroundSummary(report.report_id, baseReq);
      router.push(`/report/${report.report_id}`);
    } finally {
      setLoadingSample(false);
    }
  }

  return (
    <div className="mx-auto max-w-xl py-12">
      <Card>
        <CardContent className="flex flex-col items-center p-8 text-center">
          <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-surface-muted text-accent">
            <FileQuestion className="h-6 w-6" aria-hidden="true" />
          </div>
          <h1 className="font-heading text-2xl font-bold text-ink">{title}</h1>
          <p className="mt-2 max-w-md text-sm text-ink-muted leading-relaxed">
            For your privacy, LexGuard AI never stores contracts or reports on
            our server. Reports stay only in this browser tab&apos;s session and
            clear when the tab closes — analyse the document again to view a
            fresh report.
          </p>
          <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
            <Button asChild>
              <Link href="/">
                <Home className="h-4 w-4" aria-hidden="true" />
                Analyse a document
              </Link>
            </Button>
            <Button
              type="button"
              variant="outline"
              onClick={handleTrySample}
              disabled={loadingSample}
            >
              <FlaskConical className="h-4 w-4" aria-hidden="true" />
              {loadingSample
                ? "Loading sample..."
                : "Try a sample document (Sample data)"}
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
