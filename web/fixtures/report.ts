import type { Report } from "@/lib/api/types";

export const SAMPLE_CONTRACT_TEXT = `EXAMPLE STREAMING PVT LTD — TERMS OF SUBSCRIPTION (SAMPLE DOCUMENT)

1. Account Eligibility: You must be at least 18 years old to create an account on Example Streaming. You are responsible for keeping your login credentials confidential.

2. Free Trial & Automatic Renewal: After your 7-day introductory trial ends, your subscription will automatically renew every month at INR 999 and your saved card or UPI mandate will be charged without further confirmation. Cancellation requests submitted within 72 hours of the renewal date take effect only in the following billing cycle.

3. Refunds & Security Fee: All subscription payments, setup charges, and promotional bundle deposits are strictly non-refundable under all circumstances, including service downtime or early termination by Example Streaming Pvt Ltd.

4. Personal Data & Partner Sharing: By clicking "I Agree", you grant Example Streaming Pvt Ltd and its affiliates a perpetual, irrevocable right to collect, profile, and share or sell your viewing history, device identifiers, and contact details to third-party advertising partners and data brokers.

5. Content Availability: Titles in the streaming catalogue may be added or removed based on regional licensing agreements.

6. Dispute Resolution & Venue: Any dispute arising out of these Terms shall be resolved exclusively by a sole arbitrator appointed by Example Streaming Pvt Ltd, with the seat and venue strictly in Gurugram, Haryana, and you waive any right to approach a Consumer Commission.

7. Limitation of Liability: To the extent permitted by law, Example Streaming Pvt Ltd shall not be liable for indirect or consequential losses.

8. Updates to Terms: We will notify you of material updates by posting a revised date at the bottom of this page.`;

