"""Deduplicate unified candidates, apply relabel log, and build leakage-free 80/10/10 splits."""

from __future__ import annotations

import csv
import hashlib
import json
import random
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from data_pipeline.indian_corpus import load_audit_sample_ids
from data_pipeline.schema import (
    LABELS,
    ClauseRow,
    near_duplicate_key,
    normalize_text,
    sha256_text,
)

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CANDIDATES = ROOT / "data" / "raw" / "unified_candidates.jsonl"
DEFAULT_RELABEL_LOG = ROOT / "data" / "relabel_log.csv"
DEFAULT_PROCESSED_DIR = ROOT / "data" / "processed"
SEED = 42
SPLIT_SHARES: dict[str, float] = {"train": 0.80, "val": 0.10, "test": 0.10}


class _UnionFind:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if ra < rb:
                self.parent[rb] = ra
            else:
                self.parent[ra] = rb


def load_relabel_overrides(relabel_csv: Path) -> dict[str, tuple[dict[str, int], dict[str, int]]]:
    """Load id -> (old_labels, new_labels) mapping from data/relabel_log.csv."""
    overrides: dict[str, tuple[dict[str, int], dict[str, int]]] = {}
    if not relabel_csv.exists():
        return overrides
    with relabel_csv.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for rec in reader:
            rid = rec["id"].strip()
            if not rid:
                continue
            old_lbl = {k: int(v) for k, v in json.loads(rec["old_labels"]).items()}
            new_lbl = {k: int(v) for k, v in json.loads(rec["new_labels"]).items()}
            overrides[rid] = (old_lbl, new_lbl)
    return overrides


def deduplicate_and_relabel(
    raw_rows: list[dict[str, object]],
    overrides: dict[str, tuple[dict[str, int], dict[str, int]]],
) -> tuple[list[ClauseRow], dict[str, int]]:
    """Normalize, apply relabel overrides, and drop exact SHA-256 duplicates before splitting."""
    applied_relabels: set[str] = set()
    normalized_items: list[dict[str, object]] = []

    for item in raw_rows:
        row = dict(item)
        normed = normalize_text(str(row["text"]))
        digest = sha256_text(normed)
        row["text"] = normed
        row["sha256"] = digest
        rid = str(row["id"])

        if rid in overrides:
            old_expected, new_labels = overrides[rid]
            current_labels = {k: int(v) for k, v in dict(row["labels"]).items()}  # type: ignore[arg-type]
            if current_labels != old_expected:
                raise ValueError(
                    f"Relabel old_labels mismatch for {rid}: got {current_labels}, expected {old_expected}"
                )
            row["labels"] = dict(new_labels)
            if any(v == 1 for v in new_labels.values()):
                row["is_hard_negative"] = False
                row["is_negated_safe"] = False
                active = [k for k, v in new_labels.items() if v == 1]
                row["category_hint"] = active[0] if len(active) == 1 else "multi_label"
            applied_relabels.add(rid)

        normalized_items.append(row)

    missing_relabels = set(overrides.keys()) - applied_relabels
    if missing_relabels:
        raise KeyError(f"Relabel IDs in relabel_log.csv not found in candidates: {sorted(missing_relabels)}")

    # Sort so custom_indian takes precedence on cross-source collision, then deterministic by id
    source_priority = {
        "custom_indian": 0,
        "opp115": 1,
        "claudette_unfair_tos": 2,
        "cuad": 3,
        "princeton": 4,
    }
    normalized_items.sort(
        key=lambda r: (source_priority.get(str(r["source"]), 9), str(r["id"]))
    )

    by_sha: dict[str, dict[str, object]] = {}
    exact_dupes_dropped = 0
    for row in normalized_items:
        sha = str(row["sha256"])
        if sha not in by_sha:
            by_sha[sha] = row
        else:
            exact_dupes_dropped += 1
            existing = by_sha[sha]
            ex_lbl = dict(existing["labels"])  # type: ignore[arg-type]
            nw_lbl = dict(row["labels"])  # type: ignore[arg-type]
            merged = {lbl: max(int(ex_lbl[lbl]), int(nw_lbl[lbl])) for lbl in LABELS}
            existing["labels"] = merged
            if any(v == 1 for v in merged.values()):
                existing["is_hard_negative"] = False
                existing["is_negated_safe"] = False

    validated = [ClauseRow.model_validate(r) for r in by_sha.values()]
    validated.sort(key=lambda r: r.id)
    stats = {
        "exact_duplicates_dropped_pre_split": exact_dupes_dropped,
        "relabels_applied": len(applied_relabels),
    }
    return validated, stats


