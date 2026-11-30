"""Generate a deterministic 50-row manual label-audit CSV (seed 42) from train/val splits."""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"
DEFAULT_OUT = ROOT / "data" / "audit" / "audit_sample.csv"
SEED = 42


def generate_audit_sample(
    processed_dir: Path = PROCESSED_DIR,
    out_path: Path = DEFAULT_OUT,
    seed: int = SEED,
) -> Path:
    """Sample 50 rows (20 hard negatives, 15 Indian rows, 15 others) from train+val."""
    pool: list[dict[str, object]] = []
    for split_name in ("train.jsonl", "val.jsonl"):
        split_path = processed_dir / split_name
        with split_path.open(encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    pool.append(json.loads(line))

    pool.sort(key=lambda r: str(r["id"]))
    rng = random.Random(seed)

    hard_negs = [r for r in pool if bool(r["is_hard_negative"])]
    if len(hard_negs) < 20:
        raise RuntimeError(f"Need >= 20 hard negatives in train+val, found {len(hard_negs)}")
    sampled_hn = rng.sample(hard_negs, 20)
    used_ids = {str(r["id"]) for r in sampled_hn}

    indian_other = [
        r for r in pool if r["source"] == "custom_indian" and str(r["id"]) not in used_ids
    ]
    if len(indian_other) < 15:
        raise RuntimeError(f"Need >= 15 custom_indian rows remaining, found {len(indian_other)}")
    sampled_indian = rng.sample(indian_other, 15)
    used_ids.update(str(r["id"]) for r in sampled_indian)

    external_other = [
        r for r in pool if r["source"] != "custom_indian" and str(r["id"]) not in used_ids
    ]
    if len(external_other) < 15:
        raise RuntimeError(f"Need >= 15 external rows remaining, found {len(external_other)}")
    sampled_external = rng.sample(external_other, 15)

    combined = sampled_hn + sampled_indian + sampled_external
    rng.shuffle(combined)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["id", "source", "text", "labels", "my_verdict", "note"]
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in combined:
            writer.writerow(
                {
                    "id": row["id"],
                    "source": row["source"],
                    "text": row["text"],
                    "labels": json.dumps(row["labels"], sort_keys=True),
                    "my_verdict": "",
                    "note": "",
                }
            )
    return out_path


if __name__ == "__main__":
    written = generate_audit_sample()
    print(f"Wrote 50 audit rows to {written}")
