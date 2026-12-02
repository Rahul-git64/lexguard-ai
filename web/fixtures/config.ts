import type { Config } from "@/lib/api/types";

export const STUB_CONFIG: Config = {
  version: "2.0.0-draft.2-stub",
  doc_types: ["consumer_online"],
  llm_modes: ["api", "local"],
  draft_types: [
    "legal_notice",
    "consumer_complaint",
    "negotiation_email",
    "fair_clause",
  ],
};
