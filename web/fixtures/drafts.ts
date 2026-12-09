import type { DraftRequest, DraftResponse, LawRef } from "@/lib/api/types";

const DISCLAIMER =
  "SAMPLE draft template — informational only, not legal advice. Real grounded drafts come from /api/v2/draft once live.";

const SAMPLE_CITATIONS: LawRef[] = [
  {
    statute_id: "SAMPLE-STATUTE-1",
    name: "SAMPLE Statute 1 — real statute comes from the knowledge base",
    provision: "SAMPLE Provision 1 — real section comes from the knowledge base",
    plain_english:
      "SAMPLE explanation — real statutory citation comes from the knowledge base.",
    source_url: "https://example.invalid/sample-statute-1",
    verified: "pending",
  },
];

export function getStubDraft(req: DraftRequest): DraftResponse {
  const d = req.details ?? {};
  const placeholders: string[] = [];

  const val = (provided: string | number | undefined, token: string): string => {
    if (provided !== undefined && String(provided).trim() !== "") {
      return String(provided).trim();
    }
    placeholders.push(token);
    return token;
  };

  const userName = val(d.user_name, "[YOUR FULL NAME]");
  const userAddress = val(d.user_address, "[YOUR ADDRESS & EMAIL]");
  const otherParty = val(
    d.other_party,
    "[COMPANY NAME — e.g. Example Streaming Pvt Ltd]"
  );
  const otherPartyAddress = val(
    d.other_party_address,
    "[COMPANY GRIEVANCE CONTACT]"
  );
  const dates = val(d.dates, "[DATE OF SIGN-UP / DISPUTED EVENT]");
  const amount =
    d.amount_inr !== undefined && !Number.isNaN(d.amount_inr)
      ? `INR ${d.amount_inr}`
      : val(undefined, "[AMOUNT IN INR]");
  const facts = val(d.facts, "[BRIEF SUMMARY OF WHAT HAPPENED]");

  const typeLabelMap: Record<DraftRequest["draft_type"], string> = {
    grievance_officer_complaint: "SAMPLE Grievance Officer Complaint",
    legal_notice: "SAMPLE Legal Notice",
    consumer_complaint: "SAMPLE Consumer Complaint Outline",
    negotiation_email: "SAMPLE Negotiation Email",
    fair_clause: "SAMPLE Fair Replacement Clause",
  };

  return {
    title: `${typeLabelMap[req.draft_type]} — ${req.finding.title}`,
    body_markdown: `**${typeLabelMap[req.draft_type].toUpperCase()} (SAMPLE TEMPLATE)**

Date: [TODAY'S DATE]

**To:** ${otherParty} (${otherPartyAddress})
**From:** ${userName} (${userAddress})

### Flagged Clause
> "${req.finding.quote}"

### Details
- Relevant date(s): ${dates}
- Amount involved: ${amount}
- Facts: ${facts}

### Grounding Placeholder
SAMPLE body — real legal grounds, response timelines, and forum details will be populated from the verified knowledge base once /api/v2/draft is live.

Sincerely,
${userName}`,
    citations: SAMPLE_CITATIONS,
    placeholders: [...placeholders, "[TODAY'S DATE]"],
    disclaimer: DISCLAIMER,
    stub: true,
  };
}
