import type { ChatRequest, ChatResponse } from "@/lib/api/types";

const DISCLAIMER =
  "Informational only — not legal advice. Every citation above comes from your document or our sample knowledge base.";

export function getStubChatResponse(req: ChatRequest): ChatResponse {
  const lastUser = [...req.messages]
    .reverse()
    .find((m) => m.role === "user")?.content ?? "";
  const lower = lastUser.toLowerCase();

  if (
    lower.includes("crypto") ||
    lower.includes("tax") ||
    lower.includes("divorce") ||
    lower.includes("unrelated")
  ) {
    return {
      answer:
        "I couldn't find support for this question in your uploaded contract clauses or in our Indian consumer law knowledge base. Try asking about auto-renewal, refunds, data sharing, arbitration, or where to file a complaint.",
      citations: [],
      grounded: false,
      suggested_questions: [
        "Can I cancel the auto-renewal before 72 hours?",
        "Where can I file a complaint about these terms?",
        "Is the company-appointed arbitration clause valid?",
      ],
      disclaimer: DISCLAIMER,
      stub: true,
    };
  }

  const focusFinding = req.findings?.find(
    (f) => f.finding_id === req.focus_finding_id
  );

  if (lower.includes("arbitrat") || focusFinding?.clause_type === "forced_arbitration") {
    return {
      answer:
        "Even though **Clause 6** attempts to waive your right to approach a Consumer Commission and forces arbitration by a company-appointed arbitrator in Gurugram, **Section 100 of the Consumer Protection Act, 2019** preserves your statutory consumer remedies. You can still file before the **District Consumer Disputes Redressal Commission** via e-Daakhil.",
      citations: [
        {
          kind: "clause",
          ref_id: "c-6",
          quote:
            "Any dispute arising out of these Terms shall be resolved exclusively by a sole arbitrator appointed by Example Streaming Pvt Ltd...",
        },
        {
          kind: "statute",
          ref_id: "CPA-2019-s100",
          quote:
            "Section 100 CPA 2019 — Consumer Commission remedies are in addition to and not in derogation of any other law.",
          source_url: "https://www.indiacode.nic.in/",
        },
        {
          kind: "forum",
          ref_id: "dcdrc",
          quote:
            "District Consumer Disputes Redressal Commission (DCDRC) — File online via e-Daakhil within 2 years.",
          source_url: "https://edaakhil.nic.in/",
        },
        {
          kind: "case",
          ref_id: "sample-case-3",
          quote:
            "A unilateral arbitration clause empowering one contracting party to nominate the sole arbitrator in a distant seat is unenforceable against an individual consumer.",
          source_url: "https://example.invalid/sample-case-3",
        },
      ],
      grounded: true,
      suggested_questions: [
        "What steps should I take if I already signed?",
        "Can I draft a legal notice challenging Clause 6?",
      ],
      disclaimer: DISCLAIMER,
      stub: true,
    };
  }

  return {
    answer:
      "Based on **Clause 2** of the Example Streaming Pvt Ltd document, the subscription renews automatically at INR 999 and blocks cancellation within 72 hours of renewal. Under the **Dark Patterns Guidelines, 2023** and the **RBI E-mandate Framework, 2026**, recurring debits require a clear prior alert and an unobstructed cancellation path. If an unauthorised charge happens, you can revoke the mandate and escalate to the **District Consumer Commission (DCDRC)** or **RBI Ombudsman**.",
    citations: [
      {
        kind: "clause",
        ref_id: "c-2",
        quote:
          "After your 7-day introductory trial ends, your subscription will automatically renew every month at INR 999 and your saved card or UPI mandate will be charged without further confirmation.",
      },
      {
        kind: "statute",
        ref_id: "RBI-EMANDATE-2026",
        quote:
          "RBI Digital Payments – E-mandate Framework, 2026 — requires 24-hour pre-debit notification and direct opt-out.",
        source_url: "https://www.rbi.org.in/",
      },
      {
        kind: "forum",
        ref_id: "dcdrc",
        quote:
          "District Consumer Disputes Redressal Commission — Online filing via e-Daakhil (CPA 2019, s.69).",
          source_url: "https://edaakhil.nic.in/",
      },
      {
        kind: "case",
        ref_id: "sample-case-1",
        quote:
          "Imposing an artificial 72-hour cancellation freeze prior to automatic renewal without a conspicuous 24-hour pre-debit alert constitutes an unfair trade practice.",
          source_url: "https://example.invalid/sample-case-1",
      },
    ],
    grounded: true,
    suggested_questions: [
      "Is the forced arbitration clause enforceable?",
      "What evidence should I keep if they already charged me?",
      "How do I withdraw consent for data sharing?",
    ],
    disclaimer: DISCLAIMER,
    stub: true,
  };
}
