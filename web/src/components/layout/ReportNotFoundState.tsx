"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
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
      <Card className="shadow-[var(--sheet-shadow)]">
        <CardContent className="p-8 space-y-4">
          <span className="label-caps block">SESSION EXPIRED</span>
          <h1 className="font-serif text-2xl font-bold text-[var(--ink)]">
            {title}
          </h1>
          <p className="text-sm text-[var(--ink-muted)] leading-relaxed">
            For your privacy, LexGuard AI never stores contracts or reports on
            our server. Reports stay only in this browser tab&apos;s session and
            clear when the tab closes — analyse the document again to view a
            fresh report.
          </p>
          <div className="pt-2 flex flex-wrap items-center gap-3">
            <Button asChild>
              <Link href="/">Analyse a document</Link>
            </Button>
            <Button
              type="button"
              variant="outline"
              onClick={handleTrySample}
              disabled={loadingSample}
            >
              {loadingSample ? "Marking up…" : "Try a sample (Sample data)"}
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
