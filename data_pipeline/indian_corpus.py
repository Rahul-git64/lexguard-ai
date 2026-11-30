"""Build and validate data/custom/indian_clauses.jsonl from curated Indian clauses."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

from data_pipeline._indian_audit_expansion import (
    EXPANSION_FAIR_CLAUSES,
    EXPANSION_PREDATORY_CLAUSES,
)
from data_pipeline._indian_hard_negatives import HARD_NEGATIVE_INDIAN_CLAUSES
from data_pipeline._indian_predatory import PREDATORY_INDIAN_CLAUSES
from data_pipeline.schema import ClauseRow, empty_labels, normalize_text, sha256_text

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "data" / "custom" / "indian_clauses.jsonl"
AUDIT_DIR = ROOT / "data" / "audit"


def load_audit_sample_ids(audit_dir: Path = AUDIT_DIR) -> set[str]:
    """Return all row IDs present in data/audit/audit_sample.csv."""
    audited: set[str] = set()
    fpath = audit_dir / "audit_sample.csv"
    if fpath.exists():
        with fpath.open(encoding="utf-8", newline="") as fh:
            for rec in csv.DictReader(fh):
                rid = (rec.get("id") or "").strip()
                if rid:
                    audited.add(rid)
    return audited


def build_indian_rows(audited_ids: set[str] | None = None) -> list[ClauseRow]:
    """Construct validated ClauseRow instances for all authored Indian clauses."""
    reviewed = audited_ids if audited_ids is not None else load_audit_sample_ids()
    base_families = {fam for _, fam, _, _, _ in PREDATORY_INDIAN_CLAUSES} | {
        fam for _, fam, _, _, _ in HARD_NEGATIVE_INDIAN_CLAUSES
    }
    exp_families = {fam for _, fam, _, _, _ in EXPANSION_PREDATORY_CLAUSES} | {
        fam for _, fam, _, _, _ in EXPANSION_FAIR_CLAUSES
    }
    overlap = base_families & exp_families
    if overlap:
        raise ValueError(f"Expansion families must be strictly disjoint from base: {overlap}")

    rows: list[ClauseRow] = []
    seen_ids: set[str] = set()
    seen_hashes: set[str] = set()

    for cid, family, active_labels, hint, raw_text in (
        PREDATORY_INDIAN_CLAUSES + EXPANSION_PREDATORY_CLAUSES
    ):
        if cid in seen_ids:
            raise ValueError(f"Duplicate Indian clause id: {cid}")
        seen_ids.add(cid)

        normed = normalize_text(raw_text)
        digest = sha256_text(normed)
        if digest in seen_hashes:
            raise ValueError(f"Duplicate Indian clause text at id {cid}")
        seen_hashes.add(digest)

        labels = empty_labels()
        for lbl in active_labels:
            labels[lbl] = 1

        rows.append(
            ClauseRow(
                id=cid,
                text=normed,
                source="custom_indian",
                domain="consumer",
                labels=labels,
                is_hard_negative=False,
                is_negated_safe=False,
                category_hint=hint,
                sha256=digest,
                mapping_confidence="high",
                template_family=family,
                authorship="ai-drafted",
                audited_in_sample=True if cid in reviewed else None,
                raw_source_id=cid,
            )
        )

    for cid, family, is_negated, hint, raw_text in (
        HARD_NEGATIVE_INDIAN_CLAUSES + EXPANSION_FAIR_CLAUSES
    ):
        if cid in seen_ids:
            raise ValueError(f"Duplicate Indian clause id: {cid}")
        seen_ids.add(cid)

        normed = normalize_text(raw_text)
        digest = sha256_text(normed)
        if digest in seen_hashes:
            raise ValueError(f"Duplicate Indian clause text at id {cid}")
        seen_hashes.add(digest)

        rows.append(
            ClauseRow(
                id=cid,
                text=normed,
                source="custom_indian",
                domain="consumer",
                labels=empty_labels(),
                is_hard_negative=True,
                is_negated_safe=is_negated,
                category_hint=hint,
                sha256=digest,
                mapping_confidence="high",
                template_family=family,
                authorship="ai-drafted",
                audited_in_sample=True if cid in reviewed else None,
                raw_source_id=cid,
            )
        )

    return rows


def write_indian_corpus(out_path: Path = DEFAULT_OUT) -> dict[str, object]:
    """Write data/custom/indian_clauses.jsonl and verify contrast-pair minimums."""
    rows = build_indian_rows()
    hints = Counter(r.category_hint for r in rows)
    if hints["fair_auto_renewal"] < 40:
        raise RuntimeError(f"Need >= 40 fair_auto_renewal rows, got {hints['fair_auto_renewal']}")
    if hints["fair_deposit"] < 30:
        raise RuntimeError(f"Need >= 30 fair_deposit rows, got {hints['fair_deposit']}")
    if hints["fair_arbitration"] < 30:
        raise RuntimeError(f"Need >= 30 fair_arbitration rows, got {hints['fair_arbitration']}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(row.to_json_line() + "\n")

    families = {r.template_family for r in rows}
    pos_counts = {
        lbl: sum(r.labels[lbl] for r in rows)
        for lbl in (
            "auto_renewal_trap",
            "data_selling",
            "forced_arbitration",
            "hidden_non_refundable_deposit",
        )
    }
    return {
        "total_rows": len(rows),
        "hard_negatives": sum(1 for r in rows if r.is_hard_negative),
        "negated_safe": sum(1 for r in rows if r.is_negated_safe),
        "families": len(families),
        "category_hints": dict(hints),
        "label_positives": pos_counts,
    }


if __name__ == "__main__":
    summary = write_indian_corpus()
    print(json.dumps(summary, indent=2))
