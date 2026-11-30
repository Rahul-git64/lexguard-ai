"""Pydantic schemas and label-parsing utilities for Phase 1b hard test sets."""

from __future__ import annotations

import json
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from data_pipeline.schema import LABELS, empty_labels, normalize_text

CHALLENGE_CATEGORIES: tuple[str, ...] = (
    "euphemism_data_selling",
    "negation_long_scope",
    "exception_flip",
    "consent_mechanics",
    "definition_indirection",
    "numeric_thresholds",
    "disguised_unilateral_arbitration",
    "deposit_forfeiture_subtle",
    "auto_renewal_subtle",
    "indian_register",
    "buried_long_context",
    "scary_but_fair",
    "noise_ocr",
    "multi_label",
)

ChallengeCategoryType = Literal[
    "euphemism_data_selling",
    "negation_long_scope",
    "exception_flip",
    "consent_mechanics",
    "definition_indirection",
    "numeric_thresholds",
    "disguised_unilateral_arbitration",
    "deposit_forfeiture_subtle",
    "auto_renewal_subtle",
    "indian_register",
    "buried_long_context",
    "scary_but_fair",
    "noise_ocr",
    "multi_label",
]

PROBE_SITE_CATEGORIES: tuple[str, ...] = (
    "ott_music",
    "telecom",
    "edtech_coaching",
    "gyms_fitness",
    "bnpl_fintech",
    "ecommerce",
    "food_ride",
    "coliving_rental",
    "bank_emandate",
    "rent_agreement_format",
)

ProbeSiteCategoryType = Literal[
    "ott_music",
    "telecom",
    "edtech_coaching",
    "gyms_fitness",
    "bnpl_fintech",
    "ecommerce",
    "food_ride",
    "coliving_rental",
    "bank_emandate",
    "rent_agreement_format",
]

TestType = Literal["MFT", "INV", "DIR"]
DifficultyType = Literal[1, 2, 3]

REVIEW_DROPDOWN_OPTIONS: tuple[str, ...] = (
    "Antigravity's",
    "Claude's",
    "None (fair)",
    "Other (write in note)",
)

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_SPLIT_RE = re.compile(r"[,;|+]+")

_LABEL_ALIASES: dict[str, str] = {
    "auto_renewal_trap": "auto_renewal_trap",
    "auto_renewal": "auto_renewal_trap",
    "autorenewal": "auto_renewal_trap",
    "data_selling": "data_selling",
    "dataselling": "data_selling",
    "forced_arbitration": "forced_arbitration",
    "arbitration": "forced_arbitration",
    "hidden_non_refundable_deposit": "hidden_non_refundable_deposit",
    "non_refundable_deposit": "hidden_non_refundable_deposit",
    "deposit": "hidden_non_refundable_deposit",
}


def validate_label_dict(labels: dict[str, int], field_name: str = "labels") -> None:
    """Ensure a label dictionary has exact 4 UnTrap keys mapped to int 0 or 1."""
    if set(labels.keys()) != set(LABELS):
        raise ValueError(f"{field_name} keys must equal {set(LABELS)}, got {set(labels.keys())}")
    for key, val in labels.items():
        if val not in (0, 1) or isinstance(val, bool):
            raise ValueError(f"{field_name}['{key}'] must be integer 0 or 1, got {val!r}")


def format_label_spec(labels: dict[str, int]) -> str:
    """Format a 4-key binary label dict concisely as 'NONE' or comma-joined positive keys."""
    validate_label_dict(labels)
    positives = [lbl for lbl in LABELS if labels[lbl] == 1]
    return ",".join(positives) if positives else "NONE"


def parse_label_spec(raw: str, proposed: dict[str, int] | None = None) -> dict[str, int]:
    """Parse human or blind-reviewer label specifications into a canonical 4-key binary dict.

    Accepted non-empty forms:
      - 'NONE', 'FAIR', '0', '[]', 'NONE (FAIR)' -> all zeros
      - 'AGREE', 'OK', 'SAME' (when proposed is supplied) -> copy of proposed
      - JSON dict string with the 4 label keys (values 0/1) or JSON list of label names
      - Comma/semicolon/pipe-separated label names (e.g. 'auto_renewal_trap, data_selling')
    """
    cleaned = raw.strip()
    if not cleaned:
        raise ValueError("Label specification cannot be empty")

    upper = cleaned.upper()
    if upper in {"NONE", "FAIR", "0", "[]", "NONE (FAIR)", "CLEAN", "SAFE"}:
        return empty_labels()

    if upper in {"AGREE", "OK", "SAME"}:
        if proposed is None:
            raise ValueError(f"'{cleaned}' requires proposed labels context")
        validate_label_dict(proposed, "proposed")
        return dict(proposed)

    if cleaned.startswith("{") or cleaned.startswith("["):
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            result = {k: int(parsed[k]) for k in LABELS if k in parsed}
            validate_label_dict(result)
            return result
        if isinstance(parsed, list):
            result = empty_labels()
            for item in parsed:
                token = str(item).strip().lower()
                if token not in _LABEL_ALIASES:
                    raise ValueError(f"Unknown label name in JSON list: {item!r}")
                result[_LABEL_ALIASES[token]] = 1
            return result
        raise ValueError(f"Unsupported JSON label payload: {cleaned!r}")

    # Strip optional leading 'Labels:' prefix if copied from formatted review cells
    if ":" in cleaned and cleaned.lower().startswith("labels:"):
        cleaned = cleaned.split(":", 1)[1].split("|", 1)[0].strip()
        if cleaned.upper() in {"NONE", "FAIR", "NONE (FAIR)"}:
            return empty_labels()

    result = empty_labels()
    tokens = [tok.strip().lower() for tok in _SPLIT_RE.split(cleaned) if tok.strip()]
    if not tokens:
        raise ValueError(f"Could not parse any label tokens from {raw!r}")
    for tok in tokens:
        if tok not in _LABEL_ALIASES:
            raise ValueError(f"Unknown label token {tok!r} in {raw!r}")
        result[_LABEL_ALIASES[tok]] = 1
    return result


