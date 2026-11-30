"""Unified Pydantic row schema and text normalization helpers for UnTrap datasets."""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

LABELS: tuple[str, ...] = (
    "auto_renewal_trap",
    "data_selling",
    "forced_arbitration",
    "hidden_non_refundable_deposit",
)

SourceType = Literal[
    "opp115",
    "princeton",
    "claudette_unfair_tos",
    "cuad",
    "custom_indian",
    "llm_synth",
    "real_world_probe",
]

DomainType = Literal["consumer", "b2b"]
ConfidenceType = Literal["high", "medium"]

_WHITESPACE_RE = re.compile(r"\s+")
_PUNCT_RE = re.compile(r"[^\w\s]")
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def normalize_text(text: str) -> str:
    """Normalize Unicode (NFKC) and collapse internal whitespace."""
    normed = unicodedata.normalize("NFKC", text)
    return _WHITESPACE_RE.sub(" ", normed).strip()


def sha256_text(text: str) -> str:
    """Compute hex SHA-256 of normalized clause text."""
    return hashlib.sha256(normalize_text(text).encode("utf-8")).hexdigest()


def near_duplicate_key(text: str) -> str:
    """Return lowercased, punctuation-stripped, whitespace-collapsed string for near-dupe checks."""
    lowered = unicodedata.normalize("NFKC", text).lower()
    no_punct = _PUNCT_RE.sub(" ", lowered)
    return _WHITESPACE_RE.sub(" ", no_punct).strip()


def empty_labels() -> dict[str, int]:
    """Return an all-zero label dictionary for the four target categories."""
    return {label: 0 for label in LABELS}


class ClauseRow(BaseModel):
    """Canonical schema for every clause row across processed splits and probes."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., min_length=3)
    text: str = Field(..., min_length=10)
    source: SourceType
    domain: DomainType
    labels: dict[str, int]
    is_hard_negative: bool
    is_negated_safe: bool
    category_hint: str = Field(..., min_length=1)
    sha256: str = Field(..., pattern=_SHA256_RE.pattern)
    mapping_confidence: ConfidenceType = "high"
    template_family: str | None = None
    authorship: str | None = None
    audited_in_sample: Literal[True] | None = None
    raw_source_id: str | None = None

    def to_json_line(self) -> str:
        """Serialize row to a single JSON line, emitting audited_in_sample only when True."""
        payload = self.model_dump()
        if payload.get("audited_in_sample") is None:
            payload.pop("audited_in_sample", None)
        return json.dumps(payload, ensure_ascii=False)

    @model_validator(mode="after")
    def _validate_invariants(self) -> ClauseRow:
        normed = normalize_text(self.text)
        if not normed:
            raise ValueError("text cannot be empty after normalization")
        if self.text != normed:
            raise ValueError("text must be normalized via normalize_text() before constructing ClauseRow")

        expected_sha = sha256_text(self.text)
        if self.sha256 != expected_sha:
            raise ValueError(f"sha256 mismatch: got {self.sha256}, expected {expected_sha}")

        if set(self.labels.keys()) != set(LABELS):
            raise ValueError(f"labels keys must equal {set(LABELS)}, got {set(self.labels.keys())}")
        for key, val in self.labels.items():
            if val not in (0, 1) or isinstance(val, bool):
                raise ValueError(f"label '{key}' must be integer 0 or 1, got {val!r}")

        has_positive = any(v == 1 for v in self.labels.values())
        if self.is_hard_negative and has_positive:
            raise ValueError("is_hard_negative=True row must have all labels == 0")
        if self.is_negated_safe and has_positive:
            raise ValueError("is_negated_safe=True row must have all labels == 0")

        if self.source == "custom_indian":
            if self.authorship != "ai-drafted":
                raise ValueError("custom_indian rows must set authorship='ai-drafted'")
            if not self.template_family:
                raise ValueError("custom_indian rows must set a non-empty template_family")

        if self.source == "cuad" and self.domain != "b2b":
            raise ValueError("cuad rows must set domain='b2b'")

        return self
