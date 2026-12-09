"""Pydantic models for the LexGuard AI v2 API.

Hand-written to match `api/openapi.yaml` (2.0.0-draft.2) exactly. The contract tests in
`tests/api_v2/` validate every response against the YAML itself, so drift is caught there.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

LlmMode = Literal["api", "local"]
# 2.0.0-draft.4 (CC-7 accepted)
DraftType = Literal["grievance_officer_complaint", "legal_notice", "consumer_complaint", "negotiation_email",
                    "fair_clause"]
DraftTypeV2 = DraftType
RemedyWanted = Literal["refund", "compensation", "stop_practice", "fix_service", "void_unfair_terms",
                       "cancel_subscription"]
Severity = Literal["low", "medium", "high"]


class _Base(BaseModel):
    model_config = ConfigDict(extra="ignore")


# --------------------------------------------------------------------------- requests
class AnalyzeRequest(_Base):
    text: str | None = None
    file_b64: str | None = None
    filename: str | None = None
    doc_type: Literal["consumer_online"] = "consumer_online"
    include_summary: bool = True
    llm_mode: LlmMode | None = None


class Reason(_Base):
    feature: str | None = None
    contribution: float | None = None


class Finding(_Base):
    finding_id: str
    clause_type: str
    title: str
    severity: Severity
    weight: float
    clause_id: str
    quote: str
    why: str
    source: Literal["model", "rule", "llm_verified"]
    confidence: float | None = None
    reasons: list[Reason] | None = None
    mitigated: bool | None = None
    statute_ids: list[str] | None = None


class GuidanceRequest(_Base):
    finding: Finding
    signed: Literal["not_yet", "already_signed", "unsure"] = "unsure"
    state: str | None = None
    claim_value_inr: float | None = None


ForumType = Literal["consumer_commission", "regulator_order", "high_court", "supreme_court", "tribunal"]


class CaseFilters(_Base):
    forum_type: ForumType | None = None
    year_from: int | None = None


class CaseSearchRequest(_Base):
    finding: Finding | None = None
    query: str | None = None
    top_k: int = Field(default=5, le=20)
    filters: CaseFilters | None = None


class ChatMessage(_Base):
    role: Literal["user", "assistant"]
    content: str


class ChatDocument(_Base):
    clauses: list[dict[str, Any]] | None = None


class ChatRequest(_Base):
    messages: list[ChatMessage]
    document: ChatDocument
    findings: list[Finding] | None = None
    focus_finding_id: str | None = None
    llm_mode: LlmMode | None = None


class DraftDetails(_Base):
    user_name: str | None = None
    user_address: str | None = None
    other_party: str | None = None
    other_party_address: str | None = None
    dates: str | None = None
    amount_inr: float | None = None
    facts: str | None = None
    # CC-7 proposed additions (all optional; facts come only from the user)
    user_email: str | None = None
    user_phone: str | None = None
    order_or_account_id: str | None = None
    purchase_date: str | None = None
    problem_date: str | None = None
    place: str | None = None
    reply_within_days: int | None = Field(default=None, ge=1, le=365)
    letter_date: str | None = None
    remedy_details: str | None = None
    documents: list[str] | None = None


class DraftRequest(_Base):
    draft_type: DraftTypeV2
    finding: Finding
    details: DraftDetails | None = None
    llm_mode: LlmMode | None = None
    # CC-7 proposed additions
    findings: list[Finding] | None = None
    signed: bool | None = None
    claim_value_inr: float | None = Field(default=None, ge=0)
    remedy_wanted: list[RemedyWanted] | None = None
    allow_blanks: bool = False
    # CC-6 proposed: let the selected model rephrase ONLY the facts paragraph (default off)
    rephrase_facts: bool = False


# --------------------------------------------------------------------------- responses
class Health(_Base):
    status: Literal["ok", "degraded"]
    components: dict[str, Literal["ok", "unavailable", "stub"]]


class Config(_Base):
    version: str
    doc_types: list[Literal["consumer_online"]]
    llm_modes: list[LlmMode]
    draft_types: list[DraftType]
    # CC-7 proposed: which draft types are real ("ready") and which are sample-only ("stub")
    draft_type_status: dict[str, Literal["ready", "stub"]] | None = None
    # CC-6 proposed: which hosted provider "api" means on this server (for the About page); null if none
    llm_api_provider: Literal["groq", "gemini"] | None = None


class Refusal(_Base):
    reason: Literal["not_a_contract", "prompt_injection", "unreadable", "too_long", "empty"]
    message: str


class Summary(_Base):
    status: Literal["ready", "skipped", "failed"]
    text: str | None = None


class Clause(_Base):
    clause_id: str
    text: str


class ReportDocument(_Base):
    title: str | None = None
    clauses: list[Clause]


class ReportMeta(_Base):
    pages: int | None = None
    clauses: int | None = None
    elapsed_ms: int | None = None
    input_kind: Literal["text", "pdf", "image"] | None = None
    stub: bool | None = None


class Report(_Base):
    report_id: str
    doc_type: str
    score: int = Field(ge=0, le=100)
    band: Literal["looks_okay", "read_carefully", "think_twice"]
    band_label: str | None = None
    summary: Summary | None = None
    findings: list[Finding]
    questions: list[str]
    document: ReportDocument
    meta: ReportMeta
    disclaimer: str


class LawRef(_Base):
    statute_id: str
    name: str
    provision: str
    plain_english: str
    source_url: str
    verified: Literal["pending", "checked_by_team", "checked_by_lawyer"]


class PossibleAction(_Base):
    action: str
    forum_id: str
    forum_name: str
    how_to_file: str | None = None
    link: str | None = None
    deadline: str | None = None
    deadline_provision_id: str | None = None
    cost_note: str | None = None
    steps: list[str]
    remedies: list[dict[str, Any]] | None = None  # extra (not in the contract): the forum's remedies


class IfSigned(_Base):
    immediate_steps: list[str] | None = None
    evidence_to_keep: list[str] | None = None
    can_be_avoided: str | None = None


class Guidance(_Base):
    finding_id: str
    laws: list[LawRef]
    possible_actions: list[PossibleAction]
    if_signed: IfSigned
    negotiation_tips: list[str] | None = None
    related_case_ids: list[str] | None = None
    disclaimer: str
    stub: bool | None = None
    # extras (allowed by the contract; proposed in CONTRACT_CHANGES.md)
    steps: list[str] | None = None
    before_signing: list[str] | None = None
    related_guidelines: list[dict[str, Any]] | None = None
    references: list[dict[str, Any]] | None = None
    note: str | None = None
    kg_version: str | None = None


class CaseSummary(_Base):
    case_id: str
    title: str
    forum: str
    forum_type: str | None = None
    date: str
    citation: str | None = None
    outcome: str | None = None
    penalty: str | None = None
    relevance: float = Field(ge=0, le=1)
    matched_passage: str
    source_url: str


class CaseDetail(CaseSummary):
    summary: str | None = None
    key_passages: list[str] | None = None
    statute_ids: list[str] | None = None
    clause_types: list[str] | None = None
    stub: bool | None = None


class CaseSearchResponse(_Base):
    results: list[CaseSummary]
    note: str | None = None
    disclaimer: str
    stub: bool | None = None


class ChatCitation(_Base):
    kind: Literal["clause", "statute", "case", "forum"]
    ref_id: str
    quote: str
    source_url: str | None = None


class ChatResponse(_Base):
    answer: str
    citations: list[ChatCitation]
    grounded: bool
    refused_reason: str | None = None
    suggested_questions: list[str] | None = None
    disclaimer: str
    stub: bool | None = None
    # CC-6 proposed additions (docs/v2/CONTRACT_CHANGES.md)
    notes: list[str] | None = None
    metadata: dict[str, Any] | None = None


class DraftSection(_Base):
    heading: str
    body: str
    citation_ids: list[str]


class MissingField(_Base):
    field: str
    question: str


class DraftResponse(_Base):
    title: str
    body_markdown: str
    citations: list[LawRef]
    placeholders: list[str]
    disclaimer: str
    stub: bool | None = None
    # CC-7 proposed additions
    sections: list[DraftSection] | None = None
    warnings: list[str] | None = None
    missing_fields: list[MissingField] | None = None
    metadata: dict[str, Any] | None = None


class ClauseType(_Base):
    id: str
    name: str
    description: str
    statute_ids: list[str] | None = None
