import type { ChatRequest, ChatResponse } from "@/lib/api/types";

const DISCLAIMER =
  "SAMPLE chat response — not real legal advice. Connect the grounded chat backend for live answers.";

export function getStubChatResponse(req: ChatRequest): ChatResponse {
  const lastUser =
    [...req.messages].reverse().find((m) => m.role === "user")?.content ?? "";
  const lower = lastUser.toLowerCase();

  if (
    lower.includes("crypto") ||
    lower.includes("tax") ||
    lower.includes("divorce") ||
    lower.includes("unrelated")
  ) {
    return {
      answer:
        "SAMPLE response — I couldn't find support for this question in your document clauses or our knowledge base.",
      citations: [],
      grounded: false,
      suggested_questions: [
        "SAMPLE question — what does the flagged clause say?",
        "SAMPLE question — what forum handles this type of dispute?",
      ],
      disclaimer: DISCLAIMER,
      stub: true,
    };
  }

  const firstClauseId =
    (req.findings?.[0]?.clause_id as string | undefined) || "c001";

  return {
    answer:
      "SAMPLE answer — this is an offline stub reply. When the grounded chat backend is connected, this panel cites exact clauses from your document alongside verified statutes, forums, and real cases.",
    citations: [
      {
        kind: "clause",
        ref_id: firstClauseId,
        quote:
          "SAMPLE clause quote — verbatim text from your uploaded document.",
      },
      {
        kind: "statute",
        ref_id: "SAMPLE-STATUTE-1",
        quote:
          "SAMPLE statute — real statute provision comes from the knowledge base.",
        source_url: "https://example.invalid/sample-statute-1",
      },
      {
        kind: "forum",
        ref_id: "sample-forum-1",
        quote:
          "SAMPLE forum — real filing forum and steps come from the knowledge base.",
        source_url: "https://example.invalid/sample-portal-1",
      },
      {
        kind: "case",
        ref_id: "sample-case",
        quote:
          "SAMPLE CASE — not a real case. Real matched passages come from the case library.",
        source_url: "https://example.invalid/sample-case",
      },
    ],
    grounded: true,
    suggested_questions: [
      "SAMPLE question — what steps apply if I already agreed?",
      "SAMPLE question — what evidence should I keep?",
    ],
    disclaimer: DISCLAIMER,
    stub: true,
  };
}
