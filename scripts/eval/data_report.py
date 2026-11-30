"""Compute dataset quality, leakage, and provenance metrics into reports/data_report.json."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from pydantic import ValidationError

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data_pipeline.schema import LABELS, ClauseRow, near_duplicate_key  # noqa: E402

PROCESSED_DIR = ROOT / "data" / "processed"
DROP_STATS_PATH = ROOT / "data" / "raw" / "drop_stats.json"
MANIFEST_PATH = PROCESSED_DIR / "MANIFEST.json"
OUT_REPORT = ROOT / "reports" / "data_report.json"


def compute_data_report(
    processed_dir: Path = PROCESSED_DIR,
    drop_stats_path: Path = DROP_STATS_PATH,
    manifest_path: Path = MANIFEST_PATH,
) -> dict[str, object]:
    """Compute exact Phase 1 report dictionary from processed JSONL splits."""
    split_names = ("train", "val", "test")
    split_rows: dict[str, list[ClauseRow]] = {s: [] for s in split_names}
    schema_violations = 0

    for s in split_names:
        path = processed_dir / f"{s}.jsonl"
        if not path.exists():
            raise FileNotFoundError(f"Missing split file: {path}")
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                try:
                    row = ClauseRow.model_validate_json(line)
                    split_rows[s].append(row)
                except (ValidationError, ValueError):
                    schema_violations += 1

    all_rows = [r for s in split_names for r in split_rows[s]]
    total_rows = len(all_rows)
    if total_rows == 0:
        raise RuntimeError("Processed splits contain 0 valid rows")

    # Cross-split exact SHA-256 duplicates and normalized near-duplicates
    sha_splits: dict[str, set[str]] = {}
    near_splits: dict[str, set[str]] = {}
    family_splits: dict[str, set[str]] = {}

    for s in split_names:
        for r in split_rows[s]:
            sha_splits.setdefault(r.sha256, set()).add(s)
            nkey = near_duplicate_key(r.text)
            if nkey:
                near_splits.setdefault(nkey, set()).add(s)
            if r.template_family:
                fam_id = f"{r.source}::{r.template_family}"
                family_splits.setdefault(fam_id, set()).add(s)

    cross_exact = sum(1 for splits_set in sha_splits.values() if len(splits_set) > 1)
    cross_near = sum(1 for splits_set in near_splits.values() if len(splits_set) > 1)
    cross_family = sum(1 for splits_set in family_splits.values() if len(splits_set) > 1)

    source_counts = Counter(r.source for r in all_rows)
    domain_counts = Counter(r.domain for r in all_rows)
    splits_count = {s: len(split_rows[s]) for s in split_names}
    split_ratio = {s: round(splits_count[s] / total_rows, 4) for s in split_names}

    hard_negatives = {
        "total": sum(1 for r in all_rows if r.is_hard_negative),
        "train": sum(1 for r in split_rows["train"] if r.is_hard_negative),
        "val": sum(1 for r in split_rows["val"] if r.is_hard_negative),
        "test": sum(1 for r in split_rows["test"] if r.is_hard_negative),
    }

    label_positives = {
        s: {lbl: sum(r.labels[lbl] for r in split_rows[s]) for lbl in LABELS}
        for s in split_names
    }

    sources_sorted = sorted(source_counts.keys())
    label_positives_by_source = {
        src: {
            lbl: sum(r.labels[lbl] for r in all_rows if r.source == src)
            for lbl in LABELS
        }
        for src in sources_sorted
    }

    dropped_by_rule: dict[str, int] = {}
    if drop_stats_path.exists():
        raw_drops = json.loads(drop_stats_path.read_text(encoding="utf-8")).get(
            "dropped_by_rule", {}
        )
        dropped_by_rule.update({str(k): int(v) for k, v in raw_drops.items()})
    elif manifest_path.exists():
        man_drops = json.loads(manifest_path.read_text(encoding="utf-8")).get(
            "dropped_by_rule", {}
        )
        dropped_by_rule.update({str(k): int(v) for k, v in man_drops.items()})

    if manifest_path.exists():
        manifest_obj = json.loads(manifest_path.read_text(encoding="utf-8"))
        if "exact_duplicates_dropped_pre_split" in manifest_obj:
            dropped_by_rule["exact_duplicates_dropped_pre_split"] = int(
                manifest_obj["exact_duplicates_dropped_pre_split"]
            )

    return {
        "total_rows": total_rows,
        "sources": dict(sorted(source_counts.items())),
        "domains": dict(sorted(domain_counts.items())),
        "splits": splits_count,
        "split_ratio": split_ratio,
        "schema_violations": schema_violations,
        "cross_split_exact_duplicates": cross_exact,
        "cross_split_near_duplicates": cross_near,
        "cross_split_template_family_overlaps": cross_family,
        "hard_negatives": hard_negatives,
        "label_positives": label_positives,
        "label_positives_by_source": label_positives_by_source,
        "dropped_by_rule": dict(sorted(dropped_by_rule.items())),
    }


def main() -> None:
    report = compute_data_report()
    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUT_REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