def stratified_group_split(
    rows: list[ClauseRow],
    seed: int = SEED,
) -> dict[str, list[ClauseRow]]:
    """Split rows 80/10/10 (seed 42) keeping near-duplicates and template_family groups together."""
    n = len(rows)
    uf = _UnionFind(n)

    by_near_key: dict[str, int] = {}
    by_family: dict[str, int] = {}

    for idx, row in enumerate(rows):
        nkey = near_duplicate_key(row.text)
        if nkey:
            if nkey in by_near_key:
                uf.union(idx, by_near_key[nkey])
            else:
                by_near_key[nkey] = idx
        if row.template_family:
            fam_key = f"{row.source}::{row.template_family}"
            if fam_key in by_family:
                uf.union(idx, by_family[fam_key])
            else:
                by_family[fam_key] = idx

    clusters_map: dict[int, list[ClauseRow]] = defaultdict(list)
    for idx, row in enumerate(rows):
        clusters_map[uf.find(idx)].append(row)

    clusters = list(clusters_map.values())
    for cl in clusters:
        cl.sort(key=lambda r: r.id)
    clusters.sort(key=lambda cl: cl[0].id)

    rng = random.Random(seed)
    rng.shuffle(clusters)

    # Compute global feature totals for iterative stratification
    def _row_feats(r: ClauseRow) -> list[str]:
        feats = [f"src:{r.source}"]
        for lbl in LABELS:
            if r.labels[lbl] == 1:
                feats.append(f"lbl:{lbl}")
        if r.is_hard_negative:
            feats.append("hn:1")
        if r.is_negated_safe:
            feats.append("neg:1")
        return feats

    feat_totals: Counter[str] = Counter()
    for r in rows:
        for f in _row_feats(r):
            feat_totals[f] += 1

    # Order clusters from rarest feature / largest group first so scarce positives stratify tightly
    def _cluster_rarity(cl: list[ClauseRow]) -> tuple[int, int]:
        cl_feats = [f for r in cl for f in _row_feats(r) if f.startswith(("lbl:", "hn:", "neg:"))]
        rarest = min((feat_totals[f] for f in cl_feats), default=n + 1)
        return (rarest, -len(cl))

    clusters.sort(key=_cluster_rarity)

    splits = ("train", "val", "test")
    desired_rows = {s: SPLIT_SHARES[s] * n for s in splits}
    desired_feats = {
        s: {f: SPLIT_SHARES[s] * tot for f, tot in feat_totals.items()}
        for s in splits
    }
    assigned: dict[str, list[ClauseRow]] = {s: [] for s in splits}
    current_rows = {s: 0 for s in splits}

    for cl in clusters:
        cl_size = len(cl)
        cl_feat_counts: Counter[str] = Counter()
        for r in cl:
            for f in _row_feats(r):
                cl_feat_counts[f] += 1

        rare_feats = [f for f in cl_feat_counts if f.startswith(("lbl:", "hn:", "neg:"))]
        best_split = "train"
        best_score = float("-inf")

        for s in splits:
            row_deficit_ratio = (desired_rows[s] - current_rows[s]) / max(desired_rows[s], 1.0)
            # Soft cap penalty if a split is already over target size
            over_penalty = 0.0
            if current_rows[s] + cl_size > desired_rows[s] + max(2.0, 0.005 * n):
                excess = current_rows[s] + cl_size - desired_rows[s]
                over_penalty = -5.0 * (excess / max(desired_rows[s], 1.0))

            if rare_feats:
                # Focus on rarest feature in this cluster
                target_f = min(rare_feats, key=lambda f: feat_totals[f])
                denom = max(feat_totals[target_f] * SPLIT_SHARES[s], 1.0)
                rare_ratio = desired_feats[s][target_f] / denom
                sec_ratios = [
                    desired_feats[s][f] / max(feat_totals[f] * SPLIT_SHARES[s], 1.0)
                    for f in cl_feat_counts
                ]
                sec_mean = sum(sec_ratios) / len(sec_ratios)
                score = 3.0 * rare_ratio + 0.5 * sec_mean + 0.5 * row_deficit_ratio + over_penalty
            else:
                src_f = f"src:{cl[0].source}"
                denom = max(feat_totals[src_f] * SPLIT_SHARES[s], 1.0)
                src_ratio = desired_feats[s][src_f] / denom
                score = 1.5 * src_ratio + 2.0 * row_deficit_ratio + over_penalty

            if score > best_score:
                best_score = score
                best_split = s

        assigned[best_split].extend(cl)
        current_rows[best_split] += cl_size
        for f, cnt in cl_feat_counts.items():
            desired_feats[best_split][f] -= cnt

    # Deterministically shuffle inside each split with seed
    for i, s in enumerate(splits):
        assigned[s].sort(key=lambda r: r.id)
        split_rng = random.Random(seed + i + 1)
        split_rng.shuffle(assigned[s])

    return assigned


