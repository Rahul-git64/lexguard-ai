import type { DraftRequest, DraftResponse, LawRef } from "@/lib/api/types";

const DISCLAIMER =
  "Informational template only — not legal advice. Review every bracketed [PLACEHOLDER] and verify facts before sending or filing.";

const SAMPLE_CITATIONS: LawRef[] = [
  {
    statute_id: "CPA-2019-s2-46",
    name: "Consumer Protection Act, 2019",
    provision: "Section 2(46) — Unfair Contract",
    plain_english:
      "Contracts with manifestly unreasonable charges, unilateral cancellation barriers, or unfair forfeiture are voidable.",
    source_url: "https://www.indiacode.nic.in/",
    verified: "checked_by_team",
  },
  {
    statute_id: "CCPA-DP-2023-s2",
    name: "Guidelines for Prevention and Regulation of Dark Patterns, 2023",
    provision: "Annexure 1, Clause 5 — Subscription Trap",
    plain_english:
      "Prohibits making subscription cancellation difficult or charging recurring amounts silently.",
    source_url: "https://consumeraffairs.nic.in/",
    verified: "checked_by_team",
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
  const otherParty = val(d.other_party, "[COMPANY NAME — e.g. Example Streaming Pvt Ltd]");
  const otherPartyAddress = val(
    d.other_party_address,
    "[COMPANY GRIEVANCE OFFICER EMAIL / REGISTERED ADDRESS]"
  );
  const dates = val(d.dates, "[DATE OF SIGN-UP / DISPUTED CHARGE]");
  const amount =
    d.amount_inr !== undefined && !Number.isNaN(d.amount_inr)
      ? `INR ${d.amount_inr}`
      : val(undefined, "[AMOUNT IN INR]");
  const facts = val(
    d.facts,
    "[DESCRIBE WHEN YOU TRIED TO CANCEL OR WHAT HAPPENED]"
  );

  if (req.draft_type === "negotiation_email") {
    return {
      title: `Negotiation Email — ${req.finding.title}`,
      body_markdown: `Subject: Clarification & Waiver Request Regarding ${req.finding.title}

Dear Grievance Officer / Support Team at ${otherParty},

I am reviewing (or hold) an account under the terms for ${otherParty} dated ${dates}. I noticed the following clause:

> "${req.finding.quote}"

Under Indian consumer protection standards (including Section 2(46) of the Consumer Protection Act, 2019 and the CCPA Dark Patterns Guidelines, 2023), this provision creates an unfair barrier for consumers.

Before I proceed (or continue my plan of ${amount}), please confirm in writing:
1. That I can cancel anytime with immediate effect at the end of the current cycle, without a lock-in penalty.
2. Details: ${facts}

Kindly reply within 7 days.

Sincerely,
${userName}
${userAddress}`,
      citations: SAMPLE_CITATIONS,
      placeholders,
      disclaimer: DISCLAIMER,
      stub: true,
    };
  }

  if (req.draft_type === "fair_clause") {
    return {
      title: `Suggested Fair Replacement Clause — ${req.finding.clause_type}`,
      body_markdown: `### Existing Clause Flagged
> "${req.finding.quote}"

### Proposed Fair Clause (for ${otherParty})
1. **Clear Consent & Pre-Debit Notice:** Renewal occurs only with explicit opt-in, and ${otherParty} shall send an SMS/email reminder at least 24 hours before any recurring debit of ${amount}.
2. **One-Click Cancellation:** Users may cancel at any time up to the billing timestamp through a single clear link in account settings without lock-in windows.
3. **Pro-Rata Fairness & Statutory Rights:** Unused prepaid balances upon unilateral service termination are refunded pro-rata, and statutory rights before Consumer Commissions remain unaffected.

Prepared for reference by: ${userName} (${dates})`,
      citations: SAMPLE_CITATIONS,
      placeholders,
      disclaimer: DISCLAIMER,
      stub: true,
    };
  }

  if (req.draft_type === "consumer_complaint") {
    return {
      title: `Consumer Complaint Outline (e-Daakhil) — ${otherParty}`,
      body_markdown: `BEFORE THE DISTRICT CONSUMER DISPUTES REDRESSAL COMMISSION AT [DISTRICT / CITY]

**Complainant:** ${userName}, residing at ${userAddress}
**Opposite Party:** ${otherParty}, ${otherPartyAddress}

### 1. Facts of the Case
- Date of transaction / incident: ${dates}
- Disputed amount: ${amount}
- Summary of facts: ${facts}
- Impugned clause in Opposite Party's Terms:
> "${req.finding.quote}"

### 2. Grounds (Unfair Contract & Deficiency in Service)
- The clause violates Section 2(46) of the Consumer Protection Act, 2019 and constitutes a dark pattern under the CCPA Guidelines, 2023.

### 3. Relief Sought
1. Refund of ${amount} with interest.
2. Direction to cease enforcing the unfair clause.
3. Compensation for harassment and litigation costs of [CLAIMED COMPENSATION INR].

Place: [CITY]
Date: [TODAY'S DATE]
Signature: ${userName}`,
      citations: SAMPLE_CITATIONS,
      placeholders: [
        ...placeholders,
        "[DISTRICT / CITY]",
        "[CLAIMED COMPENSATION INR]",
        "[CITY]",
        "[TODAY'S DATE]",
      ],
      disclaimer: DISCLAIMER,
      stub: true,
    };
  }

  // Default: legal_notice
  return {
    title: `Consumer Legal Notice — ${otherParty}`,
    body_markdown: `**LEGAL NOTICE (SENT BY EMAIL / REGISTERED POST)**

Date: [TODAY'S DATE]

**To:**
The Grievance Officer / Managing Director
${otherParty}
${otherPartyAddress}

**From:**
${userName}
${userAddress}

**Subject:** Notice regarding unfair contract clause ("${req.finding.title}") and demand for refund/rectification

Sir/Madam,

1. I am a consumer who interacted with / subscribed to ${otherParty} on ${dates} involving an amount of ${amount}.
2. Your Terms contain the following unfair provision:
> "${req.finding.quote}"
3. Facts: ${facts}
4. This clause is voidable as an unfair contract under Section 2(46) of the Consumer Protection Act, 2019 and contravenes the CCPA Dark Patterns Guidelines, 2023.

**Demand:** Within **15 days** of receiving this notice, please confirm cancellation/rectification and refund ${amount} to my original payment method, failing which I shall file a formal complaint on e-Daakhil and report the practice to the National Consumer Helpline / CCPA.

Yours faithfully,
${userName}`,
    citations: SAMPLE_CITATIONS,
    placeholders: [...placeholders, "[TODAY'S DATE]"],
    disclaimer: DISCLAIMER,
    stub: true,
  };
}
