import type { Config } from "@/lib/api/types";

export const STUB_CONFIG: Config = {
  version: "2.0.0-draft.4-stub",
  doc_types: ["consumer_online"],
  llm_modes: ["api", "local"],
  draft_types: [
    "grievance_officer_complaint",
    "legal_notice",
    "consumer_complaint",
    "negotiation_email",
    "fair_clause",
  ],
  draft_type_status: {
    grievance_officer_complaint: "ready",
    legal_notice: "ready",
    consumer_complaint: "ready",
    negotiation_email: "stub",
    fair_clause: "stub",
  },
};
