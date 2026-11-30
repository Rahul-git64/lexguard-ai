"""Evaluate Track A LightGBM classifier on the held-out test split -> reports/eval_model.json.

Per AGENTS.md §4, `thresholds_tuned_on` is read dynamically from `artifacts/model/thresholds.json`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data_pipeline.schema import LABELS, ClauseRow  # noqa: E402
from ml_engine.features import has_length_proxy_features  # noqa: E402
from ml_engine.predict import UnTrapPredictor  # noqa: E402
from ml_engine.thresholds import evaluate_multilabel_predictions  # noqa: E402

PROCESSED_DIR = ROOT / "data" / "processed"
MODEL_DIR = ROOT / "artifacts" / "model"
NEGATION_STRESS_PATH = ROOT / "tests" / "fixtures" / "negation_stress.jsonl"
OUT_REPORT = ROOT / "reports" / "eval_model.json"
SEED = 42


def _load_rows(path: Path) -> list[ClauseRow]:
    return [
        ClauseRow.model_validate_json(ln)
        for ln in path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]


def compute_bootstrap_macro_f1_ci(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    n_resamples: int = 1000,
    seed: int = SEED,
) -> list[float]:
    """Compute 95% bootstrap confidence interval for macro F1 with deterministic seed=42."""
    rng = np.random.default_rng(seed)
    n = len(y_true)
    samples: list[float] = []
    for _ in range(n_resamples):
        idx = rng.integers(0, n, size=n)
        yt = y_true[idx]
        yp = y_pred[idx]
        f1s = [float(f1_score(yt[:, k], yp[:, k], zero_division=0)) for k in range(len(LABELS))]
        samples.append(float(np.mean(f1s)))
    lo, hi = np.percentile(samples, [2.5, 97.5])
    return [round(float(lo), 4), round(float(hi), 4)]


def evaluate_negation_stress(predictor: UnTrapPredictor, fixture_path: Path) -> dict[str, object]:
    """Run deterministic negation stress suite from tests/fixtures/negation_stress.jsonl."""
    items = [
        json.loads(ln)
        for ln in fixture_path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    passed = 0
    details: list[dict[str, object]] = []
    for item in items:
        verdict = predictor.predict_clause(str(item["text"]), include_shap=False)
        pred_set = sorted(verdict["labels"])  # type: ignore[arg-type]
        exp_set = sorted(str(x) for x in item["expected_labels"])
        ok = pred_set == exp_set
        if ok:
            passed += 1
        details.append(
            {
                "id": item["id"],
                "expected": exp_set,
                "predicted": pred_set,
                "passed": ok,
            }
        )
    total = len(items)
    return {
        "passed": passed,
        "total": total,
        "pass_rate": round(passed / total, 4) if total > 0 else 0.0,
        "details": details,
    }


def compute_eval_model_report(
    processed_dir: Path = PROCESSED_DIR,
    model_dir: Path = MODEL_DIR,
    negation_fixture: Path = NEGATION_STRESS_PATH,
) -> dict[str, object]:
    """Score held-out test split and val hard-negative slice, returning exact gate schema."""
    predictor = UnTrapPredictor(model_dir=model_dir)
    tuned_on = str(predictor.thresholds_bundle["tuned_on"])

    val_rows = _load_rows(processed_dir / "val.jsonl")
    test_rows = _load_rows(processed_dir / "test.jsonl")

    val_probs, _ = predictor.predict_proba_matrix([r.text for r in val_rows])
    val_y = np.array([[r.labels[lbl] for lbl in LABELS] for r in val_rows], dtype=np.int32)
    val_hn = np.array([r.is_hard_negative for r in val_rows], dtype=bool)
    val_neg = np.array([r.is_negated_safe for r in val_rows], dtype=bool)
    val_eval = evaluate_multilabel_predictions(
        val_probs, val_y, predictor.thresholds, is_hard_negative=val_hn, is_negated_safe=val_neg
    )

    test_probs, _ = predictor.predict_proba_matrix([r.text for r in test_rows])
    test_y = np.array([[r.labels[lbl] for lbl in LABELS] for r in test_rows], dtype=np.int32)
    test_hn = np.array([r.is_hard_negative for r in test_rows], dtype=bool)
    test_neg = np.array([r.is_negated_safe for r in test_rows], dtype=bool)
    test_eval = evaluate_multilabel_predictions(
        test_probs, test_y, predictor.thresholds, is_hard_negative=test_hn, is_negated_safe=test_neg
    )

    test_pred_mat = np.column_stack(
        [(test_probs[:, k] >= predictor.thresholds[lbl]).astype(np.int32) for k, lbl in enumerate(LABELS)]
    )
    ci95 = compute_bootstrap_macro_f1_ci(test_y, test_pred_mat, n_resamples=1000, seed=SEED)

    feat_names = predictor.feature_names
    neg_stress = evaluate_negation_stress(predictor, negation_fixture)

    return {
        "split_evaluated": "test",
        "thresholds_tuned_on": tuned_on,
        "n_test": len(test_rows),
        "per_label": test_eval["per_label"],
        "per_label_f1": test_eval["per_label_f1"],
        "macro": test_eval["macro"],
        "micro_f1": test_eval["micro_f1"],
        "bootstrap": {
            "n_resamples": 1000,
            "macro_f1_ci95": ci95,
        },
        "hard_negative_fpr": {
            "val": val_eval["hard_negative_fpr"],
            "val_n": val_eval["hard_negative_n"],
            "test": test_eval["hard_negative_fpr"],
            "test_n": test_eval["hard_negative_n"],
        },
        "negated_safe_fpr": {
            "val": val_eval["negated_safe_fpr"],
            "val_n": val_eval["negated_safe_n"],
            "test": test_eval["negated_safe_fpr"],
            "test_n": test_eval["negated_safe_n"],
        },
        "feature_audit": {
            "n_features": len(feat_names),
            "length_features_present": has_length_proxy_features(feat_names),
        },
        "negation_stress": neg_stress,
    }


def main() -> None:
    report = compute_eval_model_report()
    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUT_REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
