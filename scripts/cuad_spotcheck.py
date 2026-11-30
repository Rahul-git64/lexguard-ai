"""Generate deterministic 25-row CUAD spot-check CSV (seed 42, train split only)."""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAIN_PATH = ROOT / "data" / "processed" / "train.jsonl"
DEFAULT_OUT = ROOT / "data" / "audit" / "cuad_spotcheck.csv"
SEED = 42


def generate_cuad_spotcheck(
    train_path: Path = TRAIN_PATH,
    out_path: Path = DEFAULT_OUT,
    seed: int = SEED,
) -> Path:
    """Sample 15 hidden_non_refundable_deposit + 10 auto_renewal_trap CUAD rows from train."""
    train_rows = [
        json.loads(ln)
        for ln in train_path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    cuad_rows = [r for r in train_rows if r["source"] == "cuad"]
    cuad_rows.sort(key=lambda r: str(r["id"]))

    rng = random.Random(seed)

    hd_pool = [r for r in cuad_rows if int(r["labels"]["hidden_non_refundable_deposit"]) == 1]
    if len(hd_pool) < 15:
        raise RuntimeError(
            f"Need >= 15 train CUAD hidden_non_refundable_deposit rows, found {len(hd_pool)}"
        )
    sampled_hd = rng.sample(hd_pool, 15)
    used_ids = {str(r["id"]) for r in sampled_hd}

    ar_pool = [
        r
        for r in cuad_rows
        if int(r["labels"]["auto_renewal_trap"]) == 1 and str(r["id"]) not in used_ids
    ]
    if len(ar_pool) < 10:
        raise RuntimeError(f"Need >= 10 train CUAD auto_renewal_trap rows, found {len(ar_pool)}")
    sampled_ar = rng.sample(ar_pool, 10)

    records: list[dict[str, str]] = []
    for r in sampled_hd:
        records.append(
            {
                "id": str(r["id"]),
                "label": "hidden_non_refundable_deposit",
                "text": str(r["text"]),
                "my_verdict": "",
                "note": "",
            }
        )
    for r in sampled_ar:
        records.append(
            {
                "id": str(r["id"]),
                "label": "auto_renewal_trap",
                "text": str(r["text"]),
                "my_verdict": "",
                "note": "",
            }
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["id", "label", "text", "my_verdict", "note"]
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    return out_path


if __name__ == "__main__":
    written = generate_cuad_spotcheck()
    print(f"Wrote 25 CUAD train spot-check rows to {written}")