def build_and_export_splits(
    candidates_path: Path = DEFAULT_CANDIDATES,
    relabel_csv: Path = DEFAULT_RELABEL_LOG,
    processed_dir: Path = DEFAULT_PROCESSED_DIR,
    seed: int = SEED,
) -> dict[str, object]:
    """Run full deduplication, relabeling, splitting, zipping, and MANIFEST.json creation."""
    raw_rows: list[dict[str, object]] = []
    with candidates_path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                raw_rows.append(json.loads(line))

    overrides = load_relabel_overrides(relabel_csv)
    deduped_rows, dedup_stats = deduplicate_and_relabel(raw_rows, overrides)
    splits = stratified_group_split(deduped_rows, seed=seed)

    audited_ids = load_audit_sample_ids()
    for split_name in ("train", "val", "test"):
        for row in splits[split_name]:
            row.audited_in_sample = True if row.id in audited_ids else None

    processed_dir.mkdir(parents=True, exist_ok=True)
    file_hashes: dict[str, dict[str, object]] = {}

    for split_name in ("train", "val", "test"):
        out_file = processed_dir / f"{split_name}.jsonl"
        with out_file.open("w", encoding="utf-8", newline="\n") as fh:
            for row in splits[split_name]:
                fh.write(row.to_json_line() + "\n")
        digest = hashlib.sha256(out_file.read_bytes()).hexdigest()
        file_hashes[f"{split_name}.jsonl"] = {
            "rows": len(splits[split_name]),
            "bytes": out_file.stat().st_size,
            "sha256": digest,
        }

    # Export reproducible ZIP archive for Google Drive / Colab Pro notebooks
    zip_path = processed_dir / "untrap_splits.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for split_name in ("train", "val", "test"):
            fname = f"{split_name}.jsonl"
            info = zipfile.ZipInfo(filename=fname, date_time=(2026, 11, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, (processed_dir / fname).read_bytes())

    drop_stats_file = ROOT / "data" / "raw" / "drop_stats.json"
    dropped_by_rule: dict[str, int] = {}
    if drop_stats_file.exists():
        dropped_by_rule = json.loads(drop_stats_file.read_text(encoding="utf-8")).get(
            "dropped_by_rule", {}
        )

    zip_sha = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    manifest = {
        "seed": seed,
        "total_rows": len(deduped_rows),
        "exact_duplicates_dropped_pre_split": dedup_stats["exact_duplicates_dropped_pre_split"],
        "relabels_applied": dedup_stats["relabels_applied"],
        "dropped_by_rule": dropped_by_rule,
        "files": file_hashes,
        "archive": {
            "filename": "untrap_splits.zip",
            "bytes": zip_path.stat().st_size,
            "sha256": zip_sha,
        },
    }
    (processed_dir / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


if __name__ == "__main__":
    result = build_and_export_splits()
    print(json.dumps(result, indent=2))
