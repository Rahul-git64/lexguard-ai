"use client";

import * as React from "react";
import Link from "next/link";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { Scale, Search, X } from "lucide-react";
import { Badge } from "@/components/ui/badge";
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
    searchCases({
      finding: activeFinding,
      query: query.trim() || undefined,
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
        <Skeleton className="h-24 w-full rounded-xl" />
        <Skeleton className="h-44 w-full rounded-xl" />
      </div>
    );
  }

  if (report === null) {
    return <ReportNotFoundState />;
  }

  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="font-heading text-2xl font-bold text-ink sm:text-3xl">
            Similar Real Cases &amp; Regulator Orders
          </h1>
          {response?.stub && <SampleDataBadge />}
        </div>
        <p className="text-sm text-ink-muted">
          Orders and judgments matched from our Indian consumer law library.
        </p>
      </div>

      {activeFinding && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-accent/30 bg-accent-soft/60 px-4 py-3 text-sm">
          <div>
            <span className="text-ink-muted">Matching clause: </span>
            <strong className="font-semibold text-ink">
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

      {/* Filters */}
      <Card>
        <CardContent className="p-4 sm:p-5">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              setRefreshTick((t) => t + 1);
            }}
            className="grid gap-3 sm:grid-cols-4"
          >
            <div className="sm:col-span-2">
              <label
                htmlFor="case-query"
                className="mb-1 block text-xs font-medium text-ink-muted"
              >
                Search keywords
              </label>
              <div className="relative">
                <Search
                  className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-muted"
                  aria-hidden="true"
                />
                <Input
                  id="case-query"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="e.g. auto-renewal, arbitration, dark pattern"
                  className="pl-9"
                />
              </div>
            </div>

            <div>
              <label
                htmlFor="forum-filter"
                className="mb-1 block text-xs font-medium text-ink-muted"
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
                <option value="regulator_order">Regulator Order (CCPA/RBI)</option>
                <option value="high_court">High Court</option>
                <option value="supreme_court">Supreme Court</option>
                <option value="tribunal">Tribunal</option>
              </Select>
            </div>

            <div>
              <label
                htmlFor="year-filter"
                className="mb-1 block text-xs font-medium text-ink-muted"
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
          <Skeleton className="h-44 w-full rounded-xl" />
          <Skeleton className="h-44 w-full rounded-xl" />
        </div>
      ) : !response || response.results.length === 0 ? (
        <Card>
          <CardContent className="flex flex-col items-center p-10 text-center">
            <Scale className="mb-3 h-8 w-8 text-ink-muted" aria-hidden="true" />
            <h2 className="font-heading text-lg font-semibold text-ink">
              {response?.note || "No close matches in our library"}
            </h2>
            <p className="mt-1.5 max-w-md text-sm text-ink-muted">
              We never invent cases to fill empty results. Try broadening your
              forum or year filter, or check the statute guidance on the finding
              page.
            </p>
            <div className="mt-4 flex flex-wrap gap-2">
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
              <Button size="sm" asChild>
                <Link href={`/report/${reportId}`}>Back to Report</Link>
              </Button>
            </div>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs text-ink-muted">
            <span>
              Showing {response.results.length} case
              {response.results.length === 1 ? "" : "s"}
            </span>
            <Badge variant="secondary" className="text-[11px]">
              Verified provenance only
            </Badge>
          </div>
          {response.results.map((item) => (
            <CaseCard key={item.case_id} item={item} fromReportId={reportId} />
          ))}
        </div>
      )}
    </div>
  );
}
