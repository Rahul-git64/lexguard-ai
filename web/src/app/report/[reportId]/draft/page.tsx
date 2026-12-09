"use client";

import * as React from "react";
import { useParams, useSearchParams } from "next/navigation";
import { Skeleton } from "@/components/ui/input";
import { ReportNotFoundState } from "@/components/layout/ReportNotFoundState";
import {
  DraftStepChoose,
  READY_DRAFT_CARDS,
} from "@/components/draft/DraftStepChoose";
import { DraftStepDetails } from "@/components/draft/DraftStepDetails";
import { DraftLetterView } from "@/components/draft/DraftLetterView";
import { generateDraft, getConfig } from "@/lib/api/client";
import type {
  Config,
  DraftDetails,
  DraftRequest,
  DraftResponse,
  DraftType,
  Finding,
  MissingField,
  RemedyWanted,
} from "@/lib/api/types";
import {
  clearDraftDetails,
  loadDraftDetails,
  loadLlmMode,
  saveDraftDetails,
} from "@/lib/storage";
import { useSessionReport } from "@/lib/useReportSession";
import { cn } from "@/lib/utils";

type DraftStep = 1 | 2 | 3;

const STRING_DETAIL_FIELDS = new Set([
  "user_name",
  "user_address",
  "other_party",
  "other_party_address",
  "dates",
  "facts",
  "user_email",
  "user_phone",
  "order_or_account_id",
  "purchase_date",
  "problem_date",
  "place",
  "letter_date",
  "remedy_details",
]);

function buildDetailsPayload(fields: Record<string, string>): DraftDetails {
  const details: Record<string, unknown> = {};

  for (const [key, raw] of Object.entries(fields)) {
    const val = raw.trim();
    if (!val) continue;

    if (key === "contact") {
      if (val.includes("@")) {
        details.user_email = val;
      } else {
        details.user_phone = val;
      }
    } else if (key === "reply_within_days") {
      const n = Math.round(Number(val));
      if (!Number.isNaN(n) && n >= 1 && n <= 365) {
        details.reply_within_days = n;
      }
    } else if (key === "amount_inr") {
      const n = Number(val);
      if (!Number.isNaN(n) && n >= 0) {
        details.amount_inr = n;
      }
    } else if (key === "documents") {
      const docs = val
        .split(/\r?\n/)
        .map((s) => s.trim())
        .filter(Boolean);
      if (docs.length > 0) {
        details.documents = docs;
      }
    } else if (STRING_DETAIL_FIELDS.has(key)) {
      details[key] = val;
    }
  }

  return details as DraftDetails;
}

