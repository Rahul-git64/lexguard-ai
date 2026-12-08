"use client";

import * as React from "react";
import Link from "next/link";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input, Skeleton } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { SampleDataBadge } from "@/components/layout/SampleDataBadge";
import { ReportNotFoundState } from "@/components/layout/ReportNotFoundState";
import { CaseCard } from "@/components/cases/CaseCard";
import { searchCases } from "@/lib/api/client";
import type { CaseSearchResponse, Finding } from "@/lib/api/types";
import { useSessionReport } from "@/lib/useReportSession";

type ForumFilter =
  | ""
  | "consumer_commission"
  | "regulator_order"
  | "high_court"
  | "supreme_court"
  | "tribunal";

export default function ReportCasesPage() {
  const params = useParams<{ reportId: string }>();
  const searchParams = useSearchParams();
  const router = useRouter();
  const reportId = params?.reportId ?? "";
  const findingParam = searchParams.get("finding");

  const report = useSessionReport(reportId);
  const [query, setQuery] = React.useState("");
  const [forumType, setForumType] = React.useState<ForumFilter>("");
  const [yearFrom, setYearFrom] = React.useState<string>("");
  const [refreshTick, setRefreshTick] = React.useState(0);
  const [searchState, setSearchState] = React.useState<{
    key: string;
    data: CaseSearchResponse;
  } | null>(null);

  const activeFinding: Finding | undefined = React.useMemo(() => {
    if (!report || !findingParam) return undefined;
    return report.findings.find((f) => f.finding_id === findingParam);
  }, [report, findingParam]);

  const parsedYear = Number(yearFrom);
  const validYear =
    yearFrom && !Number.isNaN(parsedYear) ? parsedYear : undefined;
  const searchKey = report
    ? `${report.report_id}:${activeFinding?.finding_id ?? ""}:${query.trim()}:${forumType}:${validYear ?? ""}:${refreshTick}`
    : null;

  React.useEffect(() => {
    if (!report || !searchKey) return;
    let active = true;
    const fallbackQuery =
      !activeFinding && !query.trim() && report.findings.length > 0
        ? report.findings
            .slice(0, 3)
            .map((f) => f.title)
            .join(" ")
        : undefined;
    searchCases({
      finding: activeFinding,
      query: query.trim() || fallbackQuery,
      top_k: 10,
      filters:
        forumType || validYear
          ? {
              forum_type: forumType || undefined,
              year_from: validYear,
            }
          : undefined,
    }).then((res) => {
      if (active) setSearchState({ key: searchKey, data: res });
    });

    return () => {
      active = false;
    };
  }, [report, searchKey, activeFinding, query, forumType, validYear]);

  const response =
    searchKey && searchState?.key === searchKey ? searchState.data : null;
  const loading = Boolean(searchKey && !response);

  if (report === undefined) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-24 w-full" />
        <Skeleton className="h-44 w-full" />
      </div>
    );
  }

  if (report === null) {
    return <ReportNotFoundState />;
  }

  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <span className="label-caps block">CASE LIBRARY</span>
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="font-serif text-2xl font-bold text-[var(--ink)] sm:text-3xl">
            Similar Real Cases &amp; Regulator Orders
          </h1>
          {response?.stub && <SampleDataBadge />}
        </div>
        <p className="text-sm text-[var(--ink-muted)]">
          Orders and judgments matched from our Indian consumer law library.
        </p>
      </div>

      {activeFinding && (
        <div className="flex flex-wrap items-center justify-between gap-2 border border-[var(--rule)] bg-[var(--paper-warm)] px-4 py-3 text-sm">
          <div>
            <span className="text-[var(--ink-muted)]">Matching mark: </span>
            <strong className="font-semibold text-[var(--ink)]">
              {activeFinding.title}
            </strong>
          </div>
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={() => router.push(`/report/${reportId}/cases`)}
          >
            <X className="h-3.5 w-3.5" aria-hidden="true" />
            Show all document issues
          </Button>
        </div>
      )}

      {/* Underline Filter Bar */}
      <Card>
        <CardContent className="p-4 sm:p-5">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              setRefreshTick((t) => t + 1);
            }}
            className="grid gap-4 sm:grid-cols-4"
          >
            <div className="sm:col-span-2">
              <label
                htmlFor="case-query"
                className="mb-1 block text-xs text-[var(--ink-faint)]"
              >
                Search keywords
              </label>
              <Input
                id="case-query"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g. auto-renewal, arbitration, dark pattern"
              />
            </div>

            <div>
              <label
                htmlFor="forum-filter"
                className="mb-1 block text-xs text-[var(--ink-faint)]"
              >
                Forum type
              </label>
              <Select
                id="forum-filter"
                value={forumType}
                onChange={(e) => setForumType(e.target.value as ForumFilter)}
              >
                <option value="">All forums</option>
                <option value="consumer_commission">Consumer Commission</option>
                <option value="regulator_order">
                  Regulator Order (CCPA/RBI)
                </option>
                <option value="high_court">High Court</option>
                <option value="supreme_court">Supreme Court</option>
                <option value="tribunal">Tribunal</option>
              </Select>
            </div>

            <div>
              <label
                htmlFor="year-filter"
                className="mb-1 block text-xs text-[var(--ink-faint)]"
              >
                From year
              </label>
              <Select
                id="year-filter"
                value={yearFrom}
                onChange={(e) => setYearFrom(e.target.value)}
              >
                <option value="">Any year</option>
                <option value="2025">2025+</option>
                <option value="2024">2024+</option>
                <option value="2023">2023+</option>
                <option value="2020">2020+</option>
              </Select>
            </div>
          </form>
        </CardContent>
      </Card>

      {loading ? (
        <div className="space-y-4">
          <Skeleton className="h-44 w-full" />
          <Skeleton className="h-44 w-full" />
        </div>
      ) : !response || response.results.length === 0 ? (
        <div className="rounded-[2px] border border-dashed border-[var(--rule)] bg-[var(--paper-warm)] p-8 text-center space-y-3">
          <h2 className="font-serif text-xl font-bold text-[var(--ink)]">
            {response?.note || "No close matches in our library for this clause."}
          </h2>
          <p className="mx-auto max-w-md text-sm leading-relaxed text-[var(--ink-muted)]">
            LexGuard only cites verified Indian consumer orders and court
            judgments — we never invent cases to fill empty results. Try
            broadening your search or check the statute guidance on the finding
            page.
          </p>
          <div className="pt-2 flex flex-wrap justify-center gap-2.5">
            {(query || forumType || yearFrom) && (
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() => {
                  setQuery("");
                  setForumType("");
                  setYearFrom("");
                }}
              >
                Reset filters
              </Button>
            )}
            <Button size="sm" asChild>
              <Link href={`/report/${reportId}`}>Back to Report</Link>
            </Button>
          </div>
        </div>
      ) : (
        <div className="space-y-5 pt-2">
          <div className="flex items-center justify-between text-xs text-[var(--ink-faint)]">
            <span>
              Showing {response.results.length} case
              {response.results.length === 1 ? "" : "s"}
            </span>
            <span className="label-caps text-[11px]">
              VERIFIED PROVENANCE ONLY
            </span>
          </div>
          {response.results.map((item) => (
            <CaseCard key={item.case_id} item={item} fromReportId={reportId} />
          ))}
        </div>
      )}
    </div>
  );
}
