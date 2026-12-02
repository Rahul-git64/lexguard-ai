import type { ClauseType } from "@/lib/api/types";

export const STUB_CLAUSE_TYPES: ClauseType[] = [
  {
    id: "auto_renewal_trap",
    name: "SAMPLE clause type — automatic renewal",
    description:
      "SAMPLE description — real clause definitions come from /api/v2/knowledge/clause-types.",
    statute_ids: ["SAMPLE-STATUTE-1"],
  },
  {
    id: "data_selling",
    name: "SAMPLE clause type — personal data sharing",
    description:
      "SAMPLE description — real clause definitions come from /api/v2/knowledge/clause-types.",
    statute_ids: ["SAMPLE-STATUTE-2"],
  },
  {
    id: "forced_arbitration",
    name: "SAMPLE clause type — forced arbitration",
    description:
      "SAMPLE description — real clause definitions come from /api/v2/knowledge/clause-types.",
    statute_ids: ["SAMPLE-STATUTE-3"],
  },
  {
    id: "hidden_non_refundable_deposit",
    name: "SAMPLE clause type — blanket no-refund",
    description:
      "SAMPLE description — real clause definitions come from /api/v2/knowledge/clause-types.",
    statute_ids: ["SAMPLE-STATUTE-4"],
  },
];
