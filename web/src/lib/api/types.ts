import type { components } from "./schema";

export type Health = components["schemas"]["Health"];
export type Config = components["schemas"]["Config"];
export type LlmMode = components["schemas"]["LlmMode"];
export type AnalyzeRequest = components["schemas"]["AnalyzeRequest"];
export type Refusal = components["schemas"]["Refusal"];
export type Report = components["schemas"]["Report"];
export type Finding = components["schemas"]["Finding"];
export type GuidanceRequest = components["schemas"]["GuidanceRequest"];
export type Guidance = components["schemas"]["Guidance"];
export type LawRef = components["schemas"]["LawRef"];
export type CaseSearchRequest = components["schemas"]["CaseSearchRequest"];
export type CaseSearchResponse = components["schemas"]["CaseSearchResponse"];
export type CaseSummary = components["schemas"]["CaseSummary"];
export type CaseDetail = components["schemas"]["CaseDetail"];
export type ChatMessage = components["schemas"]["ChatMessage"];
export type ChatRequest = components["schemas"]["ChatRequest"];
export type ChatResponse = components["schemas"]["ChatResponse"];
export type DraftType = components["schemas"]["DraftType"];
export type RemedyWanted = components["schemas"]["RemedyWanted"];
export type MissingField = components["schemas"]["MissingField"];
export type DraftSection = components["schemas"]["DraftSection"];
export type DraftRequest = components["schemas"]["DraftRequest"];
export type DraftResponse = components["schemas"]["DraftResponse"];
export type DraftDetails = NonNullable<DraftRequest["details"]>;
export type DraftMetadata = NonNullable<DraftResponse["metadata"]>;
export type ClauseType = components["schemas"]["ClauseType"];

export type ReportClause = NonNullable<
  NonNullable<Report["document"]>["clauses"]
>[number];

export type GuidanceAction = Guidance["possible_actions"][number];
export type GuidanceRemedy = NonNullable<GuidanceAction["remedies"]>[number];
export type GuidanceGuideline = NonNullable<
  Guidance["related_guidelines"]
>[number];
export type GuidanceReference = NonNullable<Guidance["references"]>[number];
export type ChatCitation = ChatResponse["citations"][number];
