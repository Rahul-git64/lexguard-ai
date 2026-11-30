"""Unit and integration tests for Phase 1 dataset construction and split hygiene."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

import pytest
from pydantic import ValidationError

from data_pipeline.build_splits import stratified_group_split
from data_pipeline.schema import (
    LABELS,
    ClauseRow,
    empty_labels,
    near_duplicate_key,
    normalize_text,
    sha256_text,
)
from scripts.audit_sample import generate_audit_sample
from scripts.cuad_spotcheck import generate_cuad_spotcheck
from scripts.eval.data_report import compute_data_report


def _make_row(
    cid: str,
    text: str,
    *,
    source: str = "opp115",
    domain: str = "consumer",
    pos_label: str | None = None,
    is_hn: bool = False,
    is_neg: bool = False,
    family: str | None = None,
    authorship: str | None = None,
) -> ClauseRow:
    normed = normalize_text(text)
    labels = empty_labels()
    if pos_label:
        labels[pos_label] = 1
    return ClauseRow(
        id=cid,
        text=normed,
        source=source,  # type: ignore[arg-type]
        domain=domain,  # type: ignore[arg-type]
        labels=labels,
        is_hard_negative=is_hn,
        is_negated_safe=is_neg,
        category_hint=pos_label or "baseline",
        sha256=sha256_text(normed),
        template_family=family,
        authorship=authorship,
    )


def test_schema_validates_and_enforces_invariants() -> None:
    """ClauseRow accepts valid rows across domains and rejects invariant violations."""
    valid_ind = _make_row(
        "ind_t1",
        "We never sell your KYC records to third-party brokers.",
        source="custom_indian",
        is_hn=True,
        is_neg=True,
        family="fam_test_1",
        authorship="ai-drafted",
    )
    assert valid_ind.domain == "consumer"
    assert '"human_reviewed"' not in valid_ind.to_json_line()
    valid_ind.human_reviewed = True
    assert '"human_reviewed": true' in valid_ind.to_json_line()

    valid_cuad = _make_row(
        "cuad_t1",
        "This Agreement automatically renews for one year unless 60 days prior written notice is given.",
        source="cuad",
        domain="b2b",
        pos_label="auto_renewal_trap",
    )
    assert valid_cuad.domain == "b2b"

    valid_probe = _make_row(
        "probe_t1",
        "Disputes shall be referred to a sole arbitrator nominated by the Lender.",
        source="real_world_probe",
        pos_label="forced_arbitration",
        authorship="real-world-verbatim",
    )
    assert valid_probe.source == "real_world_probe"

    # Hard negative cannot have a positive label
    with pytest.raises(ValidationError):
        _make_row(
            "bad_hn",
            "Your trial automatically bills INR 999 every month.",
            pos_label="auto_renewal_trap",
            is_hn=True,
        )

    # CUAD must have domain == 'b2b'
    with pytest.raises(ValidationError):
        _make_row(
            "bad_cuad",
            "Automatically renews unless 45 days prior written notice is provided.",
            source="cuad",
            domain="consumer",
            pos_label="auto_renewal_trap",
        )

    # custom_indian requires authorship='ai-drafted, human-reviewed' and template_family
    with pytest.raises(ValidationError):
        _make_row(
            "bad_ind",
            "Security deposit of Rs. 50,000 is non-refundable upon vacating.",
            source="custom_indian",
            pos_label="hidden_non_refundable_deposit",
            family="fam_x",
            authorship=None,
        )


def test_no_cross_split_exact_near_or_family_overlap(repo_root: Path) -> None:
    """Processed splits have zero exact, near-duplicate, or template_family overlap."""
    processed = repo_root / "data" / "processed"
    sha_to_splits: dict[str, set[str]] = {}
    near_to_splits: dict[str, set[str]] = {}
    fam_to_splits: dict[str, set[str]] = {}

    for split_name in ("train", "val", "test"):
        with (processed / f"{split_name}.jsonl").open(encoding="utf-8") as fh:
            for line in fh:
                row = ClauseRow.model_validate_json(line)
                sha_to_splits.setdefault(row.sha256, set()).add(split_name)
                near_to_splits.setdefault(near_duplicate_key(row.text), set()).add(split_name)
                if row.template_family:
                    fam_to_splits.setdefault(row.template_family, set()).add(split_name)

    assert sum(1 for v in sha_to_splits.values() if len(v) > 1) == 0
    assert sum(1 for v in near_to_splits.values() if len(v) > 1) == 0
    assert sum(1 for v in fam_to_splits.values() if len(v) > 1) == 0


def test_deterministic_split_seed_42() -> None:
    """Group-aware splitter produces identical splits across repeated seed=42 runs."""
    fixture_rows: list[ClauseRow] = []
    for i in range(40):
        lbl = LABELS[i % len(LABELS)] if i < 12 else None
        fixture_rows.append(
            _make_row(
                f"fx_{i:03d}",
                f"Sample contractual clause number {i} governing consumer obligations and terms.",
                pos_label=lbl,
                is_hn=(lbl is None and i < 20),
                is_neg=(lbl is None and i < 20),
            )
        )
    # Plant punctuation-variant near-duplicate pair
    fixture_rows.append(
        _make_row("fx_near_a", "We do not sell, rent, or trade your personal data!")
    )
    fixture_rows.append(
        _make_row("fx_near_b", "We do not sell rent or trade your personal data.")
    )

    run1 = stratified_group_split(fixture_rows, seed=42)
    run2 = stratified_group_split(fixture_rows, seed=42)

    for split_name in ("train", "val", "test"):
        assert [r.id for r in run1[split_name]] == [r.id for r in run2[split_name]]

    # Near-duplicate pair must land in the exact same split
    split_of_near = {
        s for s in ("train", "val", "test") for r in run1[s] if r.id in {"fx_near_a", "fx_near_b"}
    }
    assert len(split_of_near) == 1


def test_hard_negatives_and_contrast_pairs_present(repo_root: Path) -> None:
    """Val and test contain sufficient hard negatives and custom corpus meets contrast minimums."""
    processed = repo_root / "data" / "processed"
    for split_name, min_hn in (("val", 14), ("test", 20)):
        rows = [
            ClauseRow.model_validate_json(ln)
            for ln in (processed / f"{split_name}.jsonl").read_text(encoding="utf-8").splitlines()
            if ln.strip()
        ]
        hn_rows = [r for r in rows if r.is_hard_negative]
        neg_rows = [r for r in rows if r.is_negated_safe]
        assert len(hn_rows) >= min_hn
        assert len(neg_rows) >= 10
        assert all(sum(r.labels.values()) == 0 for r in hn_rows)

    indian_rows = [
        ClauseRow.model_validate_json(ln)
        for ln in (repo_root / "data" / "custom" / "indian_clauses.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if ln.strip()
    ]
    hints = Counter(r.category_hint for r in indian_rows)
    assert hints["fair_auto_renewal"] >= 40
    assert hints["fair_deposit"] >= 30
    assert hints["fair_arbitration"] >= 30


def test_relabel_log_applied(repo_root: Path) -> None:
    """Known upstream mislabeled lead-selling row opp_115_5e68fa1a1a82 is relabeled positive."""
    processed = repo_root / "data" / "processed"
    found: ClauseRow | None = None
    for split_name in ("train", "val", "test"):
        for ln in (processed / f"{split_name}.jsonl").read_text(encoding="utf-8").splitlines():
            if '"opp_115_5e68fa1a1a82"' in ln:
                found = ClauseRow.model_validate_json(ln)
                break
    assert found is not None
    assert found.labels["data_selling"] == 1
    assert found.is_hard_negative is False
    assert found.is_negated_safe is False


def test_audit_sample_and_probe_isolation(repo_root: Path, tmp_path: Path) -> None:
    """Audit sampler produces 50 train/val rows without touching test, and probe stays isolated."""
    processed = repo_root / "data" / "processed"
    test_ids = {
        json.loads(ln)["id"]
        for ln in (processed / "test.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    }
    out_csv = tmp_path / "audit_sample.csv"
    generate_audit_sample(processed_dir=processed, out_path=out_csv, seed=42)

    with out_csv.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == ["id", "source", "text", "labels", "my_verdict", "note"]
        sampled = list(reader)

    assert len(sampled) == 50
    assert len({r["id"] for r in sampled}) == 50
    assert not ({r["id"] for r in sampled} & test_ids)

    probe_file = repo_root / "data" / "probe" / "real_world_in.jsonl"
    assert probe_file.exists()
    for split_name in ("train", "val", "test"):
        for ln in (processed / f"{split_name}.jsonl").read_text(encoding="utf-8").splitlines():
            assert json.loads(ln)["source"] != "real_world_probe"

    # Verify CUAD train-only spot-check CSV and strict human_reviewed tagging
    cuad_csv = tmp_path / "cuad_spotcheck.csv"
    generate_cuad_spotcheck(train_path=processed / "train.jsonl", out_path=cuad_csv, seed=42)
    with cuad_csv.open(encoding="utf-8", newline="") as fh:
        cuad_reader = csv.DictReader(fh)
        assert cuad_reader.fieldnames == ["id", "label", "text", "my_verdict", "note"]
        cuad_sampled = list(cuad_reader)
    assert len(cuad_sampled) == 25
    lbl_counts = Counter(r["label"] for r in cuad_sampled)
    assert lbl_counts["hidden_non_refundable_deposit"] == 15
    assert lbl_counts["auto_renewal_trap"] == 10
    assert not ({r["id"] for r in cuad_sampled} & test_ids)

    audited_ids: set[str] = set()
    for fname in ("audit_sample.csv", "cuad_spotcheck.csv"):
        with (repo_root / "data" / "audit" / fname).open(encoding="utf-8", newline="") as fh:
            for rec in csv.DictReader(fh):
                if (rec.get("my_verdict") or "").strip():
                    audited_ids.add(rec["id"])

    for split_name in ("train", "val", "test"):
        for ln in (processed / f"{split_name}.jsonl").read_text(encoding="utf-8").splitlines():
            raw = json.loads(ln)
            if raw["source"] == "custom_indian":
                assert raw["authorship"] == "ai-drafted"
            if raw["id"] in audited_ids:
                assert raw.get("human_reviewed") is True
            else:
                assert "human_reviewed" not in raw


def test_data_report_schema_and_drop_accounting(repo_root: Path) -> None:
    """compute_data_report emits all required gate keys plus source positives and drop counts."""
    report = compute_data_report(processed_dir=repo_root / "data" / "processed")
    assert int(report["total_rows"]) >= 4500  # type: ignore[arg-type]
    assert report["schema_violations"] == 0
    assert report["cross_split_exact_duplicates"] == 0
    assert report["cross_split_near_duplicates"] == 0
    assert "label_positives_by_source" in report
    drops = report["dropped_by_rule"]
    assert isinstance(drops, dict)
    assert drops["opp115_tracking_cookie_only_dropped"] > 0
    assert drops["cuad_routine_renewal_dropped"] > 0
