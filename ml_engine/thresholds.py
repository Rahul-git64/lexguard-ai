"""Validation-only per-label threshold calibration subject to hard-negative FPR <= 5%."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score

from data_pipeline.schema import LABELS


def evaluate_multilabel_predictions(
    probs: np.ndarray,
    y_true: np.ndarray,
    thresholds: dict[str, float],
    is_hard_negative: np.ndarray | None = None,
    is_negated_safe: np.ndarray | None = None,
) -> dict[str, object]:
    """Compute per-label, macro, micro, and hard-negative FPR metrics."""
    per_label: dict[str, dict[str, float | int]] = {}
    per_label_f1: dict[str, float] = {}
    pred_cols: list[np.ndarray] = []

    for k, lbl in enumerate(LABELS):
        tau = float(thresholds[lbl])
        yk = y_true[:, k].astype(np.int32)
        pk = probs[:, k].astype(np.float64)
        pred_k = (pk >= tau).astype(np.int32)
        pred_cols.append(pred_k)

        prec_k = float(precision_score(yk, pred_k, zero_division=0))
        rec_k = float(recall_score(yk, pred_k, zero_division=0))
        f1_k = float(f1_score(yk, pred_k, zero_division=0))
        prauc_k = float(average_precision_score(yk, pk)) if int(yk.sum()) > 0 else 0.0

        per_label_f1[lbl] = round(f1_k, 4)
        per_label[lbl] = {
            "threshold": round(tau, 4),
            "precision": round(prec_k, 4),
            "recall": round(rec_k, 4),
            "f1": round(f1_k, 4),
            "pr_auc": round(prauc_k, 4),
            "support": int(yk.sum()),
        }

    pred_mat = np.column_stack(pred_cols)
    macro_prec = float(np.mean([float(per_label[lbl]["precision"]) for lbl in LABELS]))
    macro_rec = float(np.mean([float(per_label[lbl]["recall"]) for lbl in LABELS]))
    macro_f1 = float(np.mean([float(per_label[lbl]["f1"]) for lbl in LABELS]))
    macro_prauc = float(np.mean([float(per_label[lbl]["pr_auc"]) for lbl in LABELS]))
    micro_f1 = float(f1_score(y_true.ravel(), pred_mat.ravel(), zero_division=0))

    result: dict[str, object] = {
        "per_label": per_label,
        "per_label_f1": per_label_f1,
        "macro": {
            "precision": round(macro_prec, 4),
            "recall": round(macro_rec, 4),
            "f1": round(macro_f1, 4),
            "pr_auc": round(macro_prauc, 4),
        },
        "micro_f1": round(micro_f1, 4),
    }

    if is_hard_negative is not None:
        hn_mask = is_hard_negative.astype(bool)
        hn_n = int(hn_mask.sum())
        hn_fp = int((pred_mat[hn_mask].sum(axis=1) > 0).sum()) if hn_n > 0 else 0
        result["hard_negative_fpr"] = round(hn_fp / hn_n, 4) if hn_n > 0 else 0.0
        result["hard_negative_n"] = hn_n

    if is_negated_safe is not None:
        neg_mask = is_negated_safe.astype(bool)
        neg_n = int(neg_mask.sum())
        neg_fp = int((pred_mat[neg_mask].sum(axis=1) > 0).sum()) if neg_n > 0 else 0
        result["negated_safe_fpr"] = round(neg_fp / neg_n, 4) if neg_n > 0 else 0.0
        result["negated_safe_n"] = neg_n

    return result


def tune_thresholds_on_val(
    val_probs: np.ndarray,
    val_y: np.ndarray,
    val_is_hard_negative: np.ndarray,
    val_is_negated_safe: np.ndarray | None = None,
    max_hn_fpr: float = 0.05,
) -> dict[str, object]:
    """Select per-label thresholds strictly on val maximizing F1 subject to val HN FPR <= 5%."""
    hn_mask = val_is_hard_negative.astype(bool)
    neg_mask = val_is_negated_safe.astype(bool) if val_is_negated_safe is not None else hn_mask
    grid = np.round(np.arange(0.15, 0.901, 0.01), 2)

    chosen: dict[str, float] = {}
    for k, lbl in enumerate(LABELS):
        yk = val_y[:, k].astype(np.int32)
        pk = val_probs[:, k]
        best_tau = 0.50
        best_f1 = -1.0

        for tau in grid:
            pred_k = (pk >= tau).astype(np.int32)
            hn_fpr_k = float(pred_k[hn_mask].mean()) if hn_mask.any() else 0.0
            neg_fpr_k = float(pred_k[neg_mask].mean()) if neg_mask.any() else 0.0
            if hn_fpr_k > max_hn_fpr or neg_fpr_k > max_hn_fpr:
                continue
            f1_k = float(f1_score(yk, pred_k, zero_division=0))
            if f1_k > best_f1 or (
                abs(f1_k - best_f1) < 1e-9 and abs(float(tau) - 0.50) < abs(best_tau - 0.50)
            ):
                best_f1 = f1_k
                best_tau = float(tau)

        chosen[lbl] = round(best_tau, 2)

    # Ensure joint clause-level FPR across all 4 labels combined also stays <= max_hn_fpr
    while True:
        pred_mat = np.column_stack(
            [(val_probs[:, k] >= chosen[lbl]).astype(np.int32) for k, lbl in enumerate(LABELS)]
        )
        joint_hn_fpr = float((pred_mat[hn_mask].sum(axis=1) > 0).mean()) if hn_mask.any() else 0.0
        joint_neg_fpr = float((pred_mat[neg_mask].sum(axis=1) > 0).mean()) if neg_mask.any() else 0.0
        if joint_hn_fpr <= max_hn_fpr and joint_neg_fpr <= max_hn_fpr:
            break

        best_lbl: str | None = None
        smallest_drop = float("inf")
        combined_safe_mask = hn_mask | neg_mask
        for k, lbl in enumerate(LABELS):
            cur_t = chosen[lbl]
            if cur_t >= 0.95 or int((val_probs[combined_safe_mask, k] >= cur_t).sum()) == 0:
                continue
            yk = val_y[:, k].astype(np.int32)
            cur_f1 = float(f1_score(yk, (val_probs[:, k] >= cur_t).astype(np.int32), zero_division=0))
            next_t = round(min(0.95, cur_t + 0.02), 2)
            next_f1 = float(f1_score(yk, (val_probs[:, k] >= next_t).astype(np.int32), zero_division=0))
            drop = cur_f1 - next_f1
            if drop < smallest_drop:
                smallest_drop = drop
                best_lbl = lbl

        if best_lbl is None:
            break
        chosen[best_lbl] = round(min(0.95, chosen[best_lbl] + 0.02), 2)

    val_metrics = evaluate_multilabel_predictions(
        val_probs, val_y, chosen, is_hard_negative=hn_mask, is_negated_safe=neg_mask
    )
    return {
        "tuned_on": "val",
        "max_hard_negative_fpr_constraint": max_hn_fpr,
        "thresholds": chosen,
        "val_metrics": val_metrics,
        "created": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
    }


def save_thresholds(payload: dict[str, object], path: Path) -> None:
    """Persist calibrated thresholds JSON with `tuned_on: 'val'` provenance."""
    if payload.get("tuned_on") != "val":
        raise ValueError("Refusing to save thresholds that were not tuned strictly on 'val'.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def load_thresholds(path: Path) -> dict[str, object]:
    """Load thresholds bundle and verify `tuned_on` metadata is present."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if "tuned_on" not in data or "thresholds" not in data:
        raise ValueError(f"Malformed thresholds file {path}: missing 'tuned_on' or 'thresholds'.")
    return data
