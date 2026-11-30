"""Compact authoring helpers for Phase 1b CheckList challenge items."""

from __future__ import annotations

from typing import Any

from data_pipeline.schema import empty_labels, normalize_text

AR = "auto_renewal_trap"
DS = "data_selling"
FA = "forced_arbitration"
HD = "hidden_non_refundable_deposit"


def L(*positives: str) -> dict[str, int]:
    """Return a 4-key binary label dictionary with the specified keys set to 1."""
    out = empty_labels()
    for key in positives:
        if key not in out:
            raise ValueError(f"Unknown label key: {key}")
        out[key] = 1
    return out


FAIR: dict[str, int] = L()


def make_dir_pair(
    category: str,
    pair_tag: str,
    difficulty: int,
    text_a: str,
    labels_a: dict[str, int],
    rationale_a: str,
    text_b: str,
    labels_b: dict[str, int],
    rationale_b: str,
) -> list[dict[str, Any]]:
    """Construct a 2-item directional contrast pair (DIR) with minimal label-flipping edit."""
    pid = f"pair_{pair_tag}"
    norm = (lambda s: s.strip()) if category == "noise_ocr" else normalize_text
    return [
        {
            "text": norm(text_a),
            "labels": dict(labels_a),
            "category": category,
            "test_type": "DIR",
            "pair_id": pid,
            "group_id": None,
            "difficulty": difficulty,
            "rationale": normalize_text(rationale_a),
        },
        {
            "text": norm(text_b),
            "labels": dict(labels_b),
            "category": category,
            "test_type": "DIR",
            "pair_id": pid,
            "group_id": None,
            "difficulty": difficulty,
            "rationale": normalize_text(rationale_b),
        },
    ]


def make_inv_group(
    category: str,
    group_tag: str,
    difficulty: int,
    labels: dict[str, int],
    rationale: str,
    texts: list[str],
) -> list[dict[str, Any]]:
    """Construct a 3-to-5 item invariance group (INV) sharing identical labels."""
    gid = f"grp_{group_tag}"
    norm = (lambda s: s.strip()) if category == "noise_ocr" else normalize_text
    return [
        {
            "text": norm(txt),
            "labels": dict(labels),
            "category": category,
            "test_type": "INV",
            "pair_id": None,
            "group_id": gid,
            "difficulty": difficulty,
            "rationale": normalize_text(rationale),
        }
        for txt in texts
    ]


def make_mft(
    category: str,
    difficulty: int,
    text: str,
    labels: dict[str, int],
    rationale: str,
) -> dict[str, Any]:
    """Construct a standalone minimum-functionality test item (MFT)."""
    norm = (lambda s: s.strip()) if category == "noise_ocr" else normalize_text
    return {
        "text": norm(text),
        "labels": dict(labels),
        "category": category,
        "test_type": "MFT",
        "pair_id": None,
        "group_id": None,
        "difficulty": difficulty,
        "rationale": normalize_text(rationale),
    }
