import type { ClauseType } from "@/lib/api/types";

export const STUB_CLAUSE_TYPES: ClauseType[] = [
  {
    id: "auto_renewal_trap",
    name: "Automatic renewal & hidden billing",
    description:
      "Subscriptions that automatically renew and debit your account without clear prior notice or a simple one-click cancellation flow.",
    statute_ids: ["CPA-2019-s2-46", "CCPA-DP-2023-s2", "RBI-EMANDATE-2026"],
  },
  {
    id: "data_selling",
    name: "Sharing or selling personal data",
    description:
      "Broad clauses allowing a platform to share, monetise, or transfer your personal data to unnamed third-party marketers without specific consent.",
    statute_ids: ["DPDP-2023-s6", "DPDP-2023-s8", "IT-RULES-2011-r5"],
  },
  {
    id: "forced_arbitration",
    name: "One-sided arbitration & distant venue",
    description:
      "Terms forcing you to waive consumer courts and submit to arbitration appointed solely by the company in a distant city.",
    statute_ids: ["ICA-1872-s28", "CPA-2019-s2-46", "CPA-2019-s100"],
  },
  {
    id: "hidden_non_refundable_deposit",
    name: "Blanket no-refund & forfeiture terms",
    description:
      "Clauses declaring all fees, deposits, or unused subscription balances strictly non-refundable even when the company cancels or fails to deliver.",
    statute_ids: ["CPA-2019-s2-47", "ICA-1872-s74", "CPA-ECOM-2020-r4"],
  },
];
