import type {
  Guidance,
  GuidanceAction,
  GuidanceRequest,
  LawRef,
} from "@/lib/api/types";

const DISCLAIMER =
  "Informational only — not legal advice. Verify provisions on official portals before filing.";

const LAWS_BY_TYPE: Record<string, LawRef[]> = {
  auto_renewal_trap: [
    {
      statute_id: "CCPA-DP-2023-s2",
      name: "Guidelines for Prevention and Regulation of Dark Patterns, 2023",
      provision: "Annexure 1, Clause 5 — Subscription Trap",
      plain_english:
        "Making cancellation disproportionately difficult or charging recurring fees without clear opt-in and notice is prohibited as a dark pattern.",
      source_url: "https://consumeraffairs.nic.in/",
      verified: "checked_by_team",
    },
    {
      statute_id: "RBI-EMANDATE-2026",
      name: "RBI Digital Payments – E-mandate Framework, 2026",
      provision: "RBI/CO.DPSS.POLC.No.S56/02.14.003/2026-27 — Pre-debit Alert",
      plain_english:
        "Issuers and merchants must send a pre-debit notification at least 24 hours before charging a recurring e-mandate and give a direct opt-out link.",
      source_url: "https://www.rbi.org.in/",
      verified: "pending",
    },
    {
      statute_id: "CPA-2019-s2-46",
      name: "Consumer Protection Act, 2019",
      provision: "Section 2(46) — Unfair Contract",
      plain_english:
        "Terms that impose unreasonable charges or obligations putting a consumer at a clear disadvantage can be declared unfair and void.",
      source_url: "https://www.indiacode.nic.in/",
      verified: "checked_by_team",
    },
  ],
  data_selling: [
    {
      statute_id: "DPDP-2023-s6",
      name: "Digital Personal Data Protection Act, 2023",
      provision: "Section 6 — Free, Specific & Withdrawable Consent",
      plain_english:
        "Consent to process personal data must be free, specific, informed, unconditional, and just as easy to withdraw as it was to give.",
      source_url: "https://www.meity.gov.in/",
      verified: "checked_by_team",
    },
    {
      statute_id: "DPDP-2023-s8",
      name: "Digital Personal Data Protection Act, 2023",
      provision: "Section 8 — Duties of Data Fiduciary",
      plain_english:
        "A platform cannot require you to accept unrelated data-brokering terms as a blanket perpetual condition.",
      source_url: "https://www.meity.gov.in/",
      verified: "pending",
    },
  ],
  forced_arbitration: [
    {
      statute_id: "CPA-2019-s100",
      name: "Consumer Protection Act, 2019",
      provision: "Section 100 — Act not in derogation of other laws",
      plain_english:
        "Consumer Commission remedies are in addition to other laws; a standard-form arbitration clause cannot bar you from approaching a Consumer Commission.",
      source_url: "https://www.indiacode.nic.in/",
      verified: "checked_by_team",
    },
    {
      statute_id: "ICA-1872-s28",
      name: "Indian Contract Act, 1872",
      provision: "Section 28 — Agreements in restraint of legal proceedings",
      plain_english:
        "Terms that restrict a party from enforcing legal rights before ordinary tribunals or limit remedies unfairly are void to that extent.",
      source_url: "https://www.indiacode.nic.in/",
      verified: "checked_by_team",
    },
  ],
  hidden_non_refundable_deposit: [
    {
      statute_id: "CPA-2019-s2-46",
      name: "Consumer Protection Act, 2019",
      provision: "Section 2(46)(v) — Unfair penalty or forfeiture",
      plain_english:
        "Allowing a service provider to forfeit deposits or advance payments even when they terminate or fail to perform is an unfair contract term.",
      source_url: "https://www.indiacode.nic.in/",
      verified: "checked_by_team",
    },
    {
      statute_id: "CPA-ECOM-2020-r4",
      name: "Consumer Protection (E-Commerce) Rules, 2020",
      provision: "Rule 4(10) — Cancellation charges",
      plain_english:
        "E-commerce entities cannot impose cancellation charges unless the entity bears similar charges if it cancels unilaterally.",
      source_url: "https://consumeraffairs.nic.in/",
      verified: "pending",
    },
  ],
};