export default function DraftPage() {
  const params = useParams<{ reportId: string }>();
  const searchParams = useSearchParams();
  const reportId = params?.reportId ?? "";
  const findingParam = searchParams.get("finding");
  const typeParam = searchParams.get("type") as DraftType | null;

  const report = useSessionReport(reportId);
  const [config, setConfig] = React.useState<Config | null>(null);

  React.useEffect(() => {
    let active = true;
    getConfig().then((res) => {
      if (active) setConfig(res);
    });
    return () => {
      active = false;
    };
  }, []);

  const readyTypes: DraftType[] = React.useMemo(() => {
    if (!config) return [];
    const statusMap = config.draft_type_status;
    if (statusMap) {
      return READY_DRAFT_CARDS.map((c) => c.id).filter(
        (id) => statusMap[id] === "ready"
      );
    }
    return READY_DRAFT_CARDS.map((c) => c.id).filter((id) =>
      config.draft_types.includes(id)
    );
  }, [config]);

  // Hydrate saved browser-only details from sessionStorage once (never pre-fill fake data)
  const [initialSaved] = React.useState(() => loadDraftDetails(reportId));

  const [step, setStep] = React.useState<DraftStep>(1);
  const [selectedTypeOverride, setSelectedTypeOverride] =
    React.useState<DraftType | null>(() => {
      if (
        typeParam &&
        READY_DRAFT_CARDS.some((c) => c.id === typeParam)
      ) {
        return typeParam;
      }
      if (
        initialSaved?.draft_type &&
        READY_DRAFT_CARDS.some((c) => c.id === initialSaved.draft_type)
      ) {
        return initialSaved.draft_type;
      }
      return null;
    });

  const selectedType: DraftType =
    selectedTypeOverride && readyTypes.includes(selectedTypeOverride)
      ? selectedTypeOverride
      : readyTypes[0] ?? "grievance_officer_complaint";

  const [selectedFindingOverride, setSelectedFindingOverride] = React.useState<
    string[] | null
  >(null);

  const selectedFindingIds = React.useMemo(() => {
    if (!report || report.findings.length === 0) return [];
    const validIds = new Set(report.findings.map((f) => f.finding_id));
    if (selectedFindingOverride) {
      const filtered = selectedFindingOverride.filter((id) => validIds.has(id));
      if (filtered.length > 0) return filtered;
    }
    if (findingParam && validIds.has(findingParam)) {
      return [findingParam];
    }
    return [report.findings[0].finding_id];
  }, [report, selectedFindingOverride, findingParam]);

  const [fields, setFields] = React.useState<Record<string, string>>(
    () => initialSaved?.fields ?? {}
  );
  const [signed, setSigned] = React.useState<boolean>(
    () => initialSaved?.signed ?? true
  );
  const [claimValueInr, setClaimValueInr] = React.useState<string>(
    () => initialSaved?.claim_value_inr ?? ""
  );
  const [remedyWanted, setRemedyWanted] = React.useState<RemedyWanted[]>(
    () => initialSaved?.remedy_wanted ?? []
  );
  const [allowBlanks, setAllowBlanks] = React.useState<boolean>(
    () => initialSaved?.allow_blanks ?? false
  );
  const [rephraseFacts, setRephraseFacts] = React.useState<boolean>(
    () => initialSaved?.rephrase_facts ?? false
  );

  const [askedFields, setAskedFields] = React.useState<MissingField[]>([]);
  const [draft, setDraft] = React.useState<DraftResponse | null>(null);
  const [lastDraftRequest, setLastDraftRequest] =
    React.useState<DraftRequest | null>(null);
  const [submitting, setSubmitting] = React.useState(false);
  const [step1Error, setStep1Error] = React.useState<string | null>(null);
  const [step2Notice, setStep2Notice] = React.useState<string | null>(null);

  // Persist user-entered details in sessionStorage alongside the report
  React.useEffect(() => {
    if (!reportId) return;
    const hasAny =
      Object.values(fields).some((v) => v.trim() !== "") ||
      claimValueInr.trim() !== "" ||
      remedyWanted.length > 0 ||
      allowBlanks;
    if (!hasAny) return;
    saveDraftDetails(reportId, {
      draft_type: selectedType,
      fields,
      signed,
      claim_value_inr: claimValueInr,
      remedy_wanted: remedyWanted,
      allow_blanks: allowBlanks,
      rephrase_facts: rephraseFacts,
    });
  }, [
    reportId,
    selectedType,
    fields,
    signed,
    claimValueInr,
    remedyWanted,
    allowBlanks,
    rephraseFacts,
  ]);

  if (report === undefined || config === null) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-24 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  if (report === null) {
    return <ReportNotFoundState />;
  }

  if (report.findings.length === 0) {
    return (
      <ReportNotFoundState title="No flagged clauses in this report to draft from" />
    );
  }

  const selectedFindings: Finding[] = report.findings.filter((f) =>
    selectedFindingIds.includes(f.finding_id)
  );
  const primaryFinding = selectedFindings[0] ?? report.findings[0];

  function buildRequestPayload(overrideAllowBlanks?: boolean): DraftRequest {
    const parsedClaim = Number(claimValueInr);
    const validClaim =
      claimValueInr.trim() !== "" &&
      !Number.isNaN(parsedClaim) &&
      parsedClaim >= 0
        ? parsedClaim
        : undefined;

    return {
      draft_type: selectedType,
      finding: primaryFinding,
      findings: selectedFindings.length > 1 ? selectedFindings : undefined,
      details: buildDetailsPayload(fields),
      signed,
      claim_value_inr: validClaim,
      remedy_wanted: remedyWanted.length > 0 ? remedyWanted : undefined,
      allow_blanks: overrideAllowBlanks ?? allowBlanks,
      rephrase_facts:
        config && config.llm_modes.length > 0 ? rephraseFacts : false,
      llm_mode: loadLlmMode(),
    };
  }

  function handleToggleFinding(id: string) {
    const next = selectedFindingIds.includes(id)
      ? selectedFindingIds.filter((x) => x !== id)
      : [...selectedFindingIds, id];
    if (next.length > 0) {
      setSelectedFindingOverride(next);
    }
  }

  async function handleStep1Continue() {
    setSubmitting(true);
    setStep1Error(null);
    setStep2Notice(null);
    try {
      // Probe what this draft type needs first (with whatever details the user already has)
      const req = buildRequestPayload();
      const res = await generateDraft(req);
      if (res.metadata?.status === "needs_details") {
        setAskedFields(res.missing_fields ?? []);
        setStep(2);
      } else {
        // Also fetch the full field list if user later clicks "Edit details"
        if (askedFields.length === 0) {
          const probe = await generateDraft({
            draft_type: selectedType,
            finding: primaryFinding,
            details: {},
            allow_blanks: false,
            rephrase_facts: false,
            llm_mode: loadLlmMode(),
          });
          if (probe.missing_fields && probe.missing_fields.length > 0) {
            setAskedFields(probe.missing_fields);
          }
        }
        setDraft(res);
        setLastDraftRequest(req);
        setStep(3);
      }
    } catch {
      setStep1Error(
        "Could not reach the drafter right now. Please try again in a moment."
      );
    } finally {
      setSubmitting(false);
    }
  }

  async function handleStep2Submit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setStep2Notice(null);
    try {
      const req = buildRequestPayload();
      const res = await generateDraft(req);
      if (res.metadata?.status === "needs_details") {
        const remaining = res.missing_fields ?? [];
        if (remaining.length > 0) {
          // Keep previously shown fields plus any newly reported ones
          setAskedFields((prev) => {
            const byId = new Map(prev.map((m) => [m.field, m]));
            for (const m of remaining) byId.set(m.field, m);
            return Array.from(byId.values());
          });
        }
        setStep2Notice(
          `Please answer the ${remaining.length} remaining required question${remaining.length === 1 ? "" : "s"} below, or tick "Draft with blanks for anything I skip".`
        );
      } else {
        setDraft(res);
        setLastDraftRequest(req);
        setStep(3);
      }
    } catch {
      setStep2Notice(
        "Could not build your draft right now. Please check your connection and try again."
      );
    } finally {
      setSubmitting(false);
    }
  }

  function handleClearDetails() {
    clearDraftDetails(reportId);
    setFields({});
    setSigned(true);
    setClaimValueInr("");
    setRemedyWanted([]);
    setAllowBlanks(false);
    setRephraseFacts(false);
    setStep2Notice(null);
  }

  const activeCard =
    READY_DRAFT_CARDS.find((c) => c.id === selectedType) ??
    READY_DRAFT_CARDS[0];

  const STEPS: { num: DraftStep; label: string }[] = [
    { num: 1, label: "Choose" },
    { num: 2, label: "Your details" },
    { num: 3, label: "Your draft" },
  ];

  return (
    <div className="space-y-6">
      <div className="space-y-3 print:hidden">
        <span className="label-caps block">DRAFTER</span>
        <h1 className="font-serif text-2xl font-bold text-[var(--ink)] sm:text-3xl">
          Draft a Complaint or Legal Notice
        </h1>

        {/* 3-step progress strip */}
        <nav aria-label="Drafting steps" className="pt-1">
          <ol className="flex flex-wrap items-center gap-2 sm:gap-4 text-xs">
            {STEPS.map((s, idx) => {
              const isCurrent = step === s.num;
              const isDone = step > s.num;
              const canJump =
                s.num === 1 ||
                (s.num === 2 && askedFields.length > 0) ||
                (s.num === 3 && draft !== null);
              return (
                <li key={s.num} className="flex items-center gap-2">
                  <button
                    type="button"
                    disabled={!canJump}
                    onClick={() => canJump && setStep(s.num)}
                    aria-current={isCurrent ? "step" : undefined}
                    className={cn(
                      "inline-flex items-center gap-1.5 rounded-[2px] border px-2.5 py-1 font-medium transition-colors",
                      isCurrent
                        ? "border-[var(--pen)] bg-[var(--paper-warm)] text-[var(--pen)]"
                        : isDone
                          ? "border-[var(--rule)] bg-[var(--paper)] text-[var(--ink)] hover:border-[var(--ink-muted)] cursor-pointer"
                          : "border-transparent text-[var(--ink-faint)] disabled:cursor-default"
                    )}
                  >
                    <span className="font-mono text-[11px]">{s.num}.</span>
                    <span>{s.label}</span>
                  </button>
                  {idx < STEPS.length - 1 && (
                    <span aria-hidden="true" className="text-[var(--rule)]">
                      /
                    </span>
                  )}
                </li>
              );
            })}
          </ol>
        </nav>
      </div>

      {step === 1 && (
        <DraftStepChoose
          availableTypes={readyTypes}
          selectedType={selectedType}
          onSelectType={(t) => {
            setSelectedTypeOverride(t);
            setAskedFields([]);
          }}
          findings={report.findings}
          selectedFindingIds={selectedFindingIds}
          onToggleFinding={handleToggleFinding}
          submitting={submitting}
          error={step1Error}
          onContinue={handleStep1Continue}
        />
      )}

      {step === 2 && (
        <DraftStepDetails
          draftTypeLabel={activeCard.title}
          missingFields={askedFields}
          fields={fields}
          onFieldChange={(field, value) =>
            setFields((prev) => ({ ...prev, [field]: value }))
          }
          signed={signed}
          onSignedChange={setSigned}
          claimValueInr={claimValueInr}
          onClaimValueChange={setClaimValueInr}
          remedyWanted={remedyWanted}
          onToggleRemedy={(r) =>
            setRemedyWanted((prev) =>
              prev.includes(r) ? prev.filter((x) => x !== r) : [...prev, r]
            )
          }
          allowBlanks={allowBlanks}
          onAllowBlanksChange={setAllowBlanks}
          showRephraseOption={config.llm_modes.length > 0}
          rephraseFacts={rephraseFacts}
          onRephraseFactsChange={setRephraseFacts}
          submitting={submitting}
          validationNotice={step2Notice}
          onBack={() => {
            setStep2Notice(null);
            setStep(1);
          }}
          onClearDetails={handleClearDetails}
          onSubmit={handleStep2Submit}
        />
      )}

      {step === 3 && draft && lastDraftRequest && (
        <DraftLetterView
          draft={draft}
          draftRequest={lastDraftRequest}
          onEditDetails={() => {
            setStep2Notice(null);
            setStep(2);
          }}
        />
      )}
    </div>
  );
}
