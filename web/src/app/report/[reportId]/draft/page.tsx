"use client";

import * as React from "react";
import { useParams, useSearchParams } from "next/navigation";
import { FilePenLine, Loader2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Skeleton, Textarea } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { ReportNotFoundState } from "@/components/layout/ReportNotFoundState";
import { DraftPreview } from "@/components/draft/DraftPreview";
import { generateDraft } from "@/lib/api/client";
import type { DraftResponse, DraftType } from "@/lib/api/types";
import { loadLlmMode } from "@/lib/storage";
import { useSessionReport } from "@/lib/useReportSession";

const DRAFT_LABELS: Record<DraftType, string> = {
  legal_notice: "Formal Legal Notice (15-day notice before e-Daakhil)",
  consumer_complaint: "Consumer Complaint Outline (e-Daakhil)",
  negotiation_email: "Polite Negotiation / Opt-Out Email",
  fair_clause: "Fair Replacement Clause Suggestion",
};

export default function DraftPage() {
  const params = useParams<{ reportId: string }>();
  const searchParams = useSearchParams();
  const reportId = params?.reportId ?? "";
  const findingParam = searchParams.get("finding");
  const typeParam = searchParams.get("type") as DraftType | null;

  const report = useSessionReport(reportId);
  const [selectedFindingOverride, setSelectedFindingOverride] = React.useState("");
  const [draftType, setDraftType] = React.useState<DraftType>(
    typeParam && DRAFT_LABELS[typeParam] ? typeParam : "legal_notice"
  );

  const [userName, setUserName] = React.useState("");
  const [userAddress, setUserAddress] = React.useState("");
  const [otherParty, setOtherParty] = React.useState("");
  const [otherPartyAddress, setOtherPartyAddress] = React.useState("");
  const [dates, setDates] = React.useState("");
  const [amountInr, setAmountInr] = React.useState("");
  const [facts, setFacts] = React.useState("");

  const [draft, setDraft] = React.useState<DraftResponse | null>(null);
  const [generating, setGenerating] = React.useState(false);

  const activeFinding = React.useMemo(() => {
    if (!report || report.findings.length === 0) return undefined;
    const targetId = selectedFindingOverride || findingParam;
    if (targetId) {
      return (
        report.findings.find((f) => f.finding_id === targetId) ??
        report.findings[0]
      );
    }
    return report.findings[0];
  }, [report, selectedFindingOverride, findingParam]);

  const selectedFindingId = activeFinding?.finding_id ?? "";

  // Generate an initial preview automatically once the finding is ready
  React.useEffect(() => {
    if (!activeFinding || draft !== null) return;
    let active = true;
    generateDraft({
      draft_type: draftType,
      finding: activeFinding,
      details: {},
      llm_mode: loadLlmMode(),
    }).then((res) => {
      if (active) setDraft(res);
    });
    return () => {
      active = false;
    };
  }, [activeFinding, draftType, draft]);

  if (report === undefined) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-28 w-full rounded-xl" />
        <Skeleton className="h-64 w-full rounded-xl" />
      </div>
    );
  }

  if (report === null) {
    return <ReportNotFoundState />;
  }

  if (!activeFinding) {
    return (
      <ReportNotFoundState title="No flagged clauses in this report to draft from" />
    );
  }

  async function handleGenerate(e: React.FormEvent) {
    e.preventDefault();
    if (!activeFinding) return;
    setGenerating(true);
    try {
      const parsedAmount = Number(amountInr);
      const res = await generateDraft({
        draft_type: draftType,
        finding: activeFinding,
        details: {
          user_name: userName.trim() || undefined,
          user_address: userAddress.trim() || undefined,
          other_party: otherParty.trim() || undefined,
          other_party_address: otherPartyAddress.trim() || undefined,
          dates: dates.trim() || undefined,
          amount_inr:
            amountInr.trim() !== "" && !Number.isNaN(parsedAmount)
              ? parsedAmount
              : undefined,
          facts: facts.trim() || undefined,
        },
        llm_mode: loadLlmMode(),
      });
      setDraft(res);
    } finally {
      setGenerating(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="beta">
            Beta — draft types pending confirmation
          </Badge>
          {(draft?.stub || report.meta?.stub) && <SampleDataBadge />}
        </div>
        <h1 className="font-heading text-2xl font-bold text-ink sm:text-3xl">
          Draft a Notice, Complaint or Email
        </h1>
        <p className="text-sm text-ink-muted">
          Fill in whatever details you have — anything left blank stays as a
          highlighted <code className="font-mono">[PLACEHOLDER]</code> for you
          to complete before sending.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-5 h-fit">
          <CardHeader className="pb-3">
            <CardTitle className="font-heading text-lg">
              Your Details (Optional)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleGenerate} className="space-y-4">
              <div>
                <label
                  htmlFor="draft-type"
                  className="mb-1 block text-xs font-medium text-ink-muted"
                >
                  Document type
                </label>
                <Select
                  id="draft-type"
                  value={draftType}
                  onChange={(e) => setDraftType(e.target.value as DraftType)}
                >
                  {Object.entries(DRAFT_LABELS).map(([k, label]) => (
                    <option key={k} value={k}>
                      {label}
                    </option>
                  ))}
                </Select>
              </div>

              {report.findings.length > 1 && (
                <div>
                  <label
                    htmlFor="draft-finding"
                    className="mb-1 block text-xs font-medium text-ink-muted"
                  >
                    Flagged clause
                  </label>
                  <Select
                    id="draft-finding"
                    value={selectedFindingId}
                    onChange={(e) => setSelectedFindingOverride(e.target.value)}
                  >
                    {report.findings.map((f) => (
                      <option key={f.finding_id} value={f.finding_id}>
                        {f.title}
                      </option>
                    ))}
                  </Select>
                </div>
              )}

              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-1">
                <div>
                  <label
                    htmlFor="user-name"
                    className="mb-1 block text-xs font-medium text-ink-muted"
                  >
                    Your full name
                  </label>
                  <Input
                    id="user-name"
                    placeholder="e.g. Ananya Iyer"
                    value={userName}
                    onChange={(e) => setUserName(e.target.value)}
                  />
                </div>
                <div>
                  <label
                    htmlFor="user-address"
                    className="mb-1 block text-xs font-medium text-ink-muted"
                  >
                    Your city / email / address
                  </label>
                  <Input
                    id="user-address"
                    placeholder="e.g. Chennai, ananya@example.com"
                    value={userAddress}
                    onChange={(e) => setUserAddress(e.target.value)}
                  />
                </div>
                <div>
                  <label
                    htmlFor="other-party"
                    className="mb-1 block text-xs font-medium text-ink-muted"
                  >
                    Company / service name
                  </label>
                  <Input
                    id="other-party"
                    placeholder="e.g. Example Streaming Pvt Ltd"
                    value={otherParty}
                    onChange={(e) => setOtherParty(e.target.value)}
                  />
                </div>
                <div>
                  <label
                    htmlFor="other-party-address"
                    className="mb-1 block text-xs font-medium text-ink-muted"
                  >
                    Company grievance email or address
                  </label>
                  <Input
                    id="other-party-address"
                    placeholder="e.g. grievance@example.invalid"
                    value={otherPartyAddress}
                    onChange={(e) => setOtherPartyAddress(e.target.value)}
                  />
                </div>
                <div className="grid gap-3 grid-cols-2">
                  <div>
                    <label
                      htmlFor="draft-dates"
                      className="mb-1 block text-xs font-medium text-ink-muted"
                    >
                      Date(s)
                    </label>
                    <Input
                      id="draft-dates"
                      placeholder="e.g. 12 Nov 2026"
                      value={dates}
                      onChange={(e) => setDates(e.target.value)}
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="draft-amount"
                      className="mb-1 block text-xs font-medium text-ink-muted"
                    >
                      Amount (INR)
                    </label>
                    <Input
                      id="draft-amount"
                      type="number"
                      min={0}
                      placeholder="e.g. 999"
                      value={amountInr}
                      onChange={(e) => setAmountInr(e.target.value)}
                    />
                  </div>
                </div>
                <div>
                  <label
                    htmlFor="draft-facts"
                    className="mb-1 block text-xs font-medium text-ink-muted"
                  >
                    Brief facts (what happened)
                  </label>
                  <Textarea
                    id="draft-facts"
                    rows={3}
                    placeholder="e.g. I tried to cancel 2 days before renewal, but the portal refused cancellation and debited INR 999."
                    value={facts}
                    onChange={(e) => setFacts(e.target.value)}
                    className="min-h-[84px]"
                  />
                </div>
              </div>

              <Button type="submit" className="w-full" disabled={generating}>
                {generating ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                    Generating draft...
                  </>
                ) : (
                  <>
                    <FilePenLine className="h-4 w-4" aria-hidden="true" />
                    Update draft
                  </>
                )}
              </Button>
            </form>
          </CardContent>
        </Card>

        <div className="lg:col-span-7">
          {!draft ? (
            <Skeleton className="h-96 w-full rounded-xl" />
          ) : (
            <DraftPreview draft={draft} />
          )}
        </div>
      </div>
    </div>
  );
}
