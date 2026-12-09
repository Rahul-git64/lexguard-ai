import type {
  CaseDetail,
  CaseSearchRequest,
  CaseSearchResponse,
} from "@/lib/api/types";

const DISCLAIMER =
  "SAMPLE CASE — not a real case. Stub data for UI verification only; do not cite.";

export const STUB_CASES: CaseDetail[] = [
  {
    case_id: "sample-case",
    title:
      "SAMPLE CASE — not a real case: Example Consumer vs. Example Streaming Pvt Ltd",
    forum: "SAMPLE Forum — real forum comes from the case library",
    forum_type: "consumer_commission",
    date: "2024-01-15",
    citation: "SAMPLE-CITATION-001",
    outcome:
      "SAMPLE outcome — real case outcomes come from verified orders in the case library.",
    penalty: "SAMPLE penalty — not a real order",
    relevance: 0.9,
    matched_passage:
      "SAMPLE passage — real verbatim passages from verified consumer orders will appear here once the case library is connected.",
    source_url: "https://example.invalid/sample-case",
    summary:
      "SAMPLE summary — placeholder record used only when the live case library is unavailable.",
    key_passages: [
      "SAMPLE passage 1 — real verbatim passages come from the verified case library.",
      "SAMPLE passage 2 — no invented facts or citations are shown as real.",
    ],
    statute_ids: ["SAMPLE-STATUTE-1"],
    clause_types: [
      "auto_renewal_trap",
      "data_selling",
      "forced_arbitration",
      "hidden_non_refundable_deposit",
    ],
  },
];

export function searchStubCases(req: CaseSearchRequest): CaseSearchResponse {
  let matches = [...STUB_CASES];

  if (req.filters?.forum_type) {
    matches = matches.filter((c) => c.forum_type === req.filters?.forum_type);
  }

  if (req.filters?.year_from) {
    const yearFrom = req.filters.year_from;
    matches = matches.filter((c) => Number(c.date.slice(0, 4)) >= yearFrom);
  }

  if (req.query && req.query.trim().length > 0) {
    const q = req.query.trim().toLowerCase();
    matches = matches.filter(
      (c) =>
        c.title.toLowerCase().includes(q) ||
        (c.matched_passage ?? "").toLowerCase().includes(q) ||
        c.forum.toLowerCase().includes(q)
    );
  }

  const limit = req.top_k ?? 5;
  const sliced = matches.slice(0, limit).map((c) => ({
    ...c,
    relevance: c.relevance ?? 0,
    matched_passage: c.matched_passage ?? "",
  }));

  return {
    results: sliced,
    note: sliced.length === 0 ? "No close matches in our library" : undefined,
    disclaimer: DISCLAIMER,
    stub: true,
  };
}

export function getStubCaseDetail(caseId: string): CaseDetail | null {
  return STUB_CASES.find((c) => c.case_id === caseId) ?? null;
}