class ChallengeRow(BaseModel):
    """Schema for each row in data/challenge/challenge_v1.jsonl."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., min_length=5)
    text: str = Field(..., min_length=10)
    labels: dict[str, int]
    category: ChallengeCategoryType
    test_type: TestType
    pair_id: str | None = None
    group_id: str | None = None
    difficulty: DifficultyType
    rationale: str = Field(..., min_length=10)
    author: Literal["ai-drafted"] = "ai-drafted"
    reviewed_by: str = Field(default="PENDING", min_length=2)

    @model_validator(mode="after")
    def _check_invariants(self) -> ChallengeRow:
        if not self.text.strip():
            raise ValueError("text cannot be whitespace-only")
        if self.category != "noise_ocr" and self.text != normalize_text(self.text):
            raise ValueError("non-noise_ocr challenge text must be normalized via normalize_text()")

        validate_label_dict(self.labels, "labels")

        if self.test_type == "DIR":
            if not self.pair_id:
                raise ValueError("DIR challenge item must define pair_id")
            if self.group_id is not None:
                raise ValueError("DIR challenge item must have group_id=None")
        elif self.test_type == "INV":
            if not self.group_id:
                raise ValueError("INV challenge item must define group_id")
            if self.pair_id is not None:
                raise ValueError("INV challenge item must have pair_id=None")
        else:
            if self.pair_id is not None or self.group_id is not None:
                raise ValueError("MFT challenge item must have pair_id=None and group_id=None")

        return self


class ProbeRow(BaseModel):
    """Schema for each row in data/probe/real_world_in.jsonl."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., min_length=5)
    text: str = Field(..., min_length=15)
    labels: dict[str, int]
    category: ProbeSiteCategoryType
    test_type: Literal["MFT"] = "MFT"
    pair_id: None = None
    group_id: None = None
    difficulty: DifficultyType = 2
    rationale: str = Field(..., min_length=10)
    author: Literal["public-web-excerpt"] = "public-web-excerpt"
    reviewed_by: str = Field(default="PENDING", min_length=2)
    source_id: str = Field(..., min_length=3)
    site_name: str = Field(..., min_length=2)
    site_category: ProbeSiteCategoryType
    source_url: str = Field(..., min_length=10)
    section_heading: str = Field(..., min_length=2)
    clause_order_in_section: int = Field(..., ge=1, le=8)
    page_order_in_source: int = Field(..., ge=1, le=8)
    accessed_on: str = Field(..., pattern=_DATE_RE.pattern)
    proposed_labels: dict[str, int]
    proposal_rationale: str = Field(..., min_length=10)
    final_labels: dict[str, int] | None = None
    verified_by: str = Field(default="PENDING", min_length=2)

    @model_validator(mode="after")
    def _check_probe_invariants(self) -> ProbeRow:
        if self.text != normalize_text(self.text):
            raise ValueError("probe text must be whitespace-normalized via normalize_text()")
        if not self.source_url.startswith("https://"):
            raise ValueError(f"probe source_url must use https://, got {self.source_url!r}")
        if self.category != self.site_category:
            raise ValueError("probe category and site_category must match")

        validate_label_dict(self.labels, "labels")
        validate_label_dict(self.proposed_labels, "proposed_labels")

        if self.final_labels is not None:
            validate_label_dict(self.final_labels, "final_labels")
            if self.labels != self.final_labels:
                raise ValueError("when final_labels is set, labels must equal final_labels")
            if self.verified_by == "PENDING":
                raise ValueError("when final_labels is set, verified_by cannot remain 'PENDING'")
        else:
            if self.labels != self.proposed_labels:
                raise ValueError("while final_labels is None, labels must equal proposed_labels")
            if self.verified_by != "PENDING":
                raise ValueError("verified_by cannot be set while final_labels is None")

        return self