function selectConsumerCommission(claimValueInr?: number): {
  forum_id: string;
  forum_name: string;
  cost_note: string;
} {
  if (claimValueInr !== undefined && claimValueInr > 20_000_000) {
    return {
      forum_id: "ncdrc",
      forum_name: "National Consumer Disputes Redressal Commission (NCDRC)",
      cost_note:
        "For claims above INR 2 crore. Court fee is INR 5,000–7,500 depending on slab.",
    };
  }
  if (claimValueInr !== undefined && claimValueInr > 5_000_000) {
    return {
      forum_id: "scdrc",
      forum_name: "State Consumer Disputes Redressal Commission (SCDRC)",
      cost_note:
        "For claims above INR 50 lakh up to INR 2 crore. Fee is INR 2,000–4,000.",
    };
  }
  return {
    forum_id: "dcdrc",
    forum_name: "District Consumer Disputes Redressal Commission (DCDRC)",
    cost_note:
      "No filing fee for claims up to INR 5 lakh; nominal fee of INR 200–2,000 up to INR 50 lakh.",
  };
}

export function getForumActionById(
  forumId: string,
  claimValueInr?: number
): GuidanceAction | undefined {
  const commission = selectConsumerCommission(claimValueInr);
  const allActions: GuidanceAction[] = [
    {
      action: "File a consumer complaint online",
      forum_id: commission.forum_id,
      forum_name: commission.forum_name,
      how_to_file: "Online through e-Daakhil (or e-Jagriti) portal",
      link: "https://edaakhil.nic.in/",
      deadline: "Within 2 years from the date the dispute arose",
      deadline_provision_id: "CPA-2019-s69",
      cost_note: commission.cost_note,
      steps: [
        "Send a 15-day written notice or grievance email to Example Streaming Pvt Ltd and keep proof of delivery.",
        "Collect invoice, bank/UPI debit screenshot, and a copy of the clause.",
        "Register on e-Daakhil, upload your complaint memo, affidavit, and annexures.",
        "Appear in person or online — a lawyer is not mandatory for District Commission claims.",
      ],
    },
    {
      action: "Report dark pattern / unfair practice to National Consumer Helpline & CCPA",
      forum_id: "nch-ccpa",
      forum_name: "National Consumer Helpline (NCH) / Central Consumer Protection Authority",
      how_to_file: "Online at consumerhelpline.gov.in or toll-free 1915",
      link: "https://consumerhelpline.gov.in/",
      deadline: "Report promptly; CCPA inquiries have no strict short bar for systemic dark patterns",
      deadline_provision_id: "CPA-2019-s18",
      cost_note: "Free to file through the NCH portal or UMANG app.",
      steps: [
        "Log in to consumerhelpline.gov.in with your phone number.",
        "Choose 'Subscription / Dark Pattern / E-Commerce' and name Example Streaming Pvt Ltd.",
        "Attach screenshots of the renewal lock-in and failed cancellation attempts.",
        "Save the NCH docket number as evidence if you later file on e-Daakhil.",
      ],
    },
    {
      action: "Revoke e-mandate & raise chargeback with your bank",
      forum_id: "rbi-ombudsman",
      forum_name: "Your Card Issuer / UPI App & RBI Integrated Ombudsman",
      how_to_file: "Cancel mandate in UPI/card portal; escalate to CMS RBI if unresolved after 30 days",
      link: "https://cms.rbi.org.in/",
      deadline: "Escalate to RBI Ombudsman within 1 year after bank's reply or 30 days of no reply",
      deadline_provision_id: "RBI-IOS-2021-c9",
      cost_note: "Free — no legal representation needed.",
      steps: [
        "Open your bank's e-mandate hub or UPI AutoPay tab and pause/revoke the mandate immediately.",
        "Dispute any charge taken without a 24-hour pre-debit notification.",
        "If the bank refuses or does not reply in 30 days, file on cms.rbi.org.in.",
      ],
    },
    {
      action: "Withdraw data consent & escalate to Data Protection Board",
      forum_id: "dpb-india",
      forum_name: "Grievance Officer first, then Data Protection Board of India",
      how_to_file: "Written withdrawal email to the platform's Grievance Officer",
      link: "https://www.meity.gov.in/",
      deadline: "Grievance Officer must respond within prescribed timelines before Board complaint",
      deadline_provision_id: "DPDP-2023-s13",
      cost_note: "Free to submit consent withdrawal and grievance.",
      steps: [
        "Email the company's Grievance Officer withdrawing consent for third-party sharing and profiling.",
        "Request confirmation of erasure from advertising/data-broker partners.",
        "Keep a copy of the email and any refusal to escalate to the Board once notified.",
      ],
    },
  ];

  return allActions.find((a) => a.forum_id === forumId) ?? allActions[0];
}