export const STUB_REPORT: Report = {
  report_id: "sample-example-streaming-001",
  doc_type: "consumer_online",
  score: 74,
  band: "think_twice",
  band_label: "Think twice before you agree",
  summary: {
    status: "ready",
    text: "This sample agreement from Example Streaming Pvt Ltd contains four high-impact consumer traps: silent auto-renewal with a 72-hour cancellation lock-in, blanket forfeiture of all payments even if the company terminates service, broad permission to share or sell personal data to third-party brokers, and a one-sided arbitration clause waiving Consumer Commission rights.",
  },
  findings: [
    {
      finding_id: "f-auto-renewal",
      clause_type: "auto_renewal_trap",
      title: "Subscription renews automatically with a 72-hour lock-in",
      severity: "high",
      weight: 0.32,
      clause_id: "c-2",
      quote:
        "After your 7-day introductory trial ends, your subscription will automatically renew every month at INR 999 and your saved card or UPI mandate will be charged without further confirmation. Cancellation requests submitted within 72 hours of the renewal date take effect only in the following billing cycle.",
      why: "Charging your card or UPI mandate without prior pre-debit notification and blocking cancellation 72 hours before renewal creates a subscription trap under Indian dark-pattern and e-mandate rules.",
      source: "model",
      confidence: 0.93,
      reasons: [
        { feature: "automatically renew without confirmation", contribution: 0.41 },
        { feature: "72 hours cancellation lock-in", contribution: 0.31 },
        { feature: "saved card or UPI mandate charged", contribution: 0.22 },
      ],
      mitigated: false,
      statute_ids: ["CCPA-DP-2023-s2", "RBI-EMANDATE-2026", "CPA-2019-s2-46"],
    },
    {
      finding_id: "f-data-selling",
      clause_type: "data_selling",
      title: "Irrevocable right to share or sell personal data",
      severity: "high",
      weight: 0.27,
      clause_id: "c-4",
      quote:
        'By clicking "I Agree", you grant Example Streaming Pvt Ltd and its affiliates a perpetual, irrevocable right to collect, profile, and share or sell your viewing history, device identifiers, and contact details to third-party advertising partners and data brokers.',
      why: "Bundled, irrevocable consent to sell personal data to unnamed data brokers violates the requirement for free, specific, informed, and withdrawable consent.",
      source: "model",
      confidence: 0.91,
      reasons: [
        { feature: "share or sell to data brokers", contribution: 0.45 },
        { feature: "perpetual irrevocable consent", contribution: 0.33 },
        { feature: "bundled I Agree acceptance", contribution: 0.17 },
      ],
      mitigated: false,
      statute_ids: ["DPDP-2023-s6", "DPDP-2023-s8"],
    },
    {
      finding_id: "f-forced-arbitration",
      clause_type: "forced_arbitration",
      title: "Company-appointed sole arbitrator & court waiver",
      severity: "medium",
      weight: 0.22,
      clause_id: "c-6",
      quote:
        "Any dispute arising out of these Terms shall be resolved exclusively by a sole arbitrator appointed by Example Streaming Pvt Ltd, with the seat and venue strictly in Gurugram, Haryana, and you waive any right to approach a Consumer Commission.",
      why: "A company cannot strip you of your statutory right to approach a local Consumer Commission, and unilateral appointment of a sole arbitrator by one party is invalid under Indian law.",
      source: "rule",
      confidence: 0.89,
      reasons: [
        { feature: "sole arbitrator appointed by company", contribution: 0.44 },
        { feature: "waive right to Consumer Commission", contribution: 0.39 },
      ],
      mitigated: false,
      statute_ids: ["CPA-2019-s100", "ICA-1872-s28", "CPA-2019-s2-46"],
    },
    {
      finding_id: "f-no-refund",
      clause_type: "hidden_non_refundable_deposit",
      title: "Blanket no-refund even if the company cancels service",
      severity: "medium",
      weight: 0.19,
      clause_id: "c-3",
      quote:
        "All subscription payments, setup charges, and promotional bundle deposits are strictly non-refundable under all circumstances, including service downtime or early termination by Example Streaming Pvt Ltd.",
      why: "Retaining deposits and advance fees even when the provider itself terminates or fails to provide service is treated as an unfair contract term.",
      source: "model",
      confidence: 0.84,
      reasons: [
        { feature: "strictly non-refundable under all circumstances", contribution: 0.48 },
        { feature: "including early termination by company", contribution: 0.35 },
      ],
      mitigated: false,
      statute_ids: ["CPA-2019-s2-46", "CPA-ECOM-2020-r4", "ICA-1872-s74"],
    },
  ],
  questions: [
    "Can I turn off auto-renewal immediately inside account settings without contacting support?",
    "Will I receive an SMS or email alert at least 24 hours before INR 999 is debited?",
    "Can I opt out of third-party data sharing and still use my paid subscription?",
    "If Example Streaming Pvt Ltd discontinues a plan early, will the unused months be refunded pro-rata?",
  ],
  document: {
    title: "Example Streaming Pvt Ltd — Terms of Subscription (Sample)",
    clauses: [
      {
        clause_id: "c-1",
        text: "1. Account Eligibility: You must be at least 18 years old to create an account on Example Streaming. You are responsible for keeping your login credentials confidential.",
      },
      {
        clause_id: "c-2",
        text: "2. Free Trial & Automatic Renewal: After your 7-day introductory trial ends, your subscription will automatically renew every month at INR 999 and your saved card or UPI mandate will be charged without further confirmation. Cancellation requests submitted within 72 hours of the renewal date take effect only in the following billing cycle.",
      },
      {
        clause_id: "c-3",
        text: "3. Refunds & Security Fee: All subscription payments, setup charges, and promotional bundle deposits are strictly non-refundable under all circumstances, including service downtime or early termination by Example Streaming Pvt Ltd.",
      },
      {
        clause_id: "c-4",
        text: '4. Personal Data & Partner Sharing: By clicking "I Agree", you grant Example Streaming Pvt Ltd and its affiliates a perpetual, irrevocable right to collect, profile, and share or sell your viewing history, device identifiers, and contact details to third-party advertising partners and data brokers.',
      },
      {
        clause_id: "c-5",
        text: "5. Content Availability: Titles in the streaming catalogue may be added or removed based on regional licensing agreements.",
      },
      {
        clause_id: "c-6",
        text: "6. Dispute Resolution & Venue: Any dispute arising out of these Terms shall be resolved exclusively by a sole arbitrator appointed by Example Streaming Pvt Ltd, with the seat and venue strictly in Gurugram, Haryana, and you waive any right to approach a Consumer Commission.",
      },
      {
        clause_id: "c-7",
        text: "7. Limitation of Liability: To the extent permitted by law, Example Streaming Pvt Ltd shall not be liable for indirect or consequential losses.",
      },
      {
        clause_id: "c-8",
        text: "8. Updates to Terms: We will notify you of material updates by posting a revised date at the bottom of this page.",
      },
    ],
  },
  meta: {
    pages: 2,
    clauses: 8,
    elapsed_ms: 420,
    input_kind: "text",
    stub: true,
  },
  disclaimer:
    "Informational only — not legal advice. Verify statutes and consult a qualified advocate before acting.",
};
