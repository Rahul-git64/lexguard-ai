import type {
  CaseDetail,
  CaseSearchRequest,
  CaseSearchResponse,
} from "@/lib/api/types";

const DISCLAIMER =
  "SAMPLE CASE — not a real case. Stub data for UI verification only; do not cite.";

export const STUB_CASES: CaseDetail[] = [
  {
    case_id: "sample-case-1",
    title:
      "SAMPLE CASE — not a real case: Consumer vs. Example Digital Media (Auto-Renewal Subscription Trap)",
    forum: "District Consumer Disputes Redressal Commission (Sample Bench)",
    forum_type: "consumer_commission",
    date: "2024-08-14",
    citation: "CC/SAMPLE/2024/104",
    outcome:
      "Commission directed full refund of INR 3,996 auto-debited charges plus INR 10,000 compensation for deceptive 72-hour lock-in.",
    penalty: "INR 3,996 refund + INR 10,000 compensation + INR 5,000 litigation costs",
    relevance: 0.94,
    matched_passage:
      "Imposing an artificial 72-hour cancellation freeze prior to automatic renewal without a conspicuous 24-hour pre-debit alert constitutes an unfair trade practice and a subscription trap.",
    source_url: "https://example.invalid/sample-case-1",
    summary:
      "Sample order illustrating how consumer commissions evaluate automatic renewal clauses paired with opaque cancellation deadlines.",
    key_passages: [
      "Imposing an artificial 72-hour cancellation freeze prior to automatic renewal without a conspicuous 24-hour pre-debit alert constitutes an unfair trade practice and a subscription trap.",
      "Click-wrap acceptance of buried renewal terms does not excuse non-compliance with RBI e-mandate notification safeguards.",
    ],
    statute_ids: ["CPA-2019-s2-46", "CCPA-DP-2023-s2", "RBI-EMANDATE-2026"],
    clause_types: ["auto_renewal_trap"],
  },
  {
    case_id: "sample-case-2",
    title:
      "SAMPLE CASE — not a real case: In re Example App Services (CCPA Dark Patterns Inquiry)",
    forum: "Central Consumer Protection Authority (Sample Order)",
    forum_type: "regulator_order",
    date: "2025-02-19",
    citation: "CCPA/SAMPLE/2025/018",
    outcome:
      "Regulator ordered discontinuation of forced bundled consent and directed clear opt-out toggles for recurring charges.",
    penalty: "INR 5,00,000 regulatory penalty + mandatory UI corrective order",
    relevance: 0.87,
    matched_passage:
      "Bundling third-party data monetisation and perpetual renewal consent into a single non-negotiable 'I Agree' prompt violates consumer autonomy.",
    source_url: "https://example.invalid/sample-case-2",
    summary:
      "Sample regulatory order showing how dark-pattern rules apply to bundled subscription and data-sharing consent.",
    key_passages: [
      "Bundling third-party data monetisation and perpetual renewal consent into a single non-negotiable 'I Agree' prompt violates consumer autonomy.",
      "Platforms must provide a symmetric, equally prominent path to cancel paid plans.",
    ],
    statute_ids: ["CCPA-DP-2023-s2", "DPDP-2023-s6"],
    clause_types: ["auto_renewal_trap", "data_selling"],
  },
  {
    case_id: "sample-case-3",
    title:
      "SAMPLE CASE — not a real case: A. Kumar vs. Example Cloud Subscriptions Pvt Ltd",
    forum: "High Court (Sample Appellate Jurisdiction)",
    forum_type: "high_court",
    date: "2023-11-06",
    citation: "WP(C)/SAMPLE/2023/412",
    outcome:
      "Court held that a company-appointed sole arbitrator clause in consumer click-wrap terms does not bar Consumer Commission jurisdiction.",
    penalty: "Arbitration objection dismissed; consumer complaint restored",
    relevance: 0.82,
    matched_passage:
      "A unilateral arbitration clause empowering one contracting party to nominate the sole arbitrator in a distant seat is unenforceable against an individual consumer.",
    source_url: "https://example.invalid/sample-case-3",
    summary:
      "Sample appellate ruling affirming Section 100 of CPA 2019 over unilateral boilerplate arbitration clauses.",
    key_passages: [
      "A unilateral arbitration clause empowering one contracting party to nominate the sole arbitrator in a distant seat is unenforceable against an individual consumer.",
      "Section 100 preserves statutory consumer remedies notwithstanding standard-form forum selection.",
    ],
    statute_ids: ["CPA-2019-s100", "ICA-1872-s28"],
    clause_types: ["forced_arbitration"],
  },
  {
    case_id: "sample-case-4",
    title:
      "SAMPLE CASE — not a real case: Consumer Welfare Forum vs. Example Fitness Pass",
    forum: "State Consumer Disputes Redressal Commission (Sample Bench)",
    forum_type: "consumer_commission",
    date: "2024-05-22",
    citation: "FA/SAMPLE/2024/077",
    outcome:
      "Commission struck down a blanket no-refund clause where the service provider discontinued features mid-term.",
    penalty: "Pro-rata refund + INR 15,000 compensation",
    relevance: 0.78,
    matched_passage:
      "A clause forfeiting 100% of advance fees even upon termination or service discontinuation by the provider is manifestly one-sided under Section 2(46).",
    source_url: "https://example.invalid/sample-case-4",
    summary:
      "Sample judgment addressing blanket non-refundable deposit and advance-fee clauses.",
    key_passages: [
      "A clause forfeiting 100% of advance fees even upon termination or service discontinuation by the provider is manifestly one-sided under Section 2(46).",
    ],
    statute_ids: ["CPA-2019-s2-46", "CPA-ECOM-2020-r4"],
    clause_types: ["hidden_non_refundable_deposit"],
  },
];

export function searchStubCases(req: CaseSearchRequest): CaseSearchResponse {
  let matches = [...STUB_CASES];

  if (req.finding?.clause_type) {
    const ct = req.finding.clause_type;
    const filtered = matches.filter((c) => c.clause_types?.includes(ct));
    matches = filtered.length > 0 ? filtered : matches;
  }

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
        c.matched_passage.toLowerCase().includes(q) ||
        c.forum.toLowerCase().includes(q) ||
        (c.outcome ?? "").toLowerCase().includes(q)
    );
  }

  const limit = req.top_k ?? 5;
  const sliced = matches.slice(0, limit);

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