export function getStubGuidance(req: GuidanceRequest): Guidance {
  const { finding, signed = "unsure", claim_value_inr } = req;
  const laws = LAWS_BY_TYPE[finding.clause_type] ?? LAWS_BY_TYPE.auto_renewal_trap;
  const commission = selectConsumerCommission(claim_value_inr);

  const actions: GuidanceAction[] = [
    getForumActionById(commission.forum_id, claim_value_inr)!,
  ];

  if (finding.clause_type === "auto_renewal_trap") {
    actions.push(getForumActionById("rbi-ombudsman", claim_value_inr)!);
    actions.push(getForumActionById("nch-ccpa", claim_value_inr)!);
  } else if (finding.clause_type === "data_selling") {
    actions.push(getForumActionById("dpb-india", claim_value_inr)!);
  } else {
    actions.push(getForumActionById("nch-ccpa", claim_value_inr)!);
  }

  const ifSignedByState: Record<
    "not_yet" | "already_signed" | "unsure",
    Guidance["if_signed"]
  > = {
    not_yet: {
      immediate_steps: [
        "Do not click 'I Agree' yet if an alternative provider exists.",
        "Use a prepaid/virtual card with a low limit or decline UPI AutoPay if you only want a trial.",
        "Ask customer support by email for written confirmation of a 1-click cancel option.",
      ],
      evidence_to_keep: [
        "Screenshot of the checkout screen showing whether auto-renewal was pre-ticked.",
        "Copy of the full Terms page with today's date visible.",
      ],
      can_be_avoided:
        "Since you have not accepted yet, you are not bound. Ask for written clarification or avoid saving an open-ended e-mandate.",
    },
    already_signed: {
      immediate_steps: [
        "Immediately revoke the UPI AutoPay / card e-mandate in your banking app so the next cycle cannot debit automatically.",
        "Send a short cancellation & objection email to Example Streaming Pvt Ltd's Grievance Officer today — do not rely only on an in-app button.",
        "If an unauthorised debit already occurred without a 24-hour alert, file a bank transaction dispute within 3 days.",
      ],
      evidence_to_keep: [
        "Bank/UPI mandate ID, debit SMS/email timestamps, and whether any 24-hour pre-debit notice arrived.",
        "Screen recording or screenshots showing any broken cancel button or 72-hour lock-in message.",
        "Your written cancellation email and support ticket numbers.",
      ],
      can_be_avoided:
        "Yes, potentially. Standard-form unfair terms under Section 2(46) CPA 2019 and dark-pattern subscription traps can be challenged before a Consumer Commission even after clicking 'I Agree'.",
    },
    unsure: {
      immediate_steps: [
        "Check your UPI app ('AutoPay / Mandates') and card statements for any active mandate to Example Streaming Pvt Ltd.",
        "Email support asking whether your account has an active recurring plan and request immediate opt-out.",
      ],
      evidence_to_keep: [
        "Welcome email, payment receipt, and current account subscription status screenshot.",
      ],
      can_be_avoided:
        "Even if you previously accepted click-wrap terms, statutory consumer protections under CPA 2019 and RBI e-mandate rules override unfair boilerplate.",
    },
  };

  return {
    finding_id: finding.finding_id,
    laws,
    possible_actions: actions,
    if_signed: ifSignedByState[signed],
    negotiation_tips: [
      "Quote the exact clause number and ask for a written waiver or confirmation via email before renewing.",
      "For annual or bundle plans, request pro-rata refund terms in writing or ask for a monthly invoice without AutoPay.",
      "Mention that dark-pattern subscription lock-ins are reportable on the National Consumer Helpline (1915).",
    ],
    related_case_ids: ["sample-case-1", "sample-case-2", "sample-case-3"],
    disclaimer: DISCLAIMER,
    stub: true,
  };
}
