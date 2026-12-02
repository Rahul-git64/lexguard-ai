import type {
  Guidance,
  GuidanceAction,
  GuidanceRequest,
  LawRef,
} from "@/lib/api/types";

const DISCLAIMER =
  "SAMPLE guidance — not real legal guidance. Real statutes, forums, and deadlines come from the knowledge base.";

const SAMPLE_LAWS: LawRef[] = [
  {
    statute_id: "SAMPLE-STATUTE-1",
    name: "SAMPLE Statute 1 — real statute name comes from the knowledge base",
    provision: "SAMPLE Provision 1 — real section comes from the knowledge base",
    plain_english:
      "SAMPLE explanation — real plain-English summary of the applicable Indian law comes from the knowledge base.",
    source_url: "https://example.invalid/sample-statute-1",
    verified: "pending",
  },
  {
    statute_id: "SAMPLE-STATUTE-2",
    name: "SAMPLE Statute 2 — real statute name comes from the knowledge base",
    provision: "SAMPLE Provision 2 — real section comes from the knowledge base",
    plain_english:
      "SAMPLE explanation — real plain-English summary of the applicable regulation comes from the knowledge base.",
    source_url: "https://example.invalid/sample-statute-2",
    verified: "pending",
  },
];

export function getForumActionById(
  forumId: string,
  claimValueInr?: number
): GuidanceAction | undefined {
  const claimNote =
    claimValueInr !== undefined
      ? `SAMPLE fee — real tier for claim INR ${claimValueInr} comes from the knowledge base`
      : "SAMPLE fee — real filing fee and jurisdiction tier come from the knowledge base";

  const actions: GuidanceAction[] = [
    {
      action: "SAMPLE action — file a consumer complaint",
      forum_id: "sample-forum-1",
      forum_name:
        "SAMPLE Forum 1 — real forum name comes from the knowledge base",
      how_to_file:
        "SAMPLE portal — real filing method comes from the knowledge base",
      link: "https://example.invalid/sample-portal-1",
      deadline: "SAMPLE deadline — real value comes from the knowledge base",
      deadline_provision_id: "SAMPLE-DEADLINE-PROVISION-1",
      cost_note: claimNote,
      steps: [
        "SAMPLE step 1 — real filing step comes from the knowledge base.",
        "SAMPLE step 2 — collect copies of the agreement and receipts.",
        "SAMPLE step 3 — submit via the official forum once confirmed in the knowledge base.",
      ],
    },
    {
      action: "SAMPLE action — report to regulator or helpline",
      forum_id: "sample-forum-2",
      forum_name:
        "SAMPLE Forum 2 — real regulator or helpline comes from the knowledge base",
      how_to_file:
        "SAMPLE portal — real submission method comes from the knowledge base",
      link: "https://example.invalid/sample-portal-2",
      deadline: "SAMPLE deadline — real value comes from the knowledge base",
      deadline_provision_id: "SAMPLE-DEADLINE-PROVISION-2",
      cost_note: "SAMPLE fee — real cost note comes from the knowledge base",
      steps: [
        "SAMPLE step 1 — prepare screenshots of the clause in question.",
        "SAMPLE step 2 — submit through the official regulator channel once wired.",
      ],
    },
  ];

  return actions.find((a) => a.forum_id === forumId) ?? actions[0];
}

export function getStubGuidance(req: GuidanceRequest): Guidance {
  const { finding, signed = "unsure", claim_value_inr } = req;

  const actions: GuidanceAction[] = [
    getForumActionById("sample-forum-1", claim_value_inr)!,
    getForumActionById("sample-forum-2", claim_value_inr)!,
  ];

  const ifSignedByState: Record<
    "not_yet" | "already_signed" | "unsure",
    Guidance["if_signed"]
  > = {
    not_yet: {
      immediate_steps: [
        "SAMPLE step (not yet signed) — real pre-signing advice comes from the knowledge base.",
        "SAMPLE step — ask Example Streaming Pvt Ltd for written clarification before agreeing.",
      ],
      evidence_to_keep: [
        "SAMPLE evidence — save a dated copy of the terms before agreeing.",
      ],
      can_be_avoided:
        "SAMPLE note — real enforceability explanation comes from the knowledge base.",
    },
    already_signed: {
      immediate_steps: [
        "SAMPLE step (already signed) — real post-signing steps come from the knowledge base.",
        "SAMPLE step — send a written cancellation or objection record and keep proof.",
      ],
      evidence_to_keep: [
        "SAMPLE evidence — keep payment receipts, mandate records, and support emails.",
      ],
      can_be_avoided:
        "SAMPLE note — real explanation of how binding this clause is comes from the knowledge base.",
    },
    unsure: {
      immediate_steps: [
        "SAMPLE step (unsure) — check your account and billing records first.",
      ],
      evidence_to_keep: [
        "SAMPLE evidence — save your sign-up confirmation and latest statement.",
      ],
      can_be_avoided:
        "SAMPLE note — real legal enforceability guidance comes from the knowledge base.",
    },
  };

  return {
    finding_id: finding.finding_id,
    laws: SAMPLE_LAWS,
    possible_actions: actions,
    if_signed: ifSignedByState[signed],
    negotiation_tips: [
      "SAMPLE tip 1 — real negotiation guidance comes from the knowledge base.",
      "SAMPLE tip 2 — request written confirmation of cancellation and refund terms.",
    ],
    related_case_ids: ["sample-case"],
    disclaimer: DISCLAIMER,
    stub: true,
  };
}
